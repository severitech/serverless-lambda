"""
Rutas de la app Ventas.
Incluidas en el URLconf principal bajo el prefijo /api/ventas/.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('',          views.lista_ventas,  name='ventas-lista'),    # GET listar | POST crear
    path('<int:pk>/', views.detalle_venta, name='ventas-detalle'),  # DELETE eliminar
]
