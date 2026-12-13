package handlers

import (
	"fmt"
	"net/http"
	"os"

	"cloud.google.com/go/bigquery"
	"github.com/gin-gonic/gin"
	"google.golang.org/api/iterator"
)

type KPIHandler struct {
	client *bigquery.Client
}

func NewKPIHandler(client *bigquery.Client) *KPIHandler {
	return &KPIHandler{
		client: client,
	}
}

type KPIResponse struct {
	TotalRevenueGross float64 `bigquery:"total_revenue_gross" json:"total_revenue_gross"`
	TotalOrders       int64   `bigquery:"total_orders" json:"total_orders"`
	TotalProducts     int64   `bigquery:"total_products" json:"total_products"`
	TotalCustomers    int64   `bigquery:"total_customers" json:"total_customers"`
}

func (h *KPIHandler) GetKPI(c *gin.Context) {
	ctx := c.Request.Context()

	projectID := os.Getenv("GCP_PROJECT_ID")
	if projectID == "" {
		projectID = "agile-extension-510003-j0"
	}

	bt := "`"
	query := fmt.Sprintf(`
		SELECT
			(
				SELECT COALESCE(SUM(CAST(total_sales AS FLOAT64)), 0)
				FROM %[1]s%[2]s.thelook_gold.gold_monthly_sales%[1]s
			) AS total_revenue_gross,
			(
				SELECT COUNT(*)
				FROM %[1]s%[2]s.thelook_silver.orders%[1]s
			) AS total_orders,
			(
				SELECT COUNT(*)
				FROM %[1]s%[2]s.thelook_silver.products%[1]s
			) AS total_products,
			(
				SELECT COUNT(*)
				FROM %[1]s%[2]s.thelook_silver.users%[1]s
			) AS total_customers
	`, bt, projectID)

	q := h.client.Query(query)

	it, err := q.Read(ctx)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal mengambil data KPI dari BigQuery",
			"error":   err.Error(),
		})
		return
	}

	var result KPIResponse

	if err := it.Next(&result); err != nil {
		if err == iterator.Done {
			c.JSON(http.StatusOK, gin.H{
				"status": "success",
				"data":   result,
			})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{
			"status":  "error",
			"message": "Gagal membaca hasil query KPI",
			"error":   err.Error(),
		})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"status": "success",
		"data":   result,
	})
}
