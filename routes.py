from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user, login_user, logout_user
from models import db, User, Customer, Product, Invoice, InvoiceItem, Category
from datetime import datetime, timedelta
import json

# Get the Flask app instance
# Get the Flask app instance
from app import app

# Authentication routes
@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    # Get dashboard statistics
    total_sales = db.session.query(db.func.sum(Invoice.total_amount)).filter(Invoice.status == 'paid').scalar() or 0
    total_customers = Customer.query.count()
    total_products = Product.query.count()
    low_stock_products = Product.query.filter(Product.quantity <= Product.min_quantity).count()
    
    # Get recent invoices
    recent_invoices = Invoice.query.order_by(Invoice.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         total_sales=total_sales,
                         total_customers=total_customers,
                         total_products=total_products,
                         low_stock_products=low_stock_products,
                         recent_invoices=recent_invoices)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# Sales routes
@app.route('/sales')
@login_required
def sales_list():
    invoices = Invoice.query.order_by(Invoice.created_at.desc()).all()
    return render_template('sales/list.html', invoices=invoices)

@app.route('/sales/new', methods=['GET', 'POST'])
@login_required
def new_sale():
    if request.method == 'POST':
        data = request.get_json()
        
        # Create new invoice
        invoice = Invoice(
            invoice_number=f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            customer_id=data.get('customer_id'),
            user_id=current_user.id,
            branch_id=current_user.branch_id,
            invoice_type=data.get('invoice_type', 'cash'),
            subtotal=data.get('subtotal', 0),
            tax_amount=data.get('tax_amount', 0),
            discount_amount=data.get('discount_amount', 0),
            total_amount=data.get('total_amount', 0),
            status='pending'
        )
        
        db.session.add(invoice)
        db.session.commit()
        
        # Add invoice items
        for item_data in data.get('items', []):
            item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=item_data['product_id'],
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                total_price=item_data['total_price']
            )
            db.session.add(item)
            
            # Update product quantity
            product = Product.query.get(item_data['product_id'])
            if product:
                product.quantity -= item_data['quantity']
        
        db.session.commit()
        flash('تم إنشاء الفاتورة بنجاح', 'success')
        return jsonify({'success': True, 'invoice_id': invoice.id})
    
    customers = Customer.query.all()
    products = Product.query.filter(Product.quantity > 0).all()
    return render_template('sales/new.html', customers=customers, products=products)

# Inventory routes
@app.route('/inventory')
@login_required
def inventory_list():
    products = Product.query.all()
    return render_template('inventory/list.html', products=products)

@app.route('/inventory/new', methods=['GET', 'POST'])
@login_required
def new_product():
    if request.method == 'POST':
        name = request.form.get('name')
        code = request.form.get('code')
        description = request.form.get('description')
        purchase_price = float(request.form.get('purchase_price'))
        selling_price = float(request.form.get('selling_price'))
        quantity = int(request.form.get('quantity'))
        min_quantity = int(request.form.get('min_quantity'))
        category_id = request.form.get('category_id')
        branch_id = current_user.branch_id
        
        product = Product(
            name=name,
            code=code,
            description=description,
            purchase_price=purchase_price,
            selling_price=selling_price,
            quantity=quantity,
            min_quantity=min_quantity,
            category_id=category_id,
            branch_id=branch_id
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('تم إضافة المنتج بنجاح', 'success')
        return redirect(url_for('inventory_list'))
    
    categories = Category.query.all()
    return render_template('inventory/new.html', categories=categories)

# Customer routes
@app.route('/customers')
@login_required
def customers_list():
    customers = Customer.query.all()
    return render_template('customers/list.html', customers=customers)

@app.route('/customers/new', methods=['GET', 'POST'])
@login_required
def new_customer():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        
        customer = Customer(
            name=name,
            email=email,
            phone=phone,
            address=address
        )
        
        db.session.add(customer)
        db.session.commit()
        
        flash('تم إضافة العميل بنجاح', 'success')
        return redirect(url_for('customers_list'))
    
    return render_template('customers/new.html')

# Reports routes
@app.route('/reports')
@login_required
def reports():
    return render_template('reports/index.html')

@app.route('/reports/sales')
@login_required
def sales_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Invoice.query.filter(Invoice.status == 'paid')
    
    if start_date:
        query = query.filter(Invoice.created_at >= start_date)
    if end_date:
        query = query.filter(Invoice.created_at <= end_date)
    
    invoices = query.all()
    total_sales = sum(invoice.total_amount for invoice in invoices)
    
    return render_template('reports/sales.html', 
                         invoices=invoices, 
                         total_sales=total_sales,
                         start_date=start_date,
                         end_date=end_date)

# API routes for AJAX requests
@app.route('/api/products')
@login_required
def api_products():
    products = Product.query.filter(Product.quantity > 0).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'code': p.code,
        'selling_price': p.selling_price,
        'quantity': p.quantity
    } for p in products])

@app.route('/api/customers')
@login_required
def api_customers():
    customers = Customer.query.all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'phone': c.phone
    } for c in customers]) 