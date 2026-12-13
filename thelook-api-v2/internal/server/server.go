package server

import (
	"context"
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
	"time"

	"thelook-api-v2/internal/database"

	"cloud.google.com/go/bigquery"
	_ "github.com/joho/godotenv/autoload"
)

type Server struct {
	port           int
	bigQueryClient *bigquery.Client
}

func NewServer() *http.Server {
	port, err := strconv.Atoi(os.Getenv("PORT"))
	if err != nil || port == 0 {
		port = 8080
	}

	ctx := context.Background()

	bigQueryClient, err := database.NewBigQueryClient(ctx)
	if err != nil {
		log.Fatalf("Gagal menginisialisasi BigQuery: %v", err)
	}

	log.Println("BigQuery client berhasil dibuat")

	app := &Server{
		port:           port,
		bigQueryClient: bigQueryClient,
	}

	server := &http.Server{
		Addr:         fmt.Sprintf(":%d", app.port),
		Handler:      app.RegisterRoutes(),
		IdleTimeout:  time.Minute,
		ReadTimeout:  10 * time.Second,
		WriteTimeout: 30 * time.Second,
	}

	return server
}
