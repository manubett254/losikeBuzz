import sqlite3
import os

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def seed_database():
    """Seed the database with sample data"""
    conn = get_db_connection()
    
    # Clear existing data (optional - for fresh start)
    conn.execute('DELETE FROM products')
    conn.execute('DELETE FROM sales')
    conn.execute('DELETE FROM expenses')
    
    # Sample products
    products = [
        ("Honey", "1kg", 1000),
        ("Honey", "500g", 450),
        ("Honey", "250g", 250),
        ("Honey", "150g", 150)
    ]
    
    # Insert products
    c = conn.cursor()
    c.executemany("INSERT INTO products (name, size, price) VALUES (?, ?, ?)", products)
    
    # Get product IDs for creating sales
    product_1kg = c.execute("SELECT id FROM products WHERE name='Honey' AND size='1kg'").fetchone()['id']
    product_500g = c.execute("SELECT id FROM products WHERE name='Honey' AND size='500g'").fetchone()['id']
    
    # Sample sales
    sales = [
        (product_1kg, 2, 2000, 'John Doe', '0712345678', 'cash'),
        (product_500g, 1, 450, 'Jane Smith', '0723456789', 'mpesa'),
        (product_1kg, 1, 1000, 'Mike Johnson', '0734567890', 'cash'),
        (product_500g, 3, 1350, 'Sarah Williams', '0745678901', 'mpesa')
    ]
    
    c.executemany('''
        INSERT INTO sales (product_id, quantity, total, customer_name, customer_phone, payment_method)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sales)
    
    # Sample expenses
    expenses = [
        ('Jar supplies', 'Supplies', 500),
        ('Transport to market', 'Transport', 300),
        ('Packaging materials', 'Packaging', 250),
        ('Marketing flyers', 'Marketing', 150)
    ]
    
    c.executemany('''
        INSERT INTO expenses (description, category, amount)
        VALUES (?, ?, ?)
    ''', expenses)
    
    conn.commit()
    conn.close()
    print("✅ Database seeded with sample data!")

if __name__ == "__main__":
    # First ensure database exists and tables are created
    from app import init_database
    init_database()
    seed_database()