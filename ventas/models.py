from django.db import models


class Venta(models.Model):
    """Cabecera de venta — pertenece a un cliente y a una empresa (tenant)."""
    tenant  = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, verbose_name='Empresa')
    cliente = models.ForeignKey('clientes.Cliente', on_delete=models.CASCADE, verbose_name='Cliente')
    total   = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Total')
    fecha   = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')

    class Meta:
        verbose_name        = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering            = ['-fecha']

    def __str__(self):
        return f'Venta #{self.id} — {self.cliente.nombre}'


class DetalleVenta(models.Model):
    """Línea de detalle — qué producto se vendió, en qué cantidad y a qué precio."""
    venta    = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles', verbose_name='Venta')
    producto = models.ForeignKey('productos.Producto', on_delete=models.CASCADE, verbose_name='Producto')
    cantidad = models.IntegerField(default=1, verbose_name='Cantidad')
    precio   = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Precio unitario')

    class Meta:
        verbose_name        = 'Detalle de venta'
        verbose_name_plural = 'Detalles de venta'
