from flask import Flask, render_template, request, redirect, url_for, flash, send_file, make_response
import sqlite3
import csv
import io
import os
from models import *

app = Flask(__name__)
app.secret_key = "buzzing-nectar-mvp-secret-key-2024"

def init_database():
    """Initialize the database with tables if they don't exist"""
    conn = get_db_connection()
    
    # Create products table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            size TEXT,
            price INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create sales table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            total INTEGER NOT NULL,
            customer_name TEXT,
            customer_phone TEXT,
            payment_method TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    ''')
    
    # Create expenses table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            category TEXT,
            amount INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database tables initialized!")

# Initialize database when app starts
init_database()

# Dashboard
@app.route('/')
def dashboard():
    total_sales = get_total_sales()
    total_expenses = get_total_expenses()
    profit = get_profit()
    top_product = get_top_product()
    recent_receipts = get_recent_sales()
    recent_expenses = get_recent_expenses()
    
    return render_template('dashboard.html',
                         total_sales=total_sales,
                         total_expenses=total_expenses,
                         profit=profit,
                         top_product=top_product,
                         recent_receipts=recent_receipts,
                         recent_expenses=recent_expenses)

# Products
@app.route('/products', methods=['GET', 'POST'])
def products():
    if request.method == 'POST':
        name = request.form['name']
        size = request.form['size']
        price = int(request.form['price'])
        
        add_product(name, size, price)
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    
    products = get_all_products()
    return render_template('products.html', products=products)

# Add Sale - FIXED: Renamed the route function to avoid conflict
@app.route('/add_sale', methods=['GET', 'POST'])
def add_sale_route():  # Changed from add_sale to add_sale_route
    if request.method == 'POST':
        product_id = int(request.form['product_id'])
        quantity = int(request.form['quantity'])
        customer_name = request.form.get('customer_name', '')
        customer_phone = request.form.get('customer_phone', '')
        payment_method = request.form.get('payment_method', 'cash')
        
        # Now calling the model function correctly
        sale_id = add_sale(product_id, quantity, customer_name, customer_phone, payment_method)
        if sale_id:
            flash('Sale recorded successfully!', 'success')
            return redirect(url_for('receipt', id=sale_id))
        else:
            flash('Error recording sale!', 'error')
            return redirect(url_for('add_sale_route'))
    
    products = get_all_products()
    return render_template('add_sale.html', products=products)

# Receipt
@app.route('/receipt/<int:id>')
def receipt(id):
    sale = get_sale_by_id(id)
    if not sale:
        flash('Receipt not found!', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('receipt_print.html', sale=sale)

# Receipts List
@app.route('/receipts')
def receipts():
    receipts = get_all_sales()
    return render_template('receipts.html', receipts=receipts)

# Add Expense
@app.route('/add_expense', methods=['GET', 'POST'])
def add_expense():
    if request.method == 'POST':
        description = request.form['description']
        category = request.form.get('category', 'General')
        amount = int(request.form['amount'])
        
        add_expense_model(description, category, amount)  # Renamed to avoid conflict
        flash('Expense added successfully!', 'success')
        return redirect(url_for('expenses'))
    
    return render_template('add_expense.html')

# Expenses List
@app.route('/expenses')
def expenses():
    expenses = get_all_expenses()
    return render_template('expenses.html', expenses=expenses)

# Export Sales CSV
@app.route('/export/sales')
def export_sales():
    sales = get_all_sales()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Product', 'Size', 'Quantity', 'Total', 'Customer Name', 'Customer Phone', 'Payment Method', 'Date'])
    
    for sale in sales:
        writer.writerow([
            sale['id'], sale['name'], sale['size'], sale['quantity'], sale['total'],
            sale['customer_name'], sale['customer_phone'], sale['payment_method'], sale['created_at']
        ])
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=sales_export.csv"
    response.headers["Content-type"] = "text/csv"
    return response

# Export Expenses CSV
@app.route('/export/expenses')
def export_expenses():
    expenses = get_all_expenses()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Description', 'Category', 'Amount', 'Date'])
    
    for expense in expenses:
        writer.writerow([
            expense['id'], expense['description'], expense['category'], 
            expense['amount'], expense['created_at']
        ])
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=expenses_export.csv"
    response.headers["Content-type"] = "text/csv"
    return response

# Route to reset and seed database (for development)
@app.route('/reset-db')
def reset_db():
    init_database()
    # Run seed to add sample data
    import seed
    seed.seed_database()
    flash('Database reset and seeded with sample data!', 'success')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Ensure database is initialized
    if not os.path.exists('database.db'):
        init_database()
        # Seed with sample data
        import seed
        seed.seed_database()
    
    app.run(host='0.0.0.0', port=3000, debug=True)