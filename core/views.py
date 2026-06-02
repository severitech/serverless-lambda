import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Cliente, Producto, Venta, DetalleVenta


def _cors(response):
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Headers'] = 'Content-Type, x-api-key'
    response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    return response


def _body(request):
    try:
        return json.loads(request.body or '{}')
    except Exception:
        return {}


# ── /api/clientes/ ─────────────────────────────────────────────────────────

@csrf_exempt
def clientes(request):
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}))

    tenant_id = request.GET.get('tenant_id', 1)

    # GET — listar, con búsqueda opcional por nombre
    if request.method == 'GET':
        nombre = request.GET.get('nombre', '').strip()
        qs = Cliente.objects.filter(tenant_id=tenant_id)
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)
        return _cors(JsonResponse(list(qs.values('id', 'nombre')), safe=False))

    # POST — crear
    if request.method == 'POST':
        data = _body(request)
        nombre = data.get('nombre', '').strip()
        if not nombre:
            return _cors(JsonResponse({'error': 'nombre requerido'}, status=400))
        c = Cliente.objects.create(nombre=nombre, tenant_id=tenant_id)
        return _cors(JsonResponse({'id': c.id, 'nombre': c.nombre}, status=201))

    return _cors(JsonResponse({'error': 'método no permitido'}, status=405))


@csrf_exempt
def cliente_detalle(request, pk):
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}))

    tenant_id = request.GET.get('tenant_id', 1)
    try:
        c = Cliente.objects.get(id=pk, tenant_id=tenant_id)
    except Cliente.DoesNotExist:
        return _cors(JsonResponse({'error': 'cliente no encontrado'}, status=404))

    # PUT — actualizar
    if request.method == 'PUT':
        data = _body(request)
        if 'nombre' in data:
            c.nombre = data['nombre'].strip()
            c.save()
        return _cors(JsonResponse({'id': c.id, 'nombre': c.nombre}))

    # DELETE — eliminar
    if request.method == 'DELETE':
        c.delete()
        return _cors(JsonResponse({'eliminado': pk}))

    return _cors(JsonResponse({'error': 'método no permitido'}, status=405))


# ── /api/productos/ ────────────────────────────────────────────────────────

@csrf_exempt
def productos(request):
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}))

    tenant_id = request.GET.get('tenant_id', 1)

    if request.method == 'GET':
        nombre = request.GET.get('nombre', '').strip()
        qs = Producto.objects.filter(tenant_id=tenant_id)
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)
        return _cors(JsonResponse(
            [{'id': p.id, 'nombre': p.nombre, 'stock_actual': p.stock_actual, 'precio': str(p.precio)}
             for p in qs],
            safe=False,
        ))

    if request.method == 'POST':
        data = _body(request)
        nombre = data.get('nombre', '').strip()
        if not nombre:
            return _cors(JsonResponse({'error': 'nombre requerido'}, status=400))
        p = Producto.objects.create(
            nombre=nombre,
            stock_actual=data.get('stock_actual', 0),
            precio=data.get('precio', 0),
            tenant_id=tenant_id,
        )
        return _cors(JsonResponse({'id': p.id, 'nombre': p.nombre}, status=201))

    return _cors(JsonResponse({'error': 'método no permitido'}, status=405))


@csrf_exempt
def producto_detalle(request, pk):
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}))

    tenant_id = request.GET.get('tenant_id', 1)
    try:
        p = Producto.objects.get(id=pk, tenant_id=tenant_id)
    except Producto.DoesNotExist:
        return _cors(JsonResponse({'error': 'producto no encontrado'}, status=404))

    if request.method == 'PUT':
        data = _body(request)
        if 'nombre' in data:
            p.nombre = data['nombre'].strip()
        if 'stock_actual' in data:
            p.stock_actual = int(data['stock_actual'])
        if 'precio' in data:
            p.precio = data['precio']
        p.save()
        return _cors(JsonResponse({'id': p.id, 'nombre': p.nombre, 'stock_actual': p.stock_actual, 'precio': str(p.precio)}))

    if request.method == 'DELETE':
        p.delete()
        return _cors(JsonResponse({'eliminado': pk}))

    return _cors(JsonResponse({'error': 'método no permitido'}, status=405))


# ── /api/ventas/ ───────────────────────────────────────────────────────────

@csrf_exempt
def ventas(request):
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}))

    tenant_id = request.GET.get('tenant_id', 1)

    if request.method == 'GET':
        qs = Venta.objects.filter(tenant_id=tenant_id).select_related('cliente').prefetch_related('detalles__producto')
        result = []
        for v in qs:
            detalles = [
                {'producto': d.producto.nombre, 'cantidad': d.cantidad, 'precio': str(d.precio)}
                for d in v.detalles.all()
            ]
            result.append({'id': v.id, 'cliente': v.cliente.nombre, 'total': str(v.total), 'fecha': str(v.fecha), 'detalles': detalles})
        return _cors(JsonResponse(result, safe=False))

    if request.method == 'POST':
        data = _body(request)
        try:
            cliente = Cliente.objects.get(id=data['cliente_id'], tenant_id=tenant_id)
            producto = Producto.objects.get(id=data['producto_id'], tenant_id=tenant_id)
        except (Cliente.DoesNotExist, Producto.DoesNotExist, KeyError) as e:
            return _cors(JsonResponse({'error': str(e)}, status=400))
        cantidad = int(data.get('cantidad', 1))
        precio = float(data.get('precio', producto.precio))
        total = cantidad * precio
        v = Venta.objects.create(cliente=cliente, tenant_id=tenant_id, total=total)
        DetalleVenta.objects.create(venta=v, producto=producto, cantidad=cantidad, precio=precio)
        return _cors(JsonResponse({'id': v.id, 'total': str(v.total)}, status=201))

    return _cors(JsonResponse({'error': 'método no permitido'}, status=405))


@csrf_exempt
def venta_detalle(request, pk):
    if request.method == 'OPTIONS':
        return _cors(JsonResponse({}))

    tenant_id = request.GET.get('tenant_id', 1)
    try:
        v = Venta.objects.get(id=pk, tenant_id=tenant_id)
    except Venta.DoesNotExist:
        return _cors(JsonResponse({'error': 'venta no encontrada'}, status=404))

    if request.method == 'DELETE':
        v.delete()
        return _cors(JsonResponse({'eliminado': pk}))

    return _cors(JsonResponse({'error': 'método no permitido'}, status=405))
