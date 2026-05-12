# E-Commerce API

A RESTful API built with Flask, SQLAlchemy, Marshmallow, and MySQL.

## Setup

### 1. Create the MySQL database
```sql
CREATE DATABASE ecommerce_api;
```

### 2. Create and activate a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install Flask Flask-SQLAlchemy Flask-Marshmallow marshmallow-sqlalchemy mysql-connector-python
```

### 4. Configure your DB password
In `app.py`, replace `<YOUR PASSWORD>` in the URI:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:<YOUR PASSWORD>@localhost/ecommerce_api'
```

### 5. Run the app (creates all tables automatically)
```bash
python app.py
```

---

## Endpoints

### Users
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/users` | Get all users |
| GET | `/users/<id>` | Get user by ID |
| POST | `/users` | Create a user |
| PUT | `/users/<id>` | Update a user |
| DELETE | `/users/<id>` | Delete a user |

**POST/PUT body:**
```json
{ "name": "Jane Doe", "address": "123 Main St", "email": "jane@example.com" }
```

---

### Products
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/products` | Get all products |
| GET | `/products/<id>` | Get product by ID |
| POST | `/products` | Create a product |
| PUT | `/products/<id>` | Update a product |
| DELETE | `/products/<id>` | Delete a product |

**POST/PUT body:**
```json
{ "product_name": "Wireless Headphones", "price": 49.99 }
```

---

### Orders
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/orders` | Create an order |
| PUT | `/orders/<order_id>/add_product/<product_id>` | Add product to order |
| DELETE | `/orders/<order_id>/remove_product/<product_id>` | Remove product from order |
| GET | `/orders/user/<user_id>` | Get all orders for a user |
| GET | `/orders/<order_id>/products` | Get all products in an order |

**POST body:**
```json
{ "user_id": 1, "order_date": "2025-06-01T12:00:00" }
```

---

## Postman
Import `ecommerce_api.postman_collection.json` into Postman to test all endpoints.
