"""
Utilidades HTTP compartidas entre todas las apps del proyecto.
Evita repetir el mismo código en cada vista.
"""
import json
from django.http import JsonResponse


def respuesta_cors(response):
    """Agrega cabeceras CORS a cualquier respuesta — permite peticiones desde la app móvil."""
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Headers'] = 'Content-Type, x-api-key'
    response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    return response


def leer_cuerpo(request):
    """Decodifica el cuerpo JSON de la petición. Devuelve dict vacío si falla."""
    try:
        return json.loads(request.body or '{}')
    except (json.JSONDecodeError, Exception):
        return {}


def respuesta_opciones():
    """Responde a peticiones preflight OPTIONS con cabeceras CORS."""
    return respuesta_cors(JsonResponse({}))
