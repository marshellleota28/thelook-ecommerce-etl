package server

import (
	"net/http"

	"thelook-api-v2/internal/handlers"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

func (s *Server) RegisterRoutes() http.Handler {
	r := gin.Default()

	r.Use(cors.New(cors.Config{
		AllowOrigins:     []string{"http://localhost:5173"},
		AllowMethods:     []string{"GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"},
		AllowHeaders:     []string{"Accept", "Authorization", "Content-Type"},
		AllowCredentials: true,
	}))

	// Inisialisasi KPI Handler
	kpiHandler := handlers.NewKPIHandler(s.bigQueryClient)
	salesHandler := handlers.NewSalesHandler(s.bigQueryClient)
	r.GET("/api/sales/monthly", salesHandler.GetMonthlySales)
	r.GET("/api/sales/summary", salesHandler.GetSalesSummary)
	categoryHandler := handlers.NewCategoryHandler(s.bigQueryClient)
	r.GET("/api/products/categories", categoryHandler.GetCategories)
	orderHandler := handlers.NewOrderHandler(s.bigQueryClient)
	r.GET("/api/orders/status", orderHandler.GetOrderStatus)

	// Health Check
	r.GET("/api/health", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{
			"status":  "success",
			"message": "TheLook Ecommerce API is running",
		})
	})

	// KPI Dashboard
	r.GET("/api/kpi", kpiHandler.GetKPI)

	// Hello World
	r.GET("/", s.HelloWorldHandler)

	return r
}

func (s *Server) HelloWorldHandler(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{
		"message": "Hello World",
	})
}
