from django.db import models


class Cliente(models.Model):
    """Cliente del sistema ERP — pertenece a una empresa (tenant)."""
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, verbose_name='Empresa')
    nombre = models.CharField(max_length=200, verbose_name='Nombre')

    class Meta:
        verbose_name        = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering            = ['nombre']

    def __str__(self):
        return self.nombre
