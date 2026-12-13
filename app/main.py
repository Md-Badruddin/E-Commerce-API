from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .data import carts, categories, orders, products, reviews, users

app = FastAPI(title="Demo E-commerce API", description="No auth, in-memory data.")

# Handlers are `async def` with no awaits, so each one runs without interruption
# and in-memory updates cannot collide (single worker only).


class ProductIn(BaseModel):
    name: str = Field(min_length=1)
    category_id: int
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    rating: float = Field(0, ge=0, le=5)


class ProductPatch(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    category_id: Optional[int] = None
    price: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    rating: Optional[float] = Field(None, ge=0, le=5)


class CategoryIn(BaseModel):
    name: str = Field(min_length=1)


class UserIn(BaseModel):
    name: str = Field(min_length=1)
    email: str
    city: str


class UserPatch(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None


class ReviewIn(BaseModel):
    user_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = ""


class CartItem(BaseModel):
    product_id: int
    quantity: int = Field(1, gt=0)


class Quantity(BaseModel):
    quantity: int = Field(gt=0)


class OrderStatus(BaseModel):
    status: Literal["pending", "shipped", "delivered", "cancelled"]


def find(table, item_id, label):
    if item_id not in table:
        raise HTTPException(404, f"{label} not found")
    return table[item_id]


def next_id(table):
    return max(table, default=0) + 1


def insert(table, data):
    new_id = next_id(table)
    table[new_id] = {"id": new_id, **data}
    return table[new_id]


@app.get("/", tags=["health"])
async def root():
    return {"message": "Demo E-commerce API", "docs": "/docs"}


# ---------- Categories ----------
@app.get("/categories", tags=["categories"])
async def list_categories():
    return list(categories.values())


@app.post("/categories", status_code=201, tags=["categories"])
async def create_category(body: CategoryIn):
    return insert(categories, body.model_dump())


@app.delete("/categories/{category_id}", status_code=204, tags=["categories"])
async def delete_category(category_id: int):
    find(categories, category_id, "Category")
    if any(p["category_id"] == category_id for p in products.values()):
        raise HTTPException(409, "Category still has products")
    del categories[category_id]


# ---------- Products ----------
@app.get("/products", tags=["products"])
async def list_products(
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort: Literal["id", "price", "rating", "name"] = "id",
    desc: bool = False,
    skip: int = 0,
    limit: int = 50,
):
    items = [
        p for p in products.values()
        if (category_id is None or p["category_id"] == category_id)
        and (search is None or search.lower() in p["name"].lower())
        and (min_price is None or p["price"] >= min_price)
        and (max_price is None or p["price"] <= max_price)
    ]
    items.sort(key=lambda p: p[sort], reverse=desc)
    skip, limit = max(skip, 0), max(limit, 0)
    return {"total": len(items), "items": items[skip:skip + limit]}


@app.get("/products/{product_id}", tags=["products"])
async def get_product(product_id: int):
    return find(products, product_id, "Product")


@app.post("/products", status_code=201, tags=["products"])
async def create_product(body: ProductIn):
    find(categories, body.category_id, "Category")
    return insert(products, body.model_dump())


@app.patch("/products/{product_id}", tags=["products"])
async def update_product(product_id: int, body: ProductPatch):
    product = find(products, product_id, "Product")
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    if "category_id" in changes:
        find(categories, changes["category_id"], "Category")
    product.update(changes)
    return product


@app.delete("/products/{product_id}", status_code=204, tags=["products"])
async def delete_product(product_id: int):
    find(products, product_id, "Product")
    del products[product_id]
    for cart in carts.values():
        cart.pop(product_id, None)


# ---------- Reviews ----------
@app.get("/products/{product_id}/reviews", tags=["reviews"])
async def list_reviews(product_id: int):
    find(products, product_id, "Product")
    return [r for r in reviews.values() if r["product_id"] == product_id]


@app.post("/products/{product_id}/reviews", status_code=201, tags=["reviews"])
async def create_review(product_id: int, body: ReviewIn):
    find(products, product_id, "Product")
    find(users, body.user_id, "User")
    return insert(reviews, {"product_id": product_id, **body.model_dump()})


@app.delete("/reviews/{review_id}", status_code=204, tags=["reviews"])
async def delete_review(review_id: int):
    find(reviews, review_id, "Review")
    del reviews[review_id]


# ---------- Users ----------
@app.get("/users", tags=["users"])
async def list_users():
    return list(users.values())


@app.get("/users/{user_id}", tags=["users"])
async def get_user(user_id: int):
    return find(users, user_id, "User")


@app.post("/users", status_code=201, tags=["users"])
async def create_user(body: UserIn):
    return insert(users, body.model_dump())


@app.patch("/users/{user_id}", tags=["users"])
async def update_user(user_id: int, body: UserPatch):
    user = find(users, user_id, "User")
    user.update(body.model_dump(exclude_unset=True, exclude_none=True))
    return user


@app.delete("/users/{user_id}", status_code=204, tags=["users"])
async def delete_user(user_id: int):
    find(users, user_id, "User")
    del users[user_id]
    carts.pop(user_id, None)


# ---------- Cart ----------
def cart_view(user_id):
    items = [
        {"product_id": pid, "name": products[pid]["name"],
         "price": products[pid]["price"], "quantity": qty}
        for pid, qty in carts.get(user_id, {}).items()
    ]
    total = sum(i["price"] * i["quantity"] for i in items)
    return {"user_id": user_id, "items": items, "total": total}


def find_cart_item(user_id, product_id):
    find(users, user_id, "User")
    cart = carts.get(user_id, {})
    find(cart, product_id, "Cart item")
    return cart


@app.get("/users/{user_id}/cart", tags=["cart"])
async def get_cart(user_id: int):
    find(users, user_id, "User")
    return cart_view(user_id)


@app.post("/users/{user_id}/cart", status_code=201, tags=["cart"])
async def add_to_cart(user_id: int, body: CartItem):
    find(users, user_id, "User")
    product = find(products, body.product_id, "Product")
    cart = carts.setdefault(user_id, {})
    quantity = cart.get(body.product_id, 0) + body.quantity
    if quantity > product["stock"]:
        raise HTTPException(409, "Not enough stock")
    cart[body.product_id] = quantity
    return cart_view(user_id)


@app.patch("/users/{user_id}/cart/{product_id}", tags=["cart"])
async def update_cart_item(user_id: int, product_id: int, body: Quantity):
    cart = find_cart_item(user_id, product_id)
    if body.quantity > products[product_id]["stock"]:
        raise HTTPException(409, "Not enough stock")
    cart[product_id] = body.quantity
    return cart_view(user_id)


@app.delete("/users/{user_id}/cart/{product_id}", status_code=204, tags=["cart"])
async def remove_cart_item(user_id: int, product_id: int):
    del find_cart_item(user_id, product_id)[product_id]


# ---------- Orders ----------
@app.get("/orders", tags=["orders"])
async def list_orders(user_id: Optional[int] = None):
    return [o for o in orders.values() if user_id is None or o["user_id"] == user_id]


@app.get("/orders/{order_id}", tags=["orders"])
async def get_order(order_id: int):
    return find(orders, order_id, "Order")


@app.post("/users/{user_id}/checkout", status_code=201, tags=["orders"])
async def checkout(user_id: int):
    find(users, user_id, "User")
    view = cart_view(user_id)
    if not view["items"]:
        raise HTTPException(400, "Cart is empty")
    for item in view["items"]:
        if item["quantity"] > products[item["product_id"]]["stock"]:
            raise HTTPException(409, f"Not enough stock for {item['name']}")
    for item in view["items"]:
        products[item["product_id"]]["stock"] -= item["quantity"]
    carts.pop(user_id)
    return insert(orders, {"user_id": user_id, "status": "pending",
                           "total": view["total"], "items": view["items"]})


@app.patch("/orders/{order_id}", tags=["orders"])
async def update_order_status(order_id: int, body: OrderStatus):
    order = find(orders, order_id, "Order")
    order["status"] = body.status
    return order


@app.delete("/orders/{order_id}", status_code=204, tags=["orders"])
async def delete_order(order_id: int):
    find(orders, order_id, "Order")
    del orders[order_id]
