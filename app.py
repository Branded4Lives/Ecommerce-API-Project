from datetime import datetime

from flask import Flask, jsonify, request
from flask_marshmallow import Marshmallow
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+mysqlconnector://root:Red90Blue21*@localhost/ecommerce_api"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(app, model_class=Base)
ma = Marshmallow(app)


# This is the many-to-many table between orders and products.
order_product = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)

    orders: Mapped[list["Order"]] = relationship(back_populates="user")


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    user: Mapped["User"] = relationship(back_populates="orders")
    products: Mapped[list["Product"]] = relationship(
        secondary=order_product,
        back_populates="orders",
    )


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)

    orders: Mapped[list["Order"]] = relationship(
        secondary=order_product,
        back_populates="products",
    )


# Marshmallow schemas turn Python objects into JSON.
class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User


class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        include_fk = True


class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product


user_schema = UserSchema()
users_schema = UserSchema(many=True)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)


@app.route("/")
def home():
    return jsonify({"message": "E-commerce API is running"})


# USER ROUTES

@app.route("/users", methods=["GET"])
def get_users():
    users = db.session.query(User).all()
    return jsonify(users_schema.dump(users))


@app.route("/users/<int:id>", methods=["GET"])
def get_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    return jsonify(user_schema.dump(user))


@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()

    if not data or not data.get("name") or not data.get("address") or not data.get("email"):
        return jsonify({"message": "Name, address, and email are required"}), 400

    existing_user = db.session.execute(
        db.select(User).where(
            User.name == data["name"],
            User.address == data["address"],
            User.email == data["email"],
        )
    ).scalar_one_or_none()

    if existing_user:
        return jsonify({"message": "User already created"}), 400

    new_user = User(
        name=data["name"],
        address=data["address"],
        email=data["email"],
    )

    db.session.add(new_user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"message": "Email must be unique"}), 400

    return jsonify(user_schema.dump(new_user)), 201


@app.route("/users/<int:id>", methods=["PUT"])
def update_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    data = request.get_json()

    user.name = data.get("name", user.name)
    user.address = data.get("address", user.address)
    user.email = data.get("email", user.email)

    db.session.commit()

    return jsonify(user_schema.dump(user))


@app.route("/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "User deleted"})


# PRODUCT ROUTES

@app.route("/products", methods=["GET"])
def get_products():
    products = db.session.query(Product).all()
    return jsonify(products_schema.dump(products))


@app.route("/products/<int:id>", methods=["GET"])
def get_product(id):
    product = db.session.get(Product, id)

    if not product:
        return jsonify({"message": "Product not found"}), 404

    return jsonify(product_schema.dump(product))


@app.route("/products", methods=["POST"])
def create_product():
    data = request.get_json()

    if not data or not data.get("product_name") or data.get("price") is None:
        return jsonify({"message": "Product name and price are required"}), 400

    new_product = Product(
        product_name=data["product_name"],
        price=data["price"],
    )

    db.session.add(new_product)
    db.session.commit()

    return jsonify(product_schema.dump(new_product)), 201


@app.route("/products/<int:id>", methods=["PUT"])
def update_product(id):
    product = db.session.get(Product, id)

    if not product:
        return jsonify({"message": "Product not found"}), 404

    data = request.get_json()

    product.product_name = data.get("product_name", product.product_name)
    product.price = data.get("price", product.price)

    db.session.commit()

    return jsonify(product_schema.dump(product))


@app.route("/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    product = db.session.get(Product, id)

    if not product:
        return jsonify({"message": "Product not found"}), 404

    db.session.delete(product)
    db.session.commit()

    return jsonify({"message": "Product deleted"})


# ORDER ROUTES

@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json()

    if not data or not data.get("user_id") or not data.get("order_date"):
        return jsonify({"message": "User ID and order date are required"}), 400

    user = db.session.get(User, data["user_id"])

    if not user:
        return jsonify({"message": "User not found"}), 404

    new_order = Order(
        user_id=data["user_id"],
        order_date=datetime.fromisoformat(data["order_date"]),
    )

    db.session.add(new_order)
    db.session.commit()

    return jsonify(order_schema.dump(new_order)), 201


@app.route("/orders/<int:order_id>/add_product/<int:product_id>", methods=["PUT"])
def add_product_to_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)

    if not order:
        return jsonify({"message": "Order not found"}), 404

    if not product:
        return jsonify({"message": "Product not found"}), 404

    if product in order.products:
        return jsonify({"message": "Product is already in this order"}), 400

    order.products.append(product)
    db.session.commit()

    return jsonify({"message": "Product added to order"})


@app.route("/orders/<int:order_id>/remove_product/<int:product_id>", methods=["DELETE"])
def remove_product_from_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)

    if not order:
        return jsonify({"message": "Order not found"}), 404

    if not product:
        return jsonify({"message": "Product not found"}), 404

    if product not in order.products:
        return jsonify({"message": "Product is not in this order"}), 400

    order.products.remove(product)
    db.session.commit()

    return jsonify({"message": "Product removed from order"})


@app.route("/orders/user/<int:user_id>", methods=["GET"])
def get_orders_by_user(user_id):
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    return jsonify(orders_schema.dump(user.orders))


@app.route("/orders/<int:order_id>/products", methods=["GET"])
def get_products_by_order(order_id):
    order = db.session.get(Order, order_id)

    if not order:
        return jsonify({"message": "Order not found"}), 404

    return jsonify(products_schema.dump(order.products))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
