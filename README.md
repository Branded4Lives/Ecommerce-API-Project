# E-commerce API

This project is a Flask REST API for a simple e-commerce system. It manages users, products, and orders using MySQL, Flask-SQLAlchemy, and Flask-Marshmallow.

## What It Does

- Creates users with name, address, and email.
- Creates products with product name and price.
- Creates orders that belong to users.
- Adds products to orders.
- Removes products from orders.
- Returns database records as JSON.

## Database Relationships

- One user can have many orders.
- One order can have many products.
- One product can belong to many orders.
- The `order_product` association table connects orders and products and prevents duplicate products in the same order.

## Setup

First, create the MySQL database in MySQL Workbench:

```sql
CREATE DATABASE ecommerce_api;
```

Then run these commands from this folder:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The API will run at:

```text
http://127.0.0.1:5000
```

## Database Connection

The database connection is written near the top of `app.py`:

```python
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+mysqlconnector://root:Red90Blue21*@localhost/ecommerce_api"
)
```

If your MySQL password is different, change it there.

## Required Endpoints

### Users

```text
GET    /users
GET    /users/<id>
POST   /users
PUT    /users/<id>
DELETE /users/<id>
```

Example user JSON:

```json
{
  "name": "Brandon",
  "address": "123 Main Street",
  "email": "brandon@example.com"
}
```

### Products

```text
GET    /products
GET    /products/<id>
POST   /products
PUT    /products/<id>
DELETE /products/<id>
```

Example product JSON:

```json
{
  "product_name": "Keyboard",
  "price": 79.99
}
```

### Orders

```text
POST   /orders
PUT    /orders/<order_id>/add_product/<product_id>
DELETE /orders/<order_id>/remove_product/<product_id>
GET    /orders/user/<user_id>
GET    /orders/<order_id>/products
```

Example order JSON:

```json
{
  "user_id": 1,
  "order_date": "2026-07-23T18:00:00"
}
```

## Presentation Notes

For the video, explain:

- This is an e-commerce API.
- It stores users, products, and orders in MySQL.
- Flask receives requests and sends JSON responses.
- SQLAlchemy maps Python classes to database tables.
- Marshmallow serializes Python objects into JSON.
- The routes check for required fields before saving data.
- Show Postman creating a user, creating a product, creating an order, adding the product to the order, and viewing the products in that order.
