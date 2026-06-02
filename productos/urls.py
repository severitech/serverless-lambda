"""
Rutas de la app Productos.
Incluidas en el URLconf principal bajo el prefijo /api/productos/.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('',          views.lista_productos,  name='productos-lista'),    # GET listar | POST crear
    path('<int:pk>/', views.detalle_producto, name='productos-detalle'),  # PUT editar | DELETE eliminar
]
