from database import DbContext
from repositories import ProductRepository, CustomerRepository, OrderRepository, ReportRepository

class ShopService:
    def __init__(self):
        self.db = DbContext()
        self.products = ProductRepository(self.db)
        self.customers = CustomerRepository(self.db)
        self.orders = OrderRepository(self.db)
        self.reports = ReportRepository(self.db)

    def validate_product(self, name, price, quantity):
        if not name.strip():
            raise ValueError("Product name is required")
        price = float(price)
        quantity = int(quantity)
        if price < 0 or quantity < 0:
            raise ValueError("Price and quantity cannot be negative")
        return price, quantity

    def save_product(self, name, category, price, quantity, description, product_id=None):
        price, quantity = self.validate_product(name, price, quantity)
        self.products.save(name.strip(), category.strip(), price, quantity, description.strip(), product_id)

    def save_customer(self, name, email, phone, address):
        if not name.strip() or not email.strip():
            raise ValueError("Customer name and email are required")
        self.customers.save(name.strip(), email.strip(), phone.strip(), address.strip())
