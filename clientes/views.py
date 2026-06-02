"""
Vistas de la app Clientes.
El tenant se resuelve automáticamente — no es necesario pasar ?tenant_id en la URL.
GET  /api/clientes/        → listar (acepta ?nombre= para buscar)
POST /api/clientes/        → crear
PUT  /api/clientes/<id>/   → editar
DEL  /api/clientes/<id>/   → eliminar
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from compartido.http import respuesta_cors, leer_cuerpo, respuesta_opciones
from tenants.models import Tenant
from .models import Cliente

TENANT_ID_DEFAULT = 1


def _obtener_tenant(request):
    """Resuelve el tenant desde ?tenant_id= o usa el tenant por defecto (ID=1)."""
    tid = request.GET.get('tenant_id', TENANT_ID_DEFAULT)
    tenant, _ = Tenant.objects.get_or_create(id=tid, defaults={'nombre': f'Empresa {tid}'})
    return tenant


@csrf_exempt
def lista_clientes(request):
    if request.method == 'OPTIONS':
        return respuesta_opciones()

    tenant = _obtener_tenant(request)

    if request.method == 'GET':
        nombre = request.GET.get('nombre', '').strip()
        qs = Cliente.objects.filter(tenant=tenant)
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)
        return respuesta_cors(JsonResponse(list(qs.values('id', 'nombre')), safe=False))

    if request.method == 'POST':
        datos  = leer_cuerpo(request)
        nombre = datos.get('nombre', '').strip()
        if not nombre:
            return respuesta_cors(JsonResponse({'error': 'El campo nombre es obligatorio'}, status=400))
        cliente = Cliente.objects.create(tenant=tenant, nombre=nombre)
        return respuesta_cors(JsonResponse({'id': cliente.id, 'nombre': cliente.nombre}, status=201))

    return respuesta_cors(JsonResponse({'error': 'Metodo no permitido'}, status=405))


@csrf_exempt
def detalle_cliente(request, pk):
    if request.method == 'OPTIONS':
        return respuesta_opciones()

    tenant = _obtener_tenant(request)

    try:
        cliente = Cliente.objects.get(id=pk, tenant=tenant)
    except Cliente.DoesNotExist:
        return respuesta_cors(JsonResponse({'error': 'Cliente no encontrado'}, status=404))

    if request.method == 'PUT':
        datos = leer_cuerpo(request)
        if 'nombre' in datos:
            cliente.nombre = datos['nombre'].strip()
            cliente.save()
        return respuesta_cors(JsonResponse({'id': cliente.id, 'nombre': cliente.nombre}))

    if request.method == 'DELETE':
        cliente.delete()
        return respuesta_cors(JsonResponse({'eliminado': pk}))

    return respuesta_cors(JsonResponse({'error': 'Metodo no permitido'}, status=405))
