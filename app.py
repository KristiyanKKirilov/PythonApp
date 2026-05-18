import tkinter as tk
from tkinter import ttk, messagebox
from services import ShopService

class LoginView(ttk.Frame):
    def __init__(self, master, on_success):
        ttk.Frame.__init__(self, master, padding=40)
        self.on_success = on_success
        self.user = tk.StringVar(value="admin")
        self.password = tk.StringVar(value="admin")
        ttk.Label(self, text="Online Shop Admin", font=("Calibri", 24, "bold")).pack(pady=20)
        ttk.Label(self, text="Username").pack(anchor="w")
        ttk.Entry(self, textvariable=self.user, width=35).pack(pady=5)
        ttk.Label(self, text="Password").pack(anchor="w")
        ttk.Entry(self, textvariable=self.password, show="*", width=35).pack(pady=5)
        ttk.Button(self, text="Login", command=self.login).pack(pady=20)

    def login(self):
        if self.user.get() == "admin" and self.password.get() == "admin":
            self.on_success()
        else:
            messagebox.showerror("Login", "Invalid credentials")

class ProductsView(ttk.Frame):
    def __init__(self, master, service):
        ttk.Frame.__init__(self, master, padding=8)
        self.service = service
        self.selected_id = None
        self.name = tk.StringVar(); self.category = tk.StringVar(); self.price = tk.StringVar(); self.quantity = tk.StringVar(); self.search = tk.StringVar()
        self.build()
        self.refresh()

    def build(self):
        form = ttk.LabelFrame(self, text="Product form", padding=8)
        form.pack(fill="x")
        fields = [("Name", self.name), ("Category", self.category), ("Price", self.price), ("Quantity", self.quantity)]
        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i//2, column=(i%2)*2, sticky="w", padx=5, pady=5)
            ttk.Entry(form, textvariable=var, width=35).grid(row=i//2, column=(i%2)*2+1, padx=5, pady=5)
        ttk.Label(form, text="Description").grid(row=2, column=0, sticky="nw", padx=5)
        self.description = tk.Text(form, height=3, width=80)
        self.description.grid(row=2, column=1, columnspan=3, sticky="w", padx=5)
        buttons = ttk.Frame(form)
        buttons.grid(row=3, column=0, columnspan=4, sticky="w", pady=8)
        ttk.Button(buttons, text="Add", command=self.add).pack(side="left", padx=3)
        ttk.Button(buttons, text="Update", command=self.update).pack(side="left", padx=3)
        ttk.Button(buttons, text="Delete", command=self.delete).pack(side="left", padx=3)
        ttk.Button(buttons, text="Clear", command=self.clear).pack(side="left", padx=3)
        ttk.Label(buttons, text="Search").pack(side="left", padx=12)
        ttk.Entry(buttons, textvariable=self.search, width=25).pack(side="left")
        ttk.Button(buttons, text="Find", command=self.refresh).pack(side="left", padx=3)
        self.tree = ttk.Treeview(self, columns=("ID","Name","Category","Price","Qty","Description"), show="headings")
        for col in ("ID","Name","Category","Price","Qty","Description"):
            self.tree.heading(col, text=col)
        self.tree.column("ID", width=50); self.tree.column("Qty", width=70); self.tree.column("Description", width=360)
        self.tree.bind("<ButtonRelease-1>", self.select)
        self.tree.pack(fill="both", expand=True, pady=8)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for row in self.service.products.all(self.search.get()):
            self.tree.insert("", "end", values=row)

    def clear(self):
        self.selected_id = None
        self.name.set(""); self.category.set(""); self.price.set(""); self.quantity.set("")
        self.description.delete("1.0", "end")

    def select(self, event=None):
        item = self.tree.focus()
        if item:
            values = self.tree.item(item)["values"]
            self.selected_id = values[0]
            self.name.set(values[1]); self.category.set(values[2]); self.price.set(values[3]); self.quantity.set(values[4])
            self.description.delete("1.0", "end"); self.description.insert("end", values[5])

    def add(self):
        try:
            self.service.save_product(self.name.get(), self.category.get(), self.price.get(), self.quantity.get(), self.description.get("1.0", "end"))
            self.clear(); self.refresh(); messagebox.showinfo("Success", "Product saved")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def update(self):
        try:
            if not self.selected_id:
                raise ValueError("Select product first")
            self.service.save_product(self.name.get(), self.category.get(), self.price.get(), self.quantity.get(), self.description.get("1.0", "end"), self.selected_id)
            self.clear(); self.refresh(); messagebox.showinfo("Success", "Product updated")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def delete(self):
        try:
            if not self.selected_id:
                raise ValueError("Select product first")
            self.service.products.delete(self.selected_id)
            self.clear(); self.refresh()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

class CustomersView(ttk.Frame):
    def __init__(self, master, service):
        ttk.Frame.__init__(self, master, padding=8)
        self.service = service
        self.name = tk.StringVar(); self.email = tk.StringVar(); self.phone = tk.StringVar(); self.search = tk.StringVar()
        self.build(); self.refresh()

    def build(self):
        form = ttk.LabelFrame(self, text="Customer form", padding=8)
        form.pack(fill="x")
        for i, (label, var) in enumerate([("Name", self.name), ("Email", self.email), ("Phone", self.phone)]):
            ttk.Label(form, text=label).grid(row=0, column=i*2, padx=5, pady=5)
            ttk.Entry(form, textvariable=var, width=25).grid(row=0, column=i*2+1, padx=5, pady=5)
        ttk.Label(form, text="Address").grid(row=1, column=0, sticky="nw")
        self.address = tk.Text(form, height=3, width=70)
        self.address.grid(row=1, column=1, columnspan=5, sticky="w")
        ttk.Button(form, text="Add Customer", command=self.add).grid(row=2, column=1, sticky="w", pady=8)
        self.tree = ttk.Treeview(self, columns=("ID","Name","Email","Phone","Address"), show="headings")
        for col in ("ID","Name","Email","Phone","Address"):
            self.tree.heading(col, text=col)
        self.tree.column("ID", width=50); self.tree.column("Address", width=420)
        self.tree.pack(fill="both", expand=True, pady=8)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for row in self.service.customers.all(self.search.get()):
            self.tree.insert("", "end", values=row)

    def add(self):
        try:
            self.service.save_customer(self.name.get(), self.email.get(), self.phone.get(), self.address.get("1.0", "end"))
            self.name.set(""); self.email.set(""); self.phone.set(""); self.address.delete("1.0", "end")
            self.refresh(); messagebox.showinfo("Success", "Customer saved")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

class OrdersView(ttk.Frame):
    def __init__(self, master, service, products_view=None):
        ttk.Frame.__init__(self, master, padding=8)
        self.service = service
        self.products_view = products_view
        self.customer_id = tk.StringVar(); self.product_id = tk.StringVar(); self.quantity = tk.StringVar(); self.method = tk.StringVar(value="Card"); self.invoice_id = tk.StringVar()
        self.build(); self.refresh()

    def build(self):
        form = ttk.LabelFrame(self, text="New order", padding=8)
        form.pack(fill="x")
        for i, (label, var) in enumerate([("Customer ID", self.customer_id), ("Product ID", self.product_id), ("Quantity", self.quantity)]):
            ttk.Label(form, text=label).grid(row=0, column=i*2, padx=5, pady=5)
            ttk.Entry(form, textvariable=var, width=14).grid(row=0, column=i*2+1, padx=5, pady=5)
        ttk.Label(form, text="Payment").grid(row=1, column=0)
        ttk.Combobox(form, textvariable=self.method, values=("Card", "Cash", "Bank transfer"), state="readonly", width=18).grid(row=1, column=1)
        ttk.Button(form, text="Create Order", command=self.create_order).grid(row=1, column=2, padx=8)
        ttk.Label(form, text="Invoice ID").grid(row=1, column=3)
        ttk.Entry(form, textvariable=self.invoice_id, width=12).grid(row=1, column=4)
        ttk.Button(form, text="Generate Invoice", command=self.invoice).grid(row=1, column=5, padx=8)
        self.tree = ttk.Treeview(self, columns=("ID","Customer","Date","Status","Total","Method","Payment"), show="headings", height=8)
        for col in ("ID","Customer","Date","Status","Total","Method","Payment"):
            self.tree.heading(col, text=col)
        self.tree.pack(fill="x", pady=8)
        self.invoice_text = tk.Text(self, height=14, font=("Consolas", 10))
        self.invoice_text.pack(fill="both", expand=True)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for row in self.service.orders.all():
            self.tree.insert("", "end", values=row)

    def create_order(self):
        try:
            oid = self.service.orders.create(int(self.customer_id.get()), int(self.product_id.get()), int(self.quantity.get()), self.method.get())
            self.invoice_id.set(str(oid)); self.refresh(); messagebox.showinfo("Success", "Order created")
            if self.products_view:
                self.products_view.refresh()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def invoice(self):
        try:
            self.invoice_text.delete("1.0", "end")
            self.invoice_text.insert("end", self.service.orders.invoice(int(self.invoice_id.get())))
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

class ReportsView(ttk.Frame):
    def __init__(self, master, service):
        ttk.Frame.__init__(self, master, padding=20)
        self.service = service
        self.label = ttk.Label(self, text="", font=("Calibri", 16), justify="left")
        self.label.pack(anchor="w")
        ttk.Button(self, text="Refresh", command=self.refresh).pack(anchor="w", pady=10)
        self.top = ttk.Treeview(self, columns=("Product", "Sold"), show="headings", height=6)
        self.top.heading("Product", text="Top products"); self.top.heading("Sold", text="Sold qty")
        self.top.pack(fill="x", pady=10)
        self.refresh()

    def refresh(self):
        orders, revenue, products, customers, low_stock, top = self.service.reports.dashboard()
        self.label.config(text="Orders: %s\nRevenue: %.2f\nProducts: %s\nCustomers: %s\nLow stock: %s" % (orders, revenue, products, customers, low_stock))
        self.top.delete(*self.top.get_children())
        for row in top:
            self.top.insert("", "end", values=row)

class LogsView(ttk.Frame):
    def __init__(self, master, service):
        ttk.Frame.__init__(self, master, padding=8)
        self.service = service
        ttk.Button(self, text="Refresh", command=self.refresh).pack(anchor="w")
        self.tree = ttk.Treeview(self, columns=("ID","Created","Level","Message"), show="headings")
        for col in ("ID","Created","Level","Message"):
            self.tree.heading(col, text=col)
        self.tree.column("Message", width=650)
        self.tree.pack(fill="both", expand=True, pady=8)
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for row in self.service.reports.logs():
            self.tree.insert("", "end", values=row)

class App(tk.Tk):
    def __init__(self):
        tk.Tk.__init__(self)
        self.title("Online Shop Management - K1")
        self.geometry("1200x760")
        self.service = ShopService()
        self.login = LoginView(self, self.show_admin)
        self.login.pack(fill="both", expand=True)

    def show_admin(self):
        self.login.destroy()
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=8, pady=8)
        products = ProductsView(notebook, self.service)
        customers = CustomersView(notebook, self.service)
        orders = OrdersView(notebook, self.service, products)
        reports = ReportsView(notebook, self.service)
        logs = LogsView(notebook, self.service)
        notebook.add(products, text="Products")
        notebook.add(customers, text="Customers")
        notebook.add(orders, text="Orders")
        notebook.add(reports, text="Reports")
        notebook.add(logs, text="Logs")

if __name__ == "__main__":
    App().mainloop()
