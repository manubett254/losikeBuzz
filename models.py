import sqlite3
from datetime import datetime

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_total_sales():
    conn = get_db_connection()
    try:
        result = conn.execute('SELECT SUM(total) as total FROM sales').fetchone()
        return result['total'] or 0
    except sqlite3.OperationalError:
        # Table doesn't exist yet
        return 0
    finally:
        conn.close()

def get_total_expenses():
    conn = get_db_connection()
    try:
        result = conn.execute('SELECT SUM(amount) as total FROM expenses').fetchone()
        return result['total'] or 0
    except sqlite3.OperationalError:
        # Table doesn't exist yet
        return 0
    finally:
        conn.close()

def get_profit():
    return get_total_sales() - get_total_expenses()

def get_top_product():
    conn = get_db_connection()
    try:
        result = conn.execute('''
            SELECT p.name, p.size, SUM(s.quantity) as total_sold
            FROM sales s 
            JOIN products p ON s.product_id = p.id 
            GROUP BY p.id 
            ORDER BY total_sold DESC 
            LIMIT 1
        ''').fetchone()
        return result
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()

def get_recent_sales(limit=10):
    conn = get_db_connection()
    try:
        sales = conn.execute('''
            SELECT s.*, p.name, p.size, p.price 
            FROM sales s 
            JOIN products p ON s.product_id = p.id 
            ORDER BY s.created_at DESC 
            LIMIT ?
        ''', (limit,)).fetchall()
        return sales
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()

def get_recent_expenses(limit=10):
    conn = get_db_connection()
    try:
        expenses = conn.execute('''
            SELECT * FROM expenses 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (limit,)).fetchall()
        return expenses
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()

def get_all_products():
    conn = get_db_connection()
    try:
        products = conn.execute('SELECT * FROM products ORDER BY created_at DESC').fetchall()
        return products
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()

def get_product_by_id(product_id):
    conn = get_db_connection()
    try:
        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
        return product
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()

def add_product(name, size, price):
    conn = get_db_connection()
    try:
        cursor = conn.execute('INSERT INTO products (name, size, price) VALUES (?, ?, ?)', 
                             (name, size, price))
        conn.commit()
        product_id = cursor.lastrowid
        return product_id
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()

# This is the model function that handles adding sales
def add_sale(product_id, quantity, customer_name, customer_phone, payment_method):
    conn = get_db_connection()
    try:
        product = get_product_by_id(product_id)
        if not product:
            return None
            
        total = product['price'] * quantity
        
        cursor = conn.execute('''
            INSERT INTO sales (product_id, quantity, total, customer_name, customer_phone, payment_method)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (product_id, quantity, total, customer_name, customer_phone, payment_method))
        
        conn.commit()
        sale_id = cursor.lastrowid
        return sale_id
    except sqlite3.OperationalError as e:
        print(f"Error adding sale: {e}")
        return None
    finally:
        conn.close()

# Renamed to avoid conflict with route function
def add_expense_model(description, category, amount):
    conn = get_db_connection()
    try:
        cursor = conn.execute('INSERT INTO expenses (description, category, amount) VALUES (?, ?, ?)',
                             (description, category, amount))
        conn.commit()
        expense_id = cursor.lastrowid
        return expense_id
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()

def get_sale_by_id(sale_id):
    conn = get_db_connection()
    try:
        sale = conn.execute('''
            SELECT s.*, p.name, p.size, p.price 
            FROM sales s 
            JOIN products p ON s.product_id = p.id 
            WHERE s.id = ?
        ''', (sale_id,)).fetchone()
        return sale
    except sqlite3.OperationalError:
        return None
    finally:
        conn.close()

def get_all_sales():
    conn = get_db_connection()
    try:
        sales = conn.execute('''
            SELECT s.*, p.name, p.size 
            FROM sales s 
            JOIN products p ON s.product_id = p.id 
            ORDER BY s.created_at DESC
        ''').fetchall()
        return sales
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()

def get_all_expenses():
    conn = get_db_connection()
    try:
        expenses = conn.execute('SELECT * FROM expenses ORDER BY created_at DESC').fetchall()
        return expenses
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()