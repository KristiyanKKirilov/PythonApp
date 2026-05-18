from datetime import datetime
from database import DbContext

class ProductRepository:
    def __init__(self, db: DbContext):
        self.db = db

    def all(self, search=""):
        q = "%%%s%%" % search
        with self.db.connect() as con:
            return con.execute("""
                SELECT id, name, category, price, quantity, description
                FROM products
                WHERE name LIKE ? OR category LIKE ? OR description LIKE ?
                ORDER BY id DESC
            """, (q, q, q)).fetchall()

    def get(self, product_id):
        with self.db.connect() as con:
            return con.execute("SELECT id, name, category, price, quantity, description FROM products WHERE id=?", (product_id,)).fetchone()

    def save(self, name, category, price, quantity, description, product_id=None):
        with self.db.connect() as con:
            if product_id:
                con.execute("UPDATE products SET name=?, category=?, price=?, quantity=?, description=? WHERE id=?",
                            (name, category, price, quantity, description, product_id))
            else:
                con.execute("INSERT INTO products(name, category, price, quantity, description) VALUES(?,?,?,?,?)",
                            (name, category, price, quantity, description))
        self.db.log("Saved product %s" % name)

    def delete(self, product_id):
        with self.db.connect() as con:
            con.execute("DELETE FROM products WHERE id=?", (product_id,))
        self.db.log("Deleted product %s" % product_id)

class CustomerRepository:
    def __init__(self, db: DbContext):
        self.db = db

    def all(self, search=""):
        q = "%%%s%%" % search
        with self.db.connect() as con:
            return con.execute("""
                SELECT id, name, email, phone, address
                FROM customers
                WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
                ORDER BY id DESC
            """, (q, q, q)).fetchall()

    def save(self, name, email, phone, address):
        with self.db.connect() as con:
            con.execute("INSERT INTO customers(name, email, phone, address) VALUES(?,?,?,?)",
                        (name, email, phone, address))
        self.db.log("Saved customer %s" % name)

class OrderRepository:
    def __init__(self, db: DbContext):
        self.db = db

    def create(self, customer_id, product_id, quantity, payment_method):
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.db.connect() as con:
            product = con.execute("SELECT id, name, price, quantity FROM products WHERE id=?", (product_id,)).fetchone()
            if not product:
                raise ValueError("Product not found")
            if product[3] < quantity:
                raise ValueError("Insufficient stock. Available: %s" % product[3])
            customer = con.execute("SELECT id FROM customers WHERE id=?", (customer_id,)).fetchone()
            if not customer:
                raise ValueError("Customer not found")
            total = product[2] * quantity
            cur = con.execute("INSERT INTO orders(customer_id, order_date, status, total) VALUES(?,?,?,?)",
                              (customer_id, now, "Completed", total))
            order_id = cur.lastrowid
            con.execute("INSERT INTO order_items(order_id, product_id, quantity, unit_price) VALUES(?,?,?,?)",
                        (order_id, product_id, quantity, product[2]))
            con.execute("UPDATE products SET quantity = quantity - ? WHERE id=?", (quantity, product_id))
            con.execute("INSERT INTO payments(order_id, payment_date, method, amount, status) VALUES(?,?,?,?,?)",
                        (order_id, now, payment_method, total, "Paid"))
        self.db.log("Created order %s" % order_id)
        return order_id

    def all(self):
        with self.db.connect() as con:
            return con.execute("""
                SELECT o.id, c.name, o.order_date, o.status, o.total, p.method, p.status
                FROM orders o
                JOIN customers c ON c.id = o.customer_id
                JOIN payments p ON p.order_id = o.id
                ORDER BY o.id DESC
            """).fetchall()

    def invoice(self, order_id):
        with self.db.connect() as con:
            header = con.execute("""
                SELECT o.id, o.order_date, c.name, c.email, c.phone, c.address, o.total, p.method, p.status
                FROM orders o
                JOIN customers c ON c.id = o.customer_id
                JOIN payments p ON p.order_id = o.id
                WHERE o.id=?
            """, (order_id,)).fetchone()
            if not header:
                raise ValueError("Order not found")
            items = con.execute("""
                SELECT pr.name, oi.quantity, oi.unit_price, oi.quantity * oi.unit_price
                FROM order_items oi
                JOIN products pr ON pr.id = oi.product_id
                WHERE oi.order_id=?
            """, (order_id,)).fetchall()
        lines = [
            "INVOICE #%s" % header[0],
            "Date: %s" % header[1],
            "Customer: %s" % header[2],
            "Email/Phone: %s / %s" % (header[3], header[4]),
            "Address: %s" % header[5],
            "=" * 60
        ]
        for item in items:
            lines.append("%-25s qty:%3s unit:%8.2f line:%8.2f" % item)
        lines += ["=" * 60, "Payment: %s (%s)" % (header[7], header[8]), "TOTAL: %.2f" % header[6]]
        return "\n".join(lines)

class ReportRepository:
    def __init__(self, db: DbContext):
        self.db = db

    def dashboard(self):
        with self.db.connect() as con:
            orders, revenue = con.execute("SELECT COUNT(*), IFNULL(SUM(total), 0) FROM orders").fetchone()
            products = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            customers = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            low_stock = con.execute("SELECT COUNT(*) FROM products WHERE quantity <= 5").fetchone()[0]
            top = con.execute("""
                SELECT pr.name, IFNULL(SUM(oi.quantity),0) sold
                FROM products pr
                LEFT JOIN order_items oi ON oi.product_id = pr.id
                GROUP BY pr.id, pr.name
                ORDER BY sold DESC, pr.name
                LIMIT 5
            """).fetchall()
        return orders, revenue, products, customers, low_stock, top

    def logs(self):
        with self.db.connect() as con:
            return con.execute("SELECT id, created_at, level, message FROM app_logs ORDER BY id DESC LIMIT 200").fetchall()
