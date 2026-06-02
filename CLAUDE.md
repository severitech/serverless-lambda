# CLAUDE.md — Backend ERP ServerLess

## Descripción

API REST Django 6.0.3 para gestión de clientes, productos y ventas.
Organizada en apps separadas por funcionalidad.
Corre localmente con SQLite y se despliega en AWS Lambda + RDS.

## Estructura del proyecto

```
ServerLess/
├── serverLess/          # Configuración global del proyecto Django
│   ├── settings.py      # Variables de entorno, BD, CORS, apps
│   ├── urls.py          # URLconf raíz — incluye las rutas de cada app
│   └── wsgi.py          # Punto de entrada WSGI
│
├── clientes/            # App: gestión de clientes
│   ├── models.py        # Modelo Cliente
│   ├── views.py         # Vistas: listar, crear, editar, eliminar
│   ├── urls.py          # Rutas /api/clientes/
│   └── migrations/
│
├── productos/           # App: gestión de productos e inventario
│   ├── models.py        # Modelo Producto
│   ├── views.py         # Vistas: listar, crear, editar, eliminar
│   ├── urls.py          # Rutas /api/productos/
│   └── migrations/
│
├── ventas/              # App: registro de ventas y sus detalles
│   ├── models.py        # Modelos Venta y DetalleVenta
│   ├── views.py         # Vistas: listar, crear, eliminar
│   ├── urls.py          # Rutas /api/ventas/
│   └── migrations/
│
├── compartido/          # Utilidades HTTP compartidas entre apps
│   └── http.py          # respuesta_cors(), leer_cuerpo(), respuesta_opciones()
│
├── scripts/             # Herramientas de desarrollo y administración
│   └── cargar_datos.py  # Semilla de datos de prueba
│
├── lambda_handler.py    # Punto de entrada AWS Lambda (Mangum)
├── zappa_settings.json  # Configuración de despliegue con Zappa
├── requirements.txt     # Dependencias del proyecto
├── .env                 # Variables locales (NO subir al repo)
└── .env.ejemplo         # Plantilla de variables de entorno
```

## Configuración local

```bash
# Copiar variables de entorno
cp .env.ejemplo .env

# Activar entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Aplicar migraciones
python manage.py migrate

# Cargar datos de prueba
python scripts/cargar_datos.py

# Iniciar servidor (accesible desde la app móvil en la red local)
python manage.py runserver 0.0.0.0:8000
```

## Rutas de la API

Todas las rutas aceptan `?tenant_id=N` como parámetro de query.

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET    | `/api/clientes/` | Listar — acepta `?nombre=` para buscar |
| POST   | `/api/clientes/` | Crear cliente |
| PUT    | `/api/clientes/<id>/` | Editar cliente |
| DELETE | `/api/clientes/<id>/` | Eliminar cliente |
| GET    | `/api/productos/` | Listar — acepta `?nombre=` para buscar |
| POST   | `/api/productos/` | Crear producto |
| PUT    | `/api/productos/<id>/` | Editar producto |
| DELETE | `/api/productos/<id>/` | Eliminar producto |
| GET    | `/api/ventas/` | Listar ventas con detalles |
| POST   | `/api/ventas/` | Crear venta |
| DELETE | `/api/ventas/<id>/` | Eliminar venta |

## Despliegue en AWS Lambda

```bash
# Prerequisitos: AWS CLI configurado, bucket S3 creado, RDS PostgreSQL creado
pip install zappa

# Primer despliegue
zappa deploy produccion

# Actualizar tras cambios
zappa update produccion

# Migrar BD en Lambda
zappa manage produccion migrate

# Ver logs
zappa tail produccion
```
