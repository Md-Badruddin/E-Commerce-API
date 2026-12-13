"""Hardcoded in-memory data. Everything resets when the server restarts."""


def _rows(keys, rows):
    return {row[0]: dict(zip(keys.split(), row)) for row in rows}


categories = _rows("id name", [
    (1, "Electronics"), (2, "Fashion"), (3, "Home & Kitchen"),
    (4, "Books"), (5, "Sports"),
])

products = _rows("id name category_id price stock rating", [
    (1, "Wireless Headphones", 1, 2999, 50, 4.5),
    (2, "Smartphone 128GB", 1, 18999, 30, 4.3),
    (3, "Laptop 14 inch", 1, 55999, 15, 4.6),
    (4, "Smart Watch", 1, 4999, 40, 4.1),
    (5, "Bluetooth Speaker", 1, 1999, 60, 4.2),
    (6, "Men's T-Shirt", 2, 499, 200, 4.0),
    (7, "Women's Jeans", 2, 1499, 120, 4.2),
    (8, "Running Shoes", 2, 3499, 80, 4.4),
    (9, "Leather Wallet", 2, 799, 90, 3.9),
    (10, "Mixer Grinder", 3, 3299, 25, 4.3),
    (11, "Non-stick Pan", 3, 899, 70, 4.1),
    (12, "Coffee Maker", 3, 2499, 20, 4.0),
    (13, "Bed Sheet Set", 3, 1199, 100, 4.2),
    (14, "Python Basics", 4, 599, 150, 4.7),
    (15, "The Mystery Island", 4, 349, 75, 4.0),
    (16, "Cooking at Home", 4, 449, 45, 4.3),
    (17, "Cricket Bat", 5, 2199, 35, 4.5),
    (18, "Yoga Mat", 5, 699, 110, 4.4),
    (19, "Football", 5, 899, 65, 4.2),
    (20, "Dumbbell Set 10kg", 5, 1899, 0, 4.6),
])

users = _rows("id name email city", [
    (1, "Aarav Sharma", "aarav@example.com", "Bengaluru"),
    (2, "Priya Nair", "priya@example.com", "Kochi"),
    (3, "Rahul Verma", "rahul@example.com", "Delhi"),
    (4, "Sneha Iyer", "sneha@example.com", "Chennai"),
    (5, "John Mathew", "john@example.com", "Mumbai"),
])

reviews = _rows("id product_id user_id rating comment", [
    (1, 1, 1, 5, "Great sound"), (2, 1, 2, 4, "Comfortable"),
    (3, 2, 3, 4, "Good value"), (4, 8, 4, 5, "Very light"),
    (5, 14, 5, 5, "Easy to follow"),
])

# cart: {user_id: {product_id: quantity}}
carts = {1: {1: 1, 14: 2}, 2: {8: 1}}

orders = {
    1: {"id": 1, "user_id": 1, "status": "delivered", "total": 2999,
        "items": [{"product_id": 1, "quantity": 1, "price": 2999}]},
    2: {"id": 2, "user_id": 2, "status": "shipped", "total": 998,
        "items": [{"product_id": 6, "quantity": 2, "price": 499}]},
    3: {"id": 3, "user_id": 3, "status": "pending", "total": 18999,
        "items": [{"product_id": 2, "quantity": 1, "price": 18999}]},
}
