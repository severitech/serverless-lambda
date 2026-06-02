from django.apps import AppConfig


class TenantsConfig(AppConfig):
    """Configuración de la app de empresas (tenants) del sistema ERP."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tenants'
    verbose_name = 'Empresas'
