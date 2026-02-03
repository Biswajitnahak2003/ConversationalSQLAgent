"""Seed database with sample e-commerce data."""

import random
from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine, text


def seed_database():
    """Populate database with realistic sample data."""
    
    # Get database path
    base_dir = Path(__file__).parent.parent.parent
    db_path = base_dir / "data" / "ecommerce.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    engine = create_engine(f"sqlite:///{db_path}", echo=False)
    
    # Read and execute schema
    schema_path = Path(__file__).parent / "schema.sql"
    with open(schema_path, "r") as f:
        schema_sql = f.read()
    
    with engine.connect() as conn:
        for statement in schema_sql.split(";"):
            if statement.strip():
                conn.execute(text(statement))
        conn.commit()
    
    # Sample data
    categories = [
        ("Electronics", "Electronic devices and gadgets"),
        ("Clothing", "Apparel and fashion items"),
        ("Books", "Books and educational materials"),
        ("Home & Kitchen", "Home appliances and kitchenware"),
        ("Sports", "Sports equipment and accessories"),
    ]
    
    products = [
        # Electronics
        ("Laptop Pro 15", "High-performance laptop with 16GB RAM", 89999.00, 50, 1),
        ("Wireless Earbuds", "Bluetooth 5.0 with noise cancellation", 4999.00, 200, 1),
        ("Smartphone X12", "6.5 inch display, 128GB storage", 34999.00, 100, 1),
        ("Smart Watch", "Fitness tracker with heart rate monitor", 7999.00, 150, 1),
        ("Tablet 10", "10-inch tablet with stylus support", 24999.00, 75, 1),
        # Clothing
        ("Cotton T-Shirt", "100% cotton, multiple colors", 599.00, 500, 2),
        ("Denim Jeans", "Classic fit denim jeans", 1499.00, 300, 2),
        ("Winter Jacket", "Warm insulated jacket", 2999.00, 100, 2),
        ("Sneakers", "Comfortable running shoes", 3499.00, 200, 2),
        ("Formal Shirt", "Business casual shirt", 1299.00, 250, 2),
        # Books
        ("Python Programming", "Complete guide to Python", 599.00, 100, 3),
        ("Data Science Handbook", "Introduction to data science", 799.00, 80, 3),
        ("Machine Learning Basics", "ML fundamentals for beginners", 899.00, 60, 3),
        ("Web Development", "Full stack web development", 699.00, 90, 3),
        ("Business Strategy", "Strategic management guide", 549.00, 70, 3),
        # Home & Kitchen
        ("Coffee Maker", "Automatic drip coffee maker", 3999.00, 100, 4),
        ("Blender", "High-speed kitchen blender", 2499.00, 120, 4),
        ("Air Fryer", "Oil-free cooking appliance", 5999.00, 80, 4),
        ("Cookware Set", "5-piece non-stick cookware", 4499.00, 60, 4),
        ("Water Purifier", "RO water purification system", 12999.00, 40, 4),
        # Sports
        ("Yoga Mat", "Non-slip exercise mat", 999.00, 200, 5),
        ("Dumbbells Set", "Adjustable weight dumbbells", 3999.00, 100, 5),
        ("Cricket Bat", "Professional willow bat", 2999.00, 80, 5),
        ("Football", "Official size football", 899.00, 150, 5),
        ("Fitness Band", "Resistance exercise bands", 499.00, 300, 5),
    ]
    
    customers = [
        ("Rahul", "Sharma", "rahul.sharma@email.com", "9876543210", "Mumbai"),
        ("Priya", "Patel", "priya.patel@email.com", "9876543211", "Delhi"),
        ("Amit", "Kumar", "amit.kumar@email.com", "9876543212", "Bangalore"),
        ("Sneha", "Reddy", "sneha.reddy@email.com", "9876543213", "Hyderabad"),
        ("Vikram", "Singh", "vikram.singh@email.com", "9876543214", "Chennai"),
        ("Ananya", "Gupta", "ananya.gupta@email.com", "9876543215", "Pune"),
        ("Rohan", "Joshi", "rohan.joshi@email.com", "9876543216", "Kolkata"),
        ("Kavya", "Nair", "kavya.nair@email.com", "9876543217", "Kochi"),
        ("Arjun", "Mehta", "arjun.mehta@email.com", "9876543218", "Ahmedabad"),
        ("Divya", "Iyer", "divya.iyer@email.com", "9876543219", "Jaipur"),
        ("Sanjay", "Verma", "sanjay.verma@email.com", "9876543220", "Lucknow"),
        ("Neha", "Agarwal", "neha.agarwal@email.com", "9876543221", "Chandigarh"),
        ("Karan", "Malhotra", "karan.malhotra@email.com", "9876543222", "Gurgaon"),
        ("Pooja", "Saxena", "pooja.saxena@email.com", "9876543223", "Noida"),
        ("Rajesh", "Pillai", "rajesh.pillai@email.com", "9876543224", "Trivandrum"),
    ]
    
    with engine.connect() as conn:
        # Insert categories
        for name, desc in categories:
            conn.execute(text(
                "INSERT OR IGNORE INTO categories (name, description) VALUES (:name, :desc)"
            ), {"name": name, "desc": desc})
        
        # Insert products
        for name, desc, price, stock, cat_id in products:
            conn.execute(text(
                """INSERT OR IGNORE INTO products (name, description, price, stock_quantity, category_id) 
                   VALUES (:name, :desc, :price, :stock, :cat_id)"""
            ), {"name": name, "desc": desc, "price": price, "stock": stock, "cat_id": cat_id})
        
        # Insert customers
        for fname, lname, email, phone, city in customers:
            conn.execute(text(
                """INSERT OR IGNORE INTO customers (first_name, last_name, email, phone, city) 
                   VALUES (:fname, :lname, :email, :phone, :city)"""
            ), {"fname": fname, "lname": lname, "email": email, "phone": phone, "city": city})
        
        conn.commit()
        
        # Generate orders
        statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
        
        for _ in range(50):
            customer_id = random.randint(1, len(customers))
            days_ago = random.randint(0, 90)
            order_date = datetime.now() - timedelta(days=days_ago)
            status = random.choice(statuses)
            
            # Create order
            result = conn.execute(text(
                """INSERT INTO orders (customer_id, order_date, status, shipping_address) 
                   VALUES (:cid, :odate, :status, :addr)"""
            ), {
                "cid": customer_id,
                "odate": order_date.strftime("%Y-%m-%d %H:%M:%S"),
                "status": status,
                "addr": f"{customers[customer_id-1][4]}, India"
            })
            conn.commit()
            
            # Get the order ID
            order_id_result = conn.execute(text("SELECT last_insert_rowid()"))
            order_id = order_id_result.fetchone()[0]
            
            # Add 1-4 items per order
            total = 0
            num_items = random.randint(1, 4)
            used_products = set()
            
            for _ in range(num_items):
                product_id = random.randint(1, len(products))
                while product_id in used_products:
                    product_id = random.randint(1, len(products))
                used_products.add(product_id)
                
                quantity = random.randint(1, 3)
                unit_price = products[product_id-1][2]
                total += unit_price * quantity
                
                conn.execute(text(
                    """INSERT INTO order_items (order_id, product_id, quantity, unit_price) 
                       VALUES (:oid, :pid, :qty, :price)"""
                ), {"oid": order_id, "pid": product_id, "qty": quantity, "price": unit_price})
            
            # Update order total
            conn.execute(text(
                "UPDATE orders SET total_amount = :total WHERE id = :oid"
            ), {"total": total, "oid": order_id})
            
            conn.commit()
    
    print(f"✅ Database seeded successfully at: {db_path}")
    print(f"   - {len(categories)} categories")
    print(f"   - {len(products)} products")
    print(f"   - {len(customers)} customers")
    print(f"   - 50 orders with items")


if __name__ == "__main__":
    seed_database()
