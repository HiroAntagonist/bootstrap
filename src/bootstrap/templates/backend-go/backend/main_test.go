// ABOUTME: Tests for the backend's HTTP endpoints.
// ABOUTME: Calls the handler directly, without starting a server.
package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func get(path string) *httptest.ResponseRecorder {
	recorder := httptest.NewRecorder()
	newHandler().ServeHTTP(recorder, httptest.NewRequest(http.MethodGet, path, nil))
	return recorder
}

func TestHealthReportsOK(t *testing.T) {
	response := get("/health")

	if response.Code != http.StatusOK {
		t.Fatalf("status = %d, want %d", response.Code, http.StatusOK)
	}
	var got HealthResponse
	if err := json.NewDecoder(response.Body).Decode(&got); err != nil {
		t.Fatalf("decoding response: %v", err)
	}
	want := HealthResponse{Status: "ok", Version: "0.1.0", Runtime: "go"}
	if got != want {
		t.Errorf("response = %+v, want %+v", got, want)
	}
}

func TestUnknownPathIsNotFound(t *testing.T) {
	if response := get("/missing"); response.Code != http.StatusNotFound {
		t.Errorf("status = %d, want %d", response.Code, http.StatusNotFound)
	}
}
