from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from marshmallow import fields, ValidationError
from datetime import datetime

# --- App Setup ---
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'mysql+mysqlconnector://root:<YOUR PASSWORD>@localhost/ecommerce_api'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)


# ============================================================
# MODELS
# ============================================================

# Association table (Many-to-Many: Order <-> Product)
order_product = db.Table(
    'order_product',
    db.Column('order_id',   db.Integer, db.ForeignKey('order.id'),   primary_key=True),
    db.Column('product_id', db.Integer, db.ForeignKey('product.id'), primary_key=True)
)


class User(db.Model):
    id      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name    = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    email   = db.Column(db.String(120), unique=True, nullable=False)

    orders  = db.relationship('Order', backref='user', lazy=True, cascade='all, delete-orphan')


class Order(db.Model):
    id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id    = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    products   = db.relationship('Product', secondary=order_product, backref='orders', lazy=True)


class Product(db.Model):
    id           = db.Column(db.Integer, primary_key=True, autoincrement=True)
    product_name = db.Column(db.String(150), nullable=False)
    price        = db.Column(db.Float, nullable=False)


# ============================================================
# SCHEMAS
# ============================================================

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True


class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        load_instance = True


class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model   = Order
        include_fk = True      # so user_id is included
        load_instance = True

    products = fields.List(fields.Nested(ProductSchema))


user_schema      = UserSchema()
users_schema     = UserSchema(many=True)
product_schema   = ProductSchema()
products_schema  = ProductSchema(many=True)
order_schema     = OrderSchema()
orders_schema    = OrderSchema(many=True)


# ============================================================
# USER ENDPOINTS
# ============================================================

@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return users_schema.jsonify(users), 200


@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return user_schema.jsonify(user), 200


@app.route('/users', methods=['POST'])
def create_user():
    try:
        user = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    db.session.add(user)
    db.session.commit()
    return user_schema.jsonify(user), 201


@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    try:
        updated = user_schema.load(request.json, instance=user, partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400
    db.session.commit()
    return user_schema.jsonify(updated), 200


@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': f'User {user_id} deleted'}), 200


# ============================================================
# PRODUCT ENDPOINTS
# ============================================================

@app.route('/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return products_schema.jsonify(products), 200


@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    return product_schema.jsonify(product), 200


@app.route('/products', methods=['POST'])
def create_product():
    try:
        product = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    db.session.add(product)
    db.session.commit()
    return product_schema.jsonify(product), 201


@app.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    try:
        updated = product_schema.load(request.json, instance=product, partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400
    db.session.commit()
    return product_schema.jsonify(updated), 200


@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': f'Product {product_id} deleted'}), 200


# ============================================================
# ORDER ENDPOINTS
# ============================================================

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.json or {}
    user_id = data.get('user_id')
    order_date_str = data.get('order_date')

    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    if not db.session.get(User, user_id):
        return jsonify({'error': 'User not found'}), 404

    order_date = datetime.utcnow()
    if order_date_str:
        try:
            order_date = datetime.fromisoformat(order_date_str)
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use ISO format: YYYY-MM-DDTHH:MM:SS'}), 400

    order = Order(user_id=user_id, order_date=order_date)
    db.session.add(order)
    db.session.commit()
    return order_schema.jsonify(order), 201


@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product_to_order(order_id, product_id):
    order   = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)

    if not order:
        return jsonify({'error': 'Order not found'}), 404
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    if product in order.products:
        return jsonify({'error': 'Product already in this order'}), 409

    order.products.append(product)
    db.session.commit()
    return order_schema.jsonify(order), 200


@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def remove_product_from_order(order_id, product_id):
    order   = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)

    if not order:
        return jsonify({'error': 'Order not found'}), 404
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    if product not in order.products:
        return jsonify({'error': 'Product not in this order'}), 404

    order.products.remove(product)
    db.session.commit()
    return order_schema.jsonify(order), 200


@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_orders_for_user(user_id):
    if not db.session.get(User, user_id):
        return jsonify({'error': 'User not found'}), 404
    orders = Order.query.filter_by(user_id=user_id).all()
    return orders_schema.jsonify(orders), 200


@app.route('/orders/<int:order_id>/products', methods=['GET'])
def get_products_for_order(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return products_schema.jsonify(order.products), 200


# ============================================================
# DB INIT + RUN
# ============================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print('All tables created.')
    app.run(debug=True)
