from django.apps import AppConfig


class ProductosConfig(AppConfig):
    """Configuración de la app de gestión de productos e inventario."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'productos'
    verbose_name = 'Gestión de Productos'
