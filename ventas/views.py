"""
Vistas de la app Ventas.
El tenant se resuelve automáticamente — no es necesario pasar ?tenant_id en la URL.
GET  /api/ventas/        → listar con detalles
POST /api/ventas/        → crear
DEL  /api/ventas/<id>/   → eliminar
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from clientes.models import Cliente
from productos.models import Producto
from compartido.http import respuesta_cors, leer_cuerpo, respuesta_opciones
from tenants.models import Tenant
from .models import Venta, DetalleVenta

TENANT_ID_DEFAULT = 1


def _obtener_tenant(request):
    tid = request.GET.get('tenant_id', TENANT_ID_DEFAULT)
    tenant, _ = Tenant.objects.get_or_create(id=tid, defaults={'nombre': f'Empresa {tid}'})
    return tenant


@csrf_exempt
def lista_ventas(request):
    if request.method == 'OPTIONS':
        return respuesta_opciones()

    tenant = _obtener_tenant(request)

    if request.method == 'GET':
        qs = Venta.objects.filter(tenant=tenant).select_related('cliente').prefetch_related('detalles__producto')
        # Filtrar por nombre de cliente si se pasa ?cliente=
        nombre_cliente = request.GET.get('cliente', '').strip()
        if nombre_cliente:
            qs = qs.filter(cliente__nombre__icontains=nombre_cliente)
        resultado = [
            {
                'id':       v.id,
                'cliente':  v.cliente.nombre,
                'total':    str(v.total),
                'fecha':    str(v.fecha),
                'detalles': [
                    {'producto': d.producto.nombre, 'cantidad': d.cantidad, 'precio': str(d.precio)}
                    for d in v.detalles.all()
                ],
            }
            for v in qs
        ]
        return respuesta_cors(JsonResponse(resultado, safe=False))

    if request.method == 'POST':
        datos = leer_cuerpo(request)
        try:
            cliente  = Cliente.objects.get(id=datos['cliente_id'], tenant=tenant)
            producto = Producto.objects.get(id=datos['producto_id'], tenant=tenant)
        except (Cliente.DoesNotExist, Producto.DoesNotExist, KeyError) as e:
            return respuesta_cors(JsonResponse({'error': str(e)}, status=400))

        cantidad = int(datos.get('cantidad', 1))
        precio   = float(datos.get('precio', producto.precio))
        venta    = Venta.objects.create(tenant=tenant, cliente=cliente, total=cantidad * precio)
        DetalleVenta.objects.create(venta=venta, producto=producto, cantidad=cantidad, precio=precio)
        return respuesta_cors(JsonResponse({'id': venta.id, 'total': str(venta.total)}, status=201))

    return respuesta_cors(JsonResponse({'error': 'Metodo no permitido'}, status=405))


@csrf_exempt
def detalle_venta(request, pk):
    if request.method == 'OPTIONS':
        return respuesta_opciones()

    tenant = _obtener_tenant(request)

    try:
        venta = Venta.objects.get(id=pk, tenant=tenant)
    except Venta.DoesNotExist:
        return respuesta_cors(JsonResponse({'error': 'Venta no encontrada'}, status=404))

    if request.method == 'DELETE':
        venta.delete()
        return respuesta_cors(JsonResponse({'eliminado': pk}))

    return respuesta_cors(JsonResponse({'error': 'Metodo no permitido'}, status=405))
