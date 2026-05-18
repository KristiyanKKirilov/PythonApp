from dataclasses import dataclass

@dataclass
class Product:
    id: int
    name: str
    category: str
    price: float
    quantity: int
    description: str = ""

@dataclass
class Customer:
    id: int
    name: str
    email: str
    phone: str
    address: str
