from django.db import models

class Cliente(models.Model):
    nombre = models.CharField(max_length=200)
    tenant_id = models.IntegerField(default=1)

class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    stock_actual = models.IntegerField(default=0)
    precio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tenant_id = models.IntegerField(default=1)

class Venta(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    fecha = models.DateTimeField(auto_now_add=True)
    tenant_id = models.IntegerField(default=1)

class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=1)
    precio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
