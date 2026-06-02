"""Actualiza las variables de entorno de Lambda sin redesplegar el ZIP."""
import boto3

REGION  = 'us-east-2'
FUNCION = 'erp-serverless'

lam  = boto3.client('lambda', region_name=REGION)
conf = lam.get_function_configuration(FunctionName=FUNCION)
vars_actuales = conf['Environment']['Variables']

# Abrir ALLOWED_HOSTS a todos los hosts de amazonaws.com
vars_actuales['ALLOWED_HOSTS'] = '*'

lam.update_function_configuration(
    FunctionName=FUNCION,
    Environment={'Variables': vars_actuales},
)
print('ALLOWED_HOSTS actualizado a *')
