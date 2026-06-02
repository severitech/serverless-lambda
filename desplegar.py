"""
Despliegue a AWS Lambda + API Gateway usando boto3 directamente.
Sin Zappa — funciona en Windows sin problemas de paths.

Ejecutar:
    python desplegar.py
"""
import boto3
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
import zipfile

# ── Configuración ────────────────────────────────────────────────────────────
REGION        = 'us-east-2'
FUNCION       = 'erp-serverless'
S3_BUCKET     = 'erp-serverless-despliegue'
RUNTIME       = 'python3.11'
ROL_NOMBRE    = f'{FUNCION}-role'
S3_KEY        = f'despliegues/{FUNCION}.zip'

CARPETAS_PROYECTO = ['tenants', 'clientes', 'productos', 'ventas', 'serverLess', 'compartido']
ARCHIVOS_RAIZ     = ['lambda_handler.py', 'manage.py']


# ── Paso 1: Crear ZIP de despliegue ──────────────────────────────────────────

def crear_zip():
    """Instala dependencias y empaqueta todo en un ZIP listo para Lambda."""
    pkg = 'pkg_lambda'
    if os.path.exists(pkg):
        shutil.rmtree(pkg)

    print('  Instalando dependencias puras (multiplataforma)...')
    subprocess.run([
        sys.executable, '-m', 'pip', 'install',
        '-r', 'requirements.txt', '-t', pkg, '--quiet', '--upgrade',
        '--exclude', 'psycopg2-binary',  # excluir — se instala la versión Linux aparte
    ], check=False)
    subprocess.run([
        sys.executable, '-m', 'pip', 'install',
        '-r', 'requirements.txt', '-t', pkg, '--quiet', '--upgrade',
    ], check=False)

    # Sobreescribir psycopg2 con la versión compilada para Linux/Lambda
    print('  Instalando psycopg2 para Linux (manylinux)...')
    subprocess.run([
        sys.executable, '-m', 'pip', 'install',
        'psycopg2-binary',
        '-t', pkg,
        '--platform', 'manylinux2014_x86_64',
        '--only-binary=:all:',
        '--python-version', '3.11',
        '--upgrade', '--quiet',
    ], check=True)

    zip_path = 'despliegue.zip'
    print('  Creando ZIP...')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # Dependencias
        for root, dirs, files in os.walk(pkg):
            dirs[:] = [d for d in dirs if not d.endswith(('.dist-info', '__pycache__'))]
            for f in files:
                if f.endswith('.pyc'):
                    continue
                fp = os.path.join(root, f)
                zf.write(fp, os.path.relpath(fp, pkg))

        # Código del proyecto
        for carpeta in CARPETAS_PROYECTO:
            for root, dirs, files in os.walk(carpeta):
                dirs[:] = [d for d in dirs if d != '__pycache__']
                for f in files:
                    if not f.endswith('.pyc'):
                        fp = os.path.join(root, f)
                        zf.write(fp)

        for archivo in ARCHIVOS_RAIZ:
            if os.path.exists(archivo):
                zf.write(archivo)

    shutil.rmtree(pkg)
    print(f'  ZIP creado: {os.path.getsize(zip_path) / 1024 / 1024:.1f} MB')
    return zip_path


# ── Paso 2: Subir a S3 ───────────────────────────────────────────────────────

def subir_s3(zip_path, s3):
    print(f'  Subiendo a s3://{S3_BUCKET}/{S3_KEY}...')
    s3.upload_file(zip_path, S3_BUCKET, S3_KEY)
    os.remove(zip_path)


# ── Paso 3: Rol IAM ──────────────────────────────────────────────────────────

def obtener_o_crear_rol(iam):
    try:
        return iam.get_role(RoleName=ROL_NOMBRE)['Role']['Arn']
    except iam.exceptions.NoSuchEntityException:
        pass

    print(f'  Creando rol IAM {ROL_NOMBRE}...')
    confianza = json.dumps({
        'Version': '2012-10-17',
        'Statement': [{'Effect': 'Allow', 'Principal': {'Service': 'lambda.amazonaws.com'}, 'Action': 'sts:AssumeRole'}]
    })
    resp = iam.create_role(RoleName=ROL_NOMBRE, AssumeRolePolicyDocument=confianza)
    iam.attach_role_policy(
        RoleName=ROL_NOMBRE,
        PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole',
    )
    print('  Esperando propagación del rol (15s)...')
    time.sleep(15)
    return resp['Role']['Arn']


# ── Paso 4: Lambda ───────────────────────────────────────────────────────────

def crear_o_actualizar_lambda(lam, rol_arn, secret_key, db_url):
    variables = {
        'DJANGO_SETTINGS_MODULE': 'serverLess.settings',
        'SECRET_KEY'            : secret_key,
        'DEBUG'                 : 'False',
        'ALLOWED_HOSTS'         : '.amazonaws.com',
        'DATABASE_URL'          : db_url,
    }
    config = dict(Timeout=30, MemorySize=512, Environment={'Variables': variables})

    try:
        lam.get_function(FunctionName=FUNCION)
        print('  Actualizando Lambda...')
        lam.update_function_code(FunctionName=FUNCION, S3Bucket=S3_BUCKET, S3Key=S3_KEY)
        time.sleep(8)
        lam.update_function_configuration(FunctionName=FUNCION, **config)
    except lam.exceptions.ResourceNotFoundException:
        print('  Creando función Lambda...')
        lam.create_function(
            FunctionName=FUNCION, Runtime=RUNTIME, Role=rol_arn,
            Handler='lambda_handler.handler',
            Code={'S3Bucket': S3_BUCKET, 'S3Key': S3_KEY},
            **config,
        )

    time.sleep(5)
    return lam.get_function(FunctionName=FUNCION)['Configuration']['FunctionArn']


# ── Paso 5: API Gateway HTTP ─────────────────────────────────────────────────

def crear_o_obtener_api(apigw, lam, lambda_arn, account_id):
    for api in apigw.get_apis().get('Items', []):
        if api['Name'] == FUNCION:
            return api['ApiEndpoint']

    print('  Creando API Gateway HTTP...')
    api = apigw.create_api(
        Name=FUNCION, ProtocolType='HTTP',
        CorsConfiguration={
            'AllowOrigins': ['*'],
            'AllowMethods': ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
            'AllowHeaders': ['content-type', 'x-api-key'],
        },
    )
    api_id = api['ApiId']

    integ = apigw.create_integration(
        ApiId=api_id, IntegrationType='AWS_PROXY',
        IntegrationUri=lambda_arn, PayloadFormatVersion='2.0',
    )
    apigw.create_route(ApiId=api_id, RouteKey='$default', Target=f'integrations/{integ["IntegrationId"]}')
    apigw.create_stage(ApiId=api_id, StageName='$default', AutoDeploy=True)

    try:
        lam.add_permission(
            FunctionName=FUNCION, StatementId='apigw-invoke',
            Action='lambda:InvokeFunction', Principal='apigateway.amazonaws.com',
            SourceArn=f'arn:aws:execute-api:{REGION}:{account_id}:{api_id}/*',
        )
    except lam.exceptions.ResourceConflictException:
        pass

    return api['ApiEndpoint']


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print('=' * 55)
    print('  Despliegue ERP -> AWS Lambda + API Gateway')
    print('=' * 55)

    # Pedir DATABASE_URL si no está en variable de entorno
    db_url = os.environ.get('DATABASE_URL', '').strip()
    if not db_url:
        print('\nPega tu DATABASE_URL de Neon/PostgreSQL:')
        print('(formato: postgres://user:pass@host/db?sslmode=require)')
        db_url = input('DATABASE_URL: ').strip()
    if not db_url:
        print('ERROR: DATABASE_URL es obligatorio para datos persistentes.')
        sys.exit(1)

    secret_key = secrets.token_urlsafe(50)
    s3    = boto3.client('s3',           region_name=REGION)
    iam   = boto3.client('iam',          region_name=REGION)
    lam   = boto3.client('lambda',       region_name=REGION)
    apigw = boto3.client('apigatewayv2', region_name=REGION)
    account_id = boto3.client('sts').get_caller_identity()['Account']

    print('\n[1/5] Empaquetando proyecto...')
    zip_path = crear_zip()

    print('\n[2/5] Subiendo a S3...')
    subir_s3(zip_path, s3)

    print('\n[3/5] Configurando rol IAM...')
    rol_arn = obtener_o_crear_rol(iam)

    print('\n[4/5] Desplegando Lambda...')
    lambda_arn = crear_o_actualizar_lambda(lam, rol_arn, secret_key, db_url)

    print('\n[5/5] Configurando API Gateway...')
    url = crear_o_obtener_api(apigw, lam, lambda_arn, account_id)

    print('\n' + '=' * 55)
    print('  Despliegue completado.')
    print(f'\n  URL de tu API:')
    print(f'  {url}')
    print(f'\n  Prueba:')
    print(f'  {url}/api/clientes/?tenant_id=2')
    print('\n  Copia la URL en rutas.dart -> _baseAws')
    print('=' * 55)


if __name__ == '__main__':
    main()
