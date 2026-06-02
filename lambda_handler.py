"""
Punto de entrada para AWS Lambda.
Mangum traduce eventos de API Gateway → WSGI Django.
Las migraciones se ejecutan automáticamente en cada arranque en frío.
Acepta un evento especial {"accion": "sembrar"} para cargar datos de prueba.
"""
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'serverLess.settings')

import django
django.setup()

from django.core.management import call_command
from django.core.asgi import get_asgi_application
from mangum import Mangum

# Ejecutar migraciones al arrancar en frío
try:
    call_command('migrate', '--run-syncdb', verbosity=0)
except Exception:
    pass

_app = get_asgi_application()
_mangum = Mangum(_app, lifespan='off')


def handler(event, context):
    # Evento especial para sembrar datos de prueba desde scripts externos
    if event.get('accion') == 'sembrar':
        return _sembrar()
    return _mangum(event, context)


def _sembrar():
    """Carga datos de prueba usando el tenant por defecto (ID=1)."""
    import random
    from decimal import Decimal
    from tenants.models import Tenant
    from clientes.models import Cliente
    from productos.models import Producto
    from ventas.models import Venta, DetalleVenta

    tenant, _ = Tenant.objects.get_or_create(id=1, defaults={'nombre': 'Empresa Demo'})

    clientes_data = [
        'Ana Garcia', 'Carlos Lopez', 'Maria Fernandez', 'Juan Martinez', 'Laura Sanchez',
        'Pedro Rodriguez', 'Sofia Gonzalez', 'Diego Herrera', 'Valentina Torres', 'Andres Ramirez',
    ]
    productos_data = [
        ('Laptop HP 15',      12,  850.00),
        ('Mouse Inalambrico', 45,   25.50),
        ('Teclado Mecanico',  30,   75.00),
        ('Monitor 24',        18,  320.00),
        ('Auriculares BT',    25,   55.00),
        ('Disco SSD 1TB',     40,  110.00),
        ('Memoria RAM 16GB',  35,   65.00),
        ('Webcam HD',         20,   48.00),
        ('Hub USB-C',         50,   22.00),
        ('Impresora Laser',   10,  230.00),
    ]

    clientes = []
    for nombre in clientes_data:
        c, _ = Cliente.objects.get_or_create(tenant=tenant, nombre=nombre)
        clientes.append(c)

    productos = []
    for nombre, stock, precio in productos_data:
        p, _ = Producto.objects.get_or_create(
            tenant=tenant, nombre=nombre,
            defaults={'stock_actual': stock, 'precio': Decimal(str(precio))},
        )
        productos.append(p)

    for _ in range(10):
        cliente  = random.choice(clientes)
        prods    = random.sample(productos, k=random.randint(1, 2))
        cantidad = random.randint(1, 5)
        total    = sum(p.precio * cantidad for p in prods)
        venta = Venta.objects.create(tenant=tenant, cliente=cliente, total=total)
        for p in prods:
            DetalleVenta.objects.create(venta=venta, producto=p, cantidad=cantidad, precio=p.precio)

    return {
        'statusCode': 200,
        'body': f'Sembrado: {len(clientes)} clientes, {len(productos)} productos, 10 ventas.',
    }
