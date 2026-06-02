"""
URLconf principal del proyecto ERP ServerLess.
Incluye las rutas de cada app bajo el prefijo /api/.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # ── API REST ────────────────────────────────────────────────────────────
    path('api/clientes/', include('clientes.urls')),   # GET, POST, PUT, DELETE clientes
    path('api/productos/', include('productos.urls')), # GET, POST, PUT, DELETE productos
    path('api/ventas/',    include('ventas.urls')),     # GET, POST, DELETE ventas
]
