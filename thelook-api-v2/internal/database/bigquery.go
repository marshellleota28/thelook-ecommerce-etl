
package database

import (
	"context"
	"fmt"
	"os"

	"cloud.google.com/go/bigquery"
)

func NewBigQueryClient(ctx context.Context) (*bigquery.Client, error) {
	projectID := os.Getenv("GCP_PROJECT_ID")

	if projectID == "" {
		return nil, fmt.Errorf("GCP_PROJECT_ID belum diatur")
	}

	client, err := bigquery.NewClient(ctx, projectID)
	if err != nil {
		return nil, fmt.Errorf("gagal membuat BigQuery client: %w", err)
	}

	return client, nil
}
