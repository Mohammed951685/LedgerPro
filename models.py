from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# db will be imported from app.py
# We'll define the models after db is available

def init_models(database):
    global db
    db = database
    
    class User(UserMixin, db.Model):
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(80), unique=True, nullable=False)
        email = db.Column(db.String(120), unique=True, nullable=False)
        password_hash = db.Column(db.String(120), nullable=False)
        role = db.Column(db.String(20), default='employee')  # admin, manager, cashier
        branch_id = db.Column(db.Integer, db.ForeignKey('branch.id'))
        is_active = db.Column(db.Boolean, default=True)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def set_password(self, password):
            self.password_hash = generate_password_hash(password)
        
        def check_password(self, password):
            return check_password_hash(self.password_hash, password)

    class Branch(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        address = db.Column(db.Text)
        phone = db.Column(db.String(20))
        users = db.relationship('User', backref='branch', lazy=True)
        products = db.relationship('Product', backref='branch', lazy=True)

    class Category(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        description = db.Column(db.Text)
        products = db.relationship('Product', backref='category', lazy=True)

    class Product(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(200), nullable=False)
        code = db.Column(db.String(50), unique=True, nullable=False)
        description = db.Column(db.Text)
        purchase_price = db.Column(db.Float, nullable=False)
        selling_price = db.Column(db.Float, nullable=False)
        quantity = db.Column(db.Integer, default=0)
        min_quantity = db.Column(db.Integer, default=5)
        category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
        branch_id = db.Column(db.Integer, db.ForeignKey('branch.id'))
        image_path = db.Column(db.String(200))
        expiry_date = db.Column(db.Date)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    class Customer(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(120))
        phone = db.Column(db.String(20))
        address = db.Column(db.Text)
        loyalty_points = db.Column(db.Integer, default=0)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        invoices = db.relationship('Invoice', backref='customer', lazy=True)

    class Supplier(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(120))
        phone = db.Column(db.String(20))
        address = db.Column(db.Text)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)

    class Invoice(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        invoice_number = db.Column(db.String(50), unique=True, nullable=False)
        customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
        branch_id = db.Column(db.Integer, db.ForeignKey('branch.id'))
        invoice_type = db.Column(db.String(20), default='cash')  # cash, credit, visa
        subtotal = db.Column(db.Float, default=0)
        tax_amount = db.Column(db.Float, default=0)
        discount_amount = db.Column(db.Float, default=0)
        total_amount = db.Column(db.Float, default=0)
        paid_amount = db.Column(db.Float, default=0)
        status = db.Column(db.String(20), default='pending')  # pending, paid, cancelled
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        due_date = db.Column(db.Date)
        
        items = db.relationship('InvoiceItem', backref='invoice', lazy=True, cascade='all, delete-orphan')

    class InvoiceItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'))
        product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
        quantity = db.Column(db.Integer, nullable=False)
        unit_price = db.Column(db.Float, nullable=False)
        total_price = db.Column(db.Float, nullable=False)

    class Purchase(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
        branch_id = db.Column(db.Integer, db.ForeignKey('branch.id'))
        total_amount = db.Column(db.Float, default=0)
        status = db.Column(db.String(20), default='pending')
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        items = db.relationship('PurchaseItem', backref='purchase', lazy=True, cascade='all, delete-orphan')

    class PurchaseItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        purchase_id = db.Column(db.Integer, db.ForeignKey('purchase.id'))
        product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
        quantity = db.Column(db.Integer, nullable=False)
        unit_price = db.Column(db.Float, nullable=False)
        total_price = db.Column(db.Float, nullable=False)

    class Return(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'))
        reason = db.Column(db.Text)
        total_amount = db.Column(db.Float, default=0)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        items = db.relationship('ReturnItem', backref='return_record', lazy=True, cascade='all, delete-orphan')

    class ReturnItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        return_id = db.Column(db.Integer, db.ForeignKey('return.id'))
        product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
        quantity = db.Column(db.Integer, nullable=False)
        unit_price = db.Column(db.Float, nullable=False)
        total_price = db.Column(db.Float, nullable=False)

    class Expense(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        description = db.Column(db.String(200), nullable=False)
        amount = db.Column(db.Float, nullable=False)
        category = db.Column(db.String(100))
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
        branch_id = db.Column(db.Integer, db.ForeignKey('branch.id'))
        date = db.Column(db.Date, nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)

    class Tax(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        rate = db.Column(db.Float, nullable=False)
        is_active = db.Column(db.Boolean, default=True)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)

    class LoyaltyProgram(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
        points_earned = db.Column(db.Integer, default=0)
        points_redeemed = db.Column(db.Integer, default=0)
        current_balance = db.Column(db.Integer, default=0)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Make models available globally
    globals().update(locals()) 