from django.db import models


class Tenant(models.Model):
    """Empresa u organización que usa el sistema ERP."""
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    activo = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name        = 'Empresa'
        verbose_name_plural = 'Empresas'
        ordering            = ['nombre']

    def __str__(self):
        return self.nombre
