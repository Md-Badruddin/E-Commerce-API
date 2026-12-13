# Demo E-commerce API

FastAPI, no auth, in-memory data (resets on restart). Demo use only.

## Run
    docker compose up --build

Swagger UI: http://localhost:8000/docs

## Try it
    curl "http://localhost:8000/products?category_id=1&sort=price"
    curl -X POST http://localhost:8000/users/1/cart -H "Content-Type: application/json" -d '{"product_id": 5, "quantity": 2}'
    curl -X POST http://localhost:8000/users/1/checkout
    curl -X PATCH http://localhost:8000/orders/4 -H "Content-Type: application/json" -d '{"status": "shipped"}'
    curl -X DELETE http://localhost:8000/products/20
