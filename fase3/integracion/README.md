# Solicitudes comerciales · versión 1

La vista de revisión prueba el receptor con una base SQLite local y datos de ejemplo. No existe ninguna conexión de esta candidata con el CRM, Neon, Render, Meta, un SMTP o una instancia de n8n. El flujo productivo permanece inactivo y requiere aprobación. Los nombres de las rutas propias siguientes forman parte del código entregado. La ruta acordada aún requiere implementación y validación por el responsable del CRM.

## Recorrido

1. El navegador valida los campos y envía JSON por HTTPS al receptor del mismo origen. La pasarela valida otra vez, aplica límites y comprueba la clave. Ningún secreto llega al navegador.
2. La pasarela verifica Turnstile por servidor y guarda de forma atómica la solicitud, la clave y tres trabajos (crm, staff, customer). No conecta con n8n ni CRM; solo confirma después del commit local.
3. n8n consulta la cola desde su red privada mediante un flujo programado. Aunque n8n o el CRM estén suspendidos, el sitio sigue recibiendo mientras la pasarela y el volumen tengan disponibilidad y capacidad.
4. El trabajador de correo puede reservar el aviso interno y la confirmación al cliente desde que se confirma la transacción, aunque Render esté suspendido. Los mensajes confirman la recepción en la web. Un fallo permanente del CRM crea una única alerta administrativa por solicitud. Reanudar o completar la sincronización no vuelve a crear los correos. Esta garantía cubre la cola, no una entrega SMTP ambigua.

## Contrato del navegador

`POST /api/requests` con `Content-Type: application/json`, origen HTTPS exacto e `Idempotency-Key` igual al UUID v4 del cuerpo. El límite es 24 576 bytes. A [solicitud.json](solicitud.json) o [request.json](request.json) se añaden dos campos comunes del transporte web, `website` vacío como trampa y `test` booleano. Debe ser verdadero en la revisión y falso en el receptor real. En producción también se requiere turnstile_token válido de uso único (salvo reintento idéntico ya registrado). Los tres campos de transporte se eliminan antes del almacenamiento; no cambian el contrato del CRM. En revisión se admiten example.com, example.org, example.net y los sufijos .test e .invalid. No introduzcas información real.

| Campo | Regla |
|---|---|
| version, id | Entero 1 y UUID v4 canónico generado por el navegador |
| name, email, goal | Texto obligatorio con máximos de 100, 254 y 2000 caracteres. Correo de dominio con punto en formato ASCII. Se admiten saltos de línea en la descripción |
| company, country, timeline | Texto opcional hasta 120, 80 y 100 caracteres respectivamente |
| phone | Cadena opcional de hasta 30 caracteres con 7 a 15 dígitos, prefijo internacional y separadores habituales |
| interest | quote, project, demo o partner |
| service | advice, software, automation, n8n, ai, web, crm, support o agency |
| language | es o en, según el idioma de contacto solicitado |
| budget, currency | Ambos vacíos o importe decimal no negativo como cadena, hasta 12 enteros y dos decimales, y código de tres letras mayúsculas. Se valida el formato, sin conversión de divisas |
| consent | Booleano verdadero. El servidor conserva el instante de registro en UTC. La versión 1 corresponde al texto de consentimiento del formulario de esta candidata |
| source | Objeto con path y referrer. Solo se conserva la ruta de envío y el dominio de referencia externo, sin URL completa. Los campos utm_source, utm_medium, utm_campaign, utm_term y utm_content son opcionales de hasta 100 caracteres |

Se requieren todas las claves del ejemplo. Usa cadena vacía para los valores opcionales. Se rechazan los campos desconocidos. La atribución es de la página de envío, sin seguimiento entre sesiones o páginas. Si el visitante abandona una página con UTM, la campaña puede perderse. Se excluyen identificadores de clic y referencias con parámetros. La fuente declarada por el cliente es orientativa.

La respuesta válida es HTTP 201 con `{"stored":true,"test":true,"id":"05f5053b-8f20-416f-9b89-e54f30da949e"}` en pruebas y con `test:false` en operación autorizada. El identificador devuelto puede ser el de una solicitud idéntica anterior. No hay consulta pública por ID. Las respuestas 400/422 indican datos inválidos, 403 indica origen, verificación antibot o autenticación incorrectos, 409 indica clave reutilizada con contenido cambiado, 429 indica exceso de intentos y 503 indica recepción sin confirmar. Ante fallo de red o 503 reintentar el mismo cuerpo y clave. No reenviar un 409 sin conciliar primero.

### Prueba local reproducible

Con la vista local iniciada, ejecutar en otra terminal desde la raíz. Solo usa el receptor de pruebas.

```bash
python - <<'PY'
import json, urllib.request
lead=json.load(open('fase3/integracion/solicitud.json', encoding='utf-8'))
origin='http://127.0.0.1:3000'
req=urllib.request.Request(origin+'/api/requests', json.dumps(dict(lead,website='',test=True)).encode(),
    {'Content-Type':'application/json','Idempotency-Key':lead['id'],'Origin':origin})
for _ in range(2):
    with urllib.request.urlopen(req) as response:
        print(response.status, response.read().decode())
PY
```

Las dos respuestas deben referirse al mismo registro. En el entorno de revisión no se procesan los trabajos salientes. Las pruebas de la cola usan bases temporales y un reloj controlado.

## Flujos de n8n preparados para importar

Los dos JSON numerados se generan con `python -B fase3/integracion/workflows.py`. Se ha comprobado su estructura y el contrato local. La importación y la compatibilidad con la versión instalada de n8n se deben verificar en una instancia de pruebas del propietario. Dejar los flujos inactivos hasta autorizar cada conexión. No exportar credenciales.

- El flujo 01-recepcion queda retirado: no importar ni activar el webhook anterior. No existe ruta privada /store.
- **02-crm.json** reserva un trabajo por minuto mediante POST a `/claim` con `{"channel":"crm"}`. Si no hay trabajo termina. Con trabajo, envía el contrato existente por `POST /api/v1/integrations/prospects`. Configurar `LG_CRM_URL` como origen HTTPS del CRM sin ruta ni barra final. El nodo Entregar añade la ruta y usa la credencial HTTP Bearer Auth de n8n para generar `Authorization: Bearer <token>` entre servidores. El token no va en la URL ni en las variables públicas. Verificar en staging el contrato de la rama del CRM antes de activar.
- **03-notificaciones.json** reserva con `{"channel":"mail"}`. Seleccionar la credencial SMTP corporativa autorizada posteriormente en el nodo Entregar. La plantilla bilingüe de texto simple se genera en `mail.py` con el idioma elegido. Las tres clases son staff, customer y admin. Solo n8n ejecutaría la entrega.
- Todos los nodos Reservar, Resolver y Reintentar necesitan otra credencial Header Auth con Authorization y Bearer seguido de STORAGE_TOKEN. Las aplicaciones WSGI públicas y privadas comparten un volumen local, pero sus interfaces se sirven en redes distintas. La dirección privada http://lg-storage:8080 solo se configura en n8n y no se publica. Los nodos HTTP no deben seguir redirecciones.
- Variables n8n no secretas de proyecto para las expresiones `$vars`: LG_STORAGE_ORIGIN sin barra final, LG_CRM_URL, LG_MAIL_FROM, LG_MAIL_SALES y LG_MAIL_ADMIN. Si la edición instalada no admite variables de proyecto, sustituir las referencias por parámetros privados de configuración antes de probar. No permitir acceso general al entorno del host desde expresiones.

## Contrato requerido al CRM

El responsable de edgardodev/crmlogicgrit adaptará la API a este contrato. El nodo enviaría el ejemplo normalizado con `received_at` adicional en segundos Unix UTC y la cabecera Idempotency-Key. El CRM debe imponer unicidad sobre el ID externo, resolver reintentos de forma atómica y devolver el mismo ID después del commit en PostgreSQL. Respuesta propuesta HTTP 200 o 201 con `{"id":"05f5053b-8f20-416f-9b89-e54f30da949e","stored":true}`. Una respuesta 202 sin constancia de escritura requiere un mecanismo de conciliación acordado antes de activar. No se asume una tabla, una ruta ni una autenticación del CRM existente.

## Entrega, errores y recuperación

- Una clave se vincula al contenido comercial normalizado. Un reintento con la misma clave devuelve la referencia anterior. Una clave nueva con datos idénticos durante 15 minutos también se vincula al registro anterior. Se excluyen de la huella el ID y la atribución. Se conserva la primera fuente.
- Cada reserva devuelve `available`, `id`, `kind` y un token efímero `lease`, además del mensaje o cuerpo. POST a `/finish` requiere ese token y `result` con done, retry o failed. Una reserva dura 180 segundos. Se rechaza un token vencido. Ante caída del trabajador se puede reservar otra vez. Cinco intentos como máximo, separados por al menos 1, 5, 30 y 120 minutos. El sondeo puede añadir latencia. El tiempo de espera de la llamada al CRM es de 65 segundos.
- Reintentar fallos de red, 408, 425, 429, 5xx y resultados ambiguos. Otros 4xx del CRM llevan a revisión. Comprobar la autorización, el contrato y la escritura anterior antes de repetir. La entrega de correo es al menos una vez. Un fallo después de aceptar SMTP y antes de cerrar el trabajo puede duplicar un correo. Monitorizar también trabajos de correo fallidos por una vía independiente.
- Para operar, consultar solo recuentos con `SELECT kind,status,count(*) FROM jobs GROUP BY kind,status`. Investigar por referencia sin copiar cuerpos al registro de errores. Antes de reencolar un fallo, confirmar si el CRM lo guardó, corregir la causa y documentar la decisión. Mantener el mismo ID de origen. No borrar pendientes ni recrear solicitudes manualmente.
- El rendimiento base es un trabajo por minuto y canal, con una sola reserva activa por canal. El receptor permite 120 intentos globales por 10 minutos, 100 registros nuevos diarios (ventana móvil), hasta 10 000 solicitudes y 20 000 claves; hay además un máximo de 128 MiB para las páginas de SQLite. Al alcanzar capacidad no se confirma un alta nueva; monitorizar y definir retención autorizada. No purgar pendientes. Medir la antigüedad de la cola en staging y ajustar frecuencia o concurrencia antes de campañas. El volumen SQLite se reserva a una sola instalación local persistente con copias cifradas. No alojarlo en almacenamiento efímero o de red. No es un CRM ni implica acceso a Neon.
