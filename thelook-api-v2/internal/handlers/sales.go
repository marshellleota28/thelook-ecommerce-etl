package handlers

import (
	"net/http"
	"os"

	"cloud.google.com/go/bigquery"
	"github.com/gin-gonic/gin"
	"google.golang.org/api/iterator"
)

type SalesHandler struct {
	client *bigquery.Client
}

func NewSalesHandler(client *bigquery.Client) *SalesHandler {
	return &SalesHandler{
		client: client,
	}
}

type MonthlySalesResponse struct {
	SalesMonth     string  `bigquery:"sales_month" json:"sales_month"`
	TotalOrders    int64   `bigquery:"total_orders" json:"total_orders"`
	TotalItemsSold int64   `bigquery:"total_items_sold" json:"total_items_sold"`
	TotalSales     float64 `bigquery:"total_sales" json:"total_sales"`
}
type SalesSummaryResponse struct {
	TotalRevenue      float64 `bigquery:"total_revenue" json:"total_revenue"`
	TotalOrders       int64   `bigquery:"total_orders" json:"total_orders"`
	TotalItemsSold    int64   `bigquery:"total_items_sold" json:"total_items_sold"`
	AverageOrderValue float64 `bigquery:"average_order_value" json:"average_order_value"`
}

func (h *SalesHandler) GetMonthlySales(c *gin.Context) {
	ctx := c.Request.Context()
	projectID := os.Getenv("GCP_PROJECT_ID")
	if projectID == "" {
		projectID = "agile-extension-510003-j0"
	}
	query := `
		SELECT
			FORMAT_DATE('%Y-%m', sales_month) AS sales_month,
			SUM(total_orders) AS total_orders,
			SUM(total_items_sold) AS total_items_sold,
			SUM(CAST(total_sales AS FLOAT64)) AS total_sales
		FROM ` + "`" + projectID + `.thelook_gold.gold_monthly_sales` + "`" + `
		GROUP BY sales_month
		ORDER BY sales_month ASC
	`

	q := h.client.Query(query)

	it, err := q.Read(ctx)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal mengambil data penjualan bulanan",
		})
		return
	}

	var results []MonthlySalesResponse

	for {
		var row MonthlySalesResponse

		err := it.Next(&row)

		if err == iterator.Done {
			break
		}

		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{
				"status":  "error",
				"message": "Gagal membaca data penjualan bulanan",
				"error":   err.Error(),
			})
			return
		}

		results = append(results, row)
	}

	c.JSON(http.StatusOK, gin.H{
		"status": "success",
		"data":   results,
	})
}
func (h *SalesHandler) GetSalesSummary(c *gin.Context) {
	ctx := c.Request.Context()

	projectID := os.Getenv("GCP_PROJECT_ID")
	if projectID == "" {
		projectID = "agile-extension-510003-j0"
	}

	query := `
		SELECT
			COALESCE(SUM(CAST(sale_price AS FLOAT64)), 0) AS total_revenue,
			COUNT(DISTINCT order_id) AS total_orders,
			COUNT(order_item_id) AS total_items_sold,
			COALESCE(
				SAFE_DIVIDE(
					SUM(CAST(sale_price AS FLOAT64)),
					COUNT(DISTINCT order_id)
				),
				0
			) AS average_order_value
		FROM ` + "`" + projectID + `.thelook_silver.order_items` + "`" + `
		WHERE created_at IS NOT NULL
	`
	q := h.client.Query(query)

	it, err := q.Read(ctx)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal mengambil ringkasan penjualan",
		})
		return
	}

	var result SalesSummaryResponse

	if err := it.Next(&result); err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal membaca data ringkasan penjualan",
		})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"status": "success",
		"data":   result,
	})
}
