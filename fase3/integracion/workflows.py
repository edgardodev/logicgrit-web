"""Generate inactive, credential-free n8n import files. No network calls."""
import json
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent
STORAGE = '={{ $vars.LG_STORAGE_ORIGIN }}'
VERSIONS = {'webhook':2, 'httpRequest':4.2, 'if':2.2, 'scheduleTrigger':1.2, 'emailSend':2.1}


def node(name, kind, x, params, y=0, **extra):
    return dict(id=str(uuid.uuid5(uuid.NAMESPACE_URL, 'logicgrit/v1/'+name)), name=name,
                type='n8n-nodes-base.'+kind, typeVersion=VERSIONS[kind], position=[x,y],
                parameters=params, **extra)


def post(name, x, path, body, y=0):
    return node(name, 'httpRequest', x, {
        'method':'POST', 'url':STORAGE+path, 'authentication':'genericCredentialType',
        'genericAuthType':'httpHeaderAuth','sendBody':True, 'specifyBody':'json', 'jsonBody':body,
        'options':{'timeout':8000,'redirect':{'redirect':{'followRedirects':False}}}}, y)


def workflow(filename, nodes, edges):
    connections = {}
    for source, *targets in edges:
        connections[source] = {'main':[[{'node':target,'type':'main','index':0}] for target in targets]}
    content = {'name':'LogicGrit · '+filename, 'active':False, 'nodes':nodes,
               'connections':connections, 'settings':{'executionOrder':'v1','saveDataSuccessExecution':'none',
                'saveDataErrorExecution':'none','saveManualExecutions':False,'saveExecutionProgress':False}}
    (OUT/(filename+'.json')).write_text(json.dumps(content,ensure_ascii=False,indent=2)+'\n')


def finish(result):
    return "={{ {lease: $('Reservar').first().json.lease, result: " + result + "} }}"


def generate():
    workflow('01-recepcion', [
        node('Solicitud','webhook',0,{'httpMethod':'POST','path':'logicgrit-intake-v1',
             'authentication':'headerAuth','responseMode':'lastNode','options':{}}),
        post('Registrar',260,'/store','={{ $json.body }}')
    ], [('Solicitud','Registrar')])
    for channel in ['crm','mail']:
        nodes = [
            node('Reloj','scheduleTrigger',0,{'rule':{'interval':[{'field':'minutes','minutesInterval':1}]}}),
            post('Reservar',220,'/claim',json.dumps({'channel':channel})),
            node('Pendiente','if',450,{'conditions':{'options':{'version':2,'typeValidation':'strict'},
                'conditions':[{'leftValue':'={{ $json.available }}','rightValue':True,
                'operator':{'type':'boolean','operation':'true','singleValue':True}}],'combinator':'and'}})
        ]
        if channel == 'crm':
            send = node('Entregar','httpRequest',690,{
                'method':'POST','url':'={{ $vars.LG_CRM_URL }}/api/v1/integrations/prospects','authentication':'genericCredentialType',
                'genericAuthType':'httpBearerAuth','sendBody':True,'specifyBody':'json','jsonBody':'={{ $json.payload }}',
                'sendHeaders':True,'headerParameters':{'parameters':[{'name':'Idempotency-Key','value':'={{ $json.id }}'}]},
                'options':{'timeout':65000,'redirect':{'redirect':{'followRedirects':False}},
                'response':{'response':{'fullResponse':True,'neverError':True,'responseFormat':'json'}}}
            }, onError='continueErrorOutput')
            result = ("[200,201].includes($json.statusCode) && $json.body?.stored === true && "
                      "$json.body?.id === $('Reservar').first().json.id ? 'done' : "
                      "($json.statusCode >= 400 && $json.statusCode < 500 && ![408,425,429].includes($json.statusCode)"
                      " ? 'failed' : 'retry')")
        else:
            send = node('Entregar','emailSend',690,{
                'fromEmail':'={{ $vars.LG_MAIL_FROM }}',
                'toEmail':"={{ $json.kind === 'customer' ? $json.recipient : ($json.kind === 'staff' ? $vars.LG_MAIL_SALES : $vars.LG_MAIL_ADMIN) }}",
                'subject':'={{ $json.subject }}', 'emailFormat':'text', 'text':'={{ $json.text }}',
                'options':{'appendAttribution':False}
            }, onError='continueErrorOutput')
            result = "'done'"
        nodes += [send,post('Resolver',960,'/finish',finish(result),-80),
                  post('Reintentar',960,'/finish',finish("'retry'"),120)]
        workflow('02-crm' if channel=='crm' else '03-notificaciones', nodes,
                 [('Reloj','Reservar'),('Reservar','Pendiente'),('Pendiente','Entregar'),
                  ('Entregar','Resolver','Reintentar')])


if __name__ == '__main__':
    generate()
