import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'serverLess.settings')
django.setup()

from core.models import Cliente, Producto, Venta, DetalleVenta
from decimal import Decimal
import random

TENANT = 2

clientes_data = [
    "Ana García", "Carlos López", "María Fernández", "Juan Martínez", "Laura Sánchez",
    "Pedro Rodríguez", "Sofía González", "Diego Herrera", "Valentina Torres", "Andrés Ramírez",
]

productos_data = [
    ("Laptop HP 15",       12,  850.00),
    ("Mouse Inalámbrico",  45,   25.50),
    ("Teclado Mecánico",   30,   75.00),
    ("Monitor 24\"",       18,  320.00),
    ("Auriculares BT",     25,   55.00),
    ("Disco SSD 1TB",      40,  110.00),
    ("Memoria RAM 16GB",   35,   65.00),
    ("Webcam HD",          20,   48.00),
    ("Hub USB-C",          50,   22.00),
    ("Impresora Laser",    10,  230.00),
]

print("Cargando clientes...")
clientes = []
for nombre in clientes_data:
    c, _ = Cliente.objects.get_or_create(nombre=nombre, tenant_id=TENANT)
    clientes.append(c)
print(f"  {len(clientes)} clientes OK")

print("Cargando productos...")
productos = []
for nombre, stock, precio in productos_data:
    p, _ = Producto.objects.get_or_create(
        nombre=nombre, tenant_id=TENANT,
        defaults={'stock_actual': stock, 'precio': Decimal(str(precio))}
    )
    productos.append(p)
print(f"  {len(productos)} productos OK")

print("Cargando ventas...")
ventas_creadas = 0
for i in range(10):
    cliente  = random.choice(clientes)
    cantidad = random.randint(1, 5)
    # cada venta puede tener 1 o 2 productos
    prods_venta = random.sample(productos, k=random.randint(1, 2))
    total = sum(p.precio * cantidad for p in prods_venta)
    v = Venta.objects.create(cliente=cliente, tenant_id=TENANT, total=total)
    for producto in prods_venta:
        DetalleVenta.objects.create(venta=v, producto=producto, cantidad=cantidad, precio=producto.precio)
    ventas_creadas += 1
print(f"  {ventas_creadas} ventas OK")

print("\nDatos cargados correctamente.")
