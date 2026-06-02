"""
Carga datos de prueba en la Lambda desplegada.
Solo ejecutar UNA vez — los datos quedan en PostgreSQL/Neon de forma permanente.

    python sembrar_lambda.py
"""
import boto3
import json

REGION  = 'us-east-2'
FUNCION = 'erp-serverless'

lam = boto3.client('lambda', region_name=REGION)

print('Sembrando datos en Lambda...')
resp = lam.invoke(
    FunctionName=FUNCION,
    InvocationType='RequestResponse',
    Payload=json.dumps({'accion': 'sembrar'}),
)

resultado = json.loads(resp['Payload'].read())
print(resultado.get('body', resultado))
