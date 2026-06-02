from django.apps import AppConfig


class ClientesConfig(AppConfig):
    """Configuración de la app de gestión de clientes."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'clientes'
    verbose_name = 'Gestión de Clientes'
