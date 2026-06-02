from django.apps import AppConfig


class VentasConfig(AppConfig):
    """Configuración de la app de gestión de ventas y sus detalles."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ventas'
    verbose_name = 'Gestión de Ventas'
