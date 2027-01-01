# ABOUTME: Container image for the Go backend, built from the project root.
# ABOUTME: Contains only the compiled program, which listens on PORT (default 8000).

FROM golang:1.27 AS build
WORKDIR /src

# Dependencies are a separate layer, so code changes don't download them again.
# The * makes go.sum optional, because it only exists once there are dependencies.
COPY services/backend/go.mod services/backend/go.sum* ./
RUN go mod download

COPY services/backend ./
RUN CGO_ENABLED=0 go build -o /backend .

FROM gcr.io/distroless/static-debian13:nonroot
COPY --from=build /backend /backend
ENV PORT=8000
ENTRYPOINT ["/backend"]
