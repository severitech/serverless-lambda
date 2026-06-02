import boto3

logs  = boto3.client('logs', region_name='us-east-2')
grupo = '/aws/lambda/erp-serverless'

# Revisar los últimos 5 streams buscando errores
streams = logs.describe_log_streams(
    logGroupName=grupo, orderBy='LastEventTime', descending=True, limit=5
)['logStreams']

errores_encontrados = False
for stream in streams:
    eventos = logs.get_log_events(
        logGroupName=grupo,
        logStreamName=stream['logStreamName'],
        limit=100,
    )['events']
    for e in eventos:
        msg = e['message']
        if any(x in msg for x in ['ERROR', 'Error', 'Traceback', 'Exception', '500', 'raise']):
            print(msg, end='')
            errores_encontrados = True

if not errores_encontrados:
    print('Sin errores en logs recientes.')
    print('\nUltimas respuestas:')
    for e in logs.get_log_events(
        logGroupName=grupo,
        logStreamName=streams[0]['logStreamName'],
        limit=30,
    )['events']:
        print(e['message'], end='')
