"""
Vistas de la app Productos.
El tenant se resuelve automáticamente — no es necesario pasar ?tenant_id en la URL.
GET  /api/productos/        → listar (acepta ?nombre= para buscar)
POST /api/productos/        → crear
PUT  /api/productos/<id>/   → editar
DEL  /api/productos/<id>/   → eliminar
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from compartido.http import respuesta_cors, leer_cuerpo, respuesta_opciones
from tenants.models import Tenant
from .models import Producto

TENANT_ID_DEFAULT = 1


def _obtener_tenant(request):
    tid = request.GET.get('tenant_id', TENANT_ID_DEFAULT)
    tenant, _ = Tenant.objects.get_or_create(id=tid, defaults={'nombre': f'Empresa {tid}'})
    return tenant


@csrf_exempt
def lista_productos(request):
    if request.method == 'OPTIONS':
        return respuesta_opciones()

    tenant = _obtener_tenant(request)

    if request.method == 'GET':
        nombre = request.GET.get('nombre', '').strip()
        qs = Producto.objects.filter(tenant=tenant)
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)
        datos = [
            {'id': p.id, 'nombre': p.nombre, 'stock_actual': p.stock_actual, 'precio': str(p.precio)}
            for p in qs
        ]
        return respuesta_cors(JsonResponse(datos, safe=False))

    if request.method == 'POST':
        datos  = leer_cuerpo(request)
        nombre = datos.get('nombre', '').strip()
        if not nombre:
            return respuesta_cors(JsonResponse({'error': 'El campo nombre es obligatorio'}, status=400))
        producto = Producto.objects.create(
            tenant=tenant, nombre=nombre,
            stock_actual=datos.get('stock_actual', 0),
            precio=datos.get('precio', 0),
        )
        return respuesta_cors(JsonResponse({'id': producto.id, 'nombre': producto.nombre}, status=201))

    return respuesta_cors(JsonResponse({'error': 'Metodo no permitido'}, status=405))


@csrf_exempt
def detalle_producto(request, pk):
    if request.method == 'OPTIONS':
        return respuesta_opciones()

    tenant = _obtener_tenant(request)

    try:
        producto = Producto.objects.get(id=pk, tenant=tenant)
    except Producto.DoesNotExist:
        return respuesta_cors(JsonResponse({'error': 'Producto no encontrado'}, status=404))

    if request.method == 'PUT':
        datos = leer_cuerpo(request)
        if 'nombre'       in datos: producto.nombre       = datos['nombre'].strip()
        if 'stock_actual' in datos: producto.stock_actual = int(datos['stock_actual'])
        if 'precio'       in datos: producto.precio       = datos['precio']
        producto.save()
        return respuesta_cors(JsonResponse({
            'id': producto.id, 'nombre': producto.nombre,
            'stock_actual': producto.stock_actual, 'precio': str(producto.precio),
        }))

    if request.method == 'DELETE':
        producto.delete()
        return respuesta_cors(JsonResponse({'eliminado': pk}))

    return respuesta_cors(JsonResponse({'error': 'Metodo no permitido'}, status=405))
