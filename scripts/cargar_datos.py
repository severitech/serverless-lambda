"""
Script de semilla — puebla la base de datos con datos de prueba.
Ejecutar desde la raíz del proyecto:
    python scripts/cargar_datos.py
"""
import os
import sys
import random
from decimal import Decimal
from pathlib import Path

# Agrega la raíz del proyecto al path para que Django encuentre los módulos
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'serverLess.settings')

import django
django.setup()

from clientes.models import Cliente
from productos.models import Producto
from ventas.models import Venta, DetalleVenta

# ── Datos de prueba ─────────────────────────────────────────────────────────

TENANT = 2

NOMBRES_CLIENTES = [
    'Ana García', 'Carlos López', 'María Fernández', 'Juan Martínez', 'Laura Sánchez',
    'Pedro Rodríguez', 'Sofía González', 'Diego Herrera', 'Valentina Torres', 'Andrés Ramírez',
]

CATALOGO_PRODUCTOS = [
    ('Laptop HP 15',       12,  850.00),
    ('Mouse Inalámbrico',  45,   25.50),
    ('Teclado Mecánico',   30,   75.00),
    ('Monitor 24"',        18,  320.00),
    ('Auriculares BT',     25,   55.00),
    ('Disco SSD 1TB',      40,  110.00),
    ('Memoria RAM 16GB',   35,   65.00),
    ('Webcam HD',          20,   48.00),
    ('Hub USB-C',          50,   22.00),
    ('Impresora Laser',    10,  230.00),
]

# ── Carga de clientes ───────────────────────────────────────────────────────

print('Cargando clientes...')
clientes = []
for nombre in NOMBRES_CLIENTES:
    cliente, _ = Cliente.objects.get_or_create(nombre=nombre, tenant_id=TENANT)
    clientes.append(cliente)
print(f'  {len(clientes)} clientes OK')

# ── Carga de productos ──────────────────────────────────────────────────────

print('Cargando productos...')
productos = []
for nombre, stock, precio in CATALOGO_PRODUCTOS:
    producto, _ = Producto.objects.get_or_create(
        nombre=nombre,
        tenant_id=TENANT,
        defaults={'stock_actual': stock, 'precio': Decimal(str(precio))},
    )
    productos.append(producto)
print(f'  {len(productos)} productos OK')

# ── Carga de ventas ─────────────────────────────────────────────────────────

print('Cargando ventas...')
ventas_creadas = 0
for _ in range(10):
    cliente          = random.choice(clientes)
    prods_en_venta   = random.sample(productos, k=random.randint(1, 2))
    cantidad         = random.randint(1, 5)
    total            = sum(p.precio * cantidad for p in prods_en_venta)

    venta = Venta.objects.create(cliente=cliente, tenant_id=TENANT, total=total)
    for producto in prods_en_venta:
        DetalleVenta.objects.create(
            venta=venta, producto=producto, cantidad=cantidad, precio=producto.precio,
        )
    ventas_creadas += 1

print(f'  {ventas_creadas} ventas OK')
print('\nDatos cargados correctamente.')
