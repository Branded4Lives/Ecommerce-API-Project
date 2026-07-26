# E-commerce API Presentation Script

Hi, my project is an e-commerce API built with Flask, SQLAlchemy, Marshmallow, and MySQL.

The purpose of this API is to manage the basic parts of an online store: users, products, and orders. A user can create an account with a name, address, and email. Products can be added with a product name and price. Orders belong to users, and products can be added to or removed from an order.

In the code, Flask handles the web routes and returns JSON responses. SQLAlchemy is used to create the database models and relationships. Marshmallow is used to serialize the database objects so they can be returned as clean JSON.

There are three main models in this project. The User model stores customer information. The Product model stores items for sale. The Order model connects to a user and can contain multiple products. Since one order can have many products, and one product can appear in many orders, I used a many-to-many relationship with an association table called order_product.

For the database, the project connects to a MySQL database called ecommerce_api. When the app starts, it creates the tables using SQLAlchemy.

The API includes full CRUD routes for users and products. That means I can create, read, update, and delete both users and products. For orders, I can create an order, add a product to an order, remove a product from an order, view all orders for a specific user, and view all products in a specific order.

For my demonstration, I would first make sure MySQL is running and that my Flask app is running at http://127.0.0.1:5000. Then I would open Postman and import the Postman collection file that is included with the project. This collection has saved example requests for each endpoint, including the request method, URL, and sample JSON body.

In Postman, I would start with a GET request to the home route to show that the API is running. Then I would send a POST request to /users to create a new user. The sample user information is already saved in the Postman collection, so when I click Send, Postman sends that JSON to my Flask API. After that, I would send a POST request to /products to create a product. Next, I would create an order by sending a POST request to /orders with the user's ID. Then I would use the add product route to connect the product to the order.

After sending those requests in Postman, I would go back to MySQL Workbench and refresh the tables. The users table should show the user I created, the products table should show the product, the orders table should show the order, and the order_product table should show the connection between the order and the product.

This shows the full flow of the project: Postman sends the request, Flask handles the route, SQLAlchemy saves the data, MySQL stores it in tables, and the API sends a JSON response back.

Overall, this project shows how a Flask API can connect to a relational database, manage related records, validate required fields, and return useful JSON responses for an e-commerce system.
