"""
Rutas de la app Clientes.
Incluidas en el URLconf principal bajo el prefijo /api/clientes/.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('',       views.lista_clientes,  name='clientes-lista'),    # GET listar | POST crear
    path('<int:pk>/', views.detalle_cliente, name='clientes-detalle'),  # PUT editar | DELETE eliminar
]
