from django.db import models


class Producto(models.Model):
    """Producto del catálogo — pertenece a una empresa (tenant)."""
    tenant       = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, verbose_name='Empresa')
    nombre       = models.CharField(max_length=200, verbose_name='Nombre')
    stock_actual = models.IntegerField(default=0, verbose_name='Stock disponible')
    precio       = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Precio unitario')

    class Meta:
        verbose_name        = 'Producto'
        verbose_name_plural = 'Productos'
        ordering            = ['nombre']

    def __str__(self):
        return self.nombre
