package handlers

import (
	"net/http"
	"os"

	"cloud.google.com/go/bigquery"
	"github.com/gin-gonic/gin"
)

type OrderHandler struct {
	client *bigquery.Client
}

func NewOrderHandler(client *bigquery.Client) *OrderHandler {
	return &OrderHandler{
		client: client,
	}
}

type OrderStatusResponse struct {
	OrderStatus    string  `bigquery:"order_status" json:"order_status"`
	TotalOrders    int64   `bigquery:"total_orders" json:"total_orders"`
	TotalItemsSold int64   `bigquery:"total_items_sold" json:"total_items_sold"`
	TotalSales     float64 `bigquery:"total_sales" json:"total_sales"`
}

func (h *OrderHandler) GetOrderStatus(c *gin.Context) {
	ctx := c.Request.Context()

	projectID := os.Getenv("GCP_PROJECT_ID")
	if projectID == "" {
		projectID = "agile-extension-510003-j0"
	}

	query := `
		SELECT
			order_status,
			SUM(total_orders) AS total_orders,
			SUM(total_items_sold) AS total_items_sold,
			SUM(CAST(total_sales AS FLOAT64)) AS total_sales
		FROM ` + "`" + projectID + `.thelook_gold.gold_monthly_sales` + "`" + `
		GROUP BY order_status
		ORDER BY total_orders DESC
	`

	q := h.client.Query(query)

	it, err := q.Read(ctx)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal mengambil data status pesanan",
		})
		return
	}

	var results []OrderStatusResponse

	for {
		var row OrderStatusResponse

		err := it.Next(&row)
		if err != nil {
			break
		}

		results = append(results, row)
	}

	c.JSON(http.StatusOK, gin.H{
		"status": "success",
		"data":   results,
	})
}
