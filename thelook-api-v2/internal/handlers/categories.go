package handlers

import (
	"context"
	"net/http"
	"os"

	"cloud.google.com/go/bigquery"
	"github.com/gin-gonic/gin"
)

type CategoryHandler struct {
	client *bigquery.Client
}

func NewCategoryHandler(client *bigquery.Client) *CategoryHandler {
	return &CategoryHandler{
		client: client,
	}
}

type CategoryResponse struct {
	ProductCategory string  `bigquery:"product_category" json:"product_category"`
	TotalOrders     int64   `bigquery:"total_orders" json:"total_orders"`
	TotalItemsSold  int64   `bigquery:"total_items_sold" json:"total_items_sold"`
	TotalSales      float64 `bigquery:"total_sales" json:"total_sales"`
}

func (h *CategoryHandler) GetCategories(c *gin.Context) {
	ctx := context.Background()
	projectID := os.Getenv("GCP_PROJECT_ID")

	query := `
		SELECT
			product_category,
			SUM(total_orders) AS total_orders,
			SUM(total_items_sold) AS total_items_sold,
			SUM(CAST(total_sales AS FLOAT64)) AS total_sales
		FROM ` + "`" + projectID + `.thelook_gold.gold_monthly_sales` + "`" + `
		GROUP BY product_category
		ORDER BY total_sales DESC
	`

	q := h.client.Query(query)

	it, err := q.Read(ctx)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal mengambil data kategori produk",
		})
		return
	}

	var results []CategoryResponse

	for {
		var row CategoryResponse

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
