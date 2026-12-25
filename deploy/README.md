# Candidata de recepción aislada LogicGrit

Conservar BJC, Altiora, Render, Neon, Meta, DNS, Caddy y la instalación de n8n existente. Este cambio no despliega nada. Nunca compartir .env ni ejecutar down -v sobre un volumen de datos reales.

## Arquitectura

- Web estática (96 MiB), intake WSGI (128 MiB), storage WSGI (128 MiB). Límites de RAM agregados 352 MiB, CPU 0,85; no son reservas y deben verificarse en el host.
- Caddy conecta únicamente a web/intake en la red externa logicgrit_edge. Intake valida origen, tamaño, datos, límites e idempotencia y Turnstile (hostname y action). Guarda de forma atómica la solicitud y los trabajos en SQLite local. No conoce claves ni rutas de CRM/n8n.
- Storage comparte únicamente el volumen de cola con intake y conecta a logicgrit_automation, sin publicar puerto ni conectarse a edge. Solo admite POST /claim y /finish con credencial propia. n8n sondea un trabajo por minuto y canal. No hay webhook de entrada.
- n8n se conserva en /opt/logicgrit/automation, con su volumen, cifrado y editor en localhost vía túnel SSH. No levantar otra instancia. No publicar CRM ni su editor como parte de este Compose. El CRM actual no se modifica; queda pendiente verificar el acceso privado y migración por separado. Nunca usar credenciales Neon en web/intake.

## Prueba de recepción local, sin credenciales

Desde el checkout de la web:
```bash
docker compose -f deploy/compose.staging.yaml config --quiet
docker compose -f deploy/compose.staging.yaml up -d --build
```
Solo crea un contenedor de prueba, escucha en 127.0.0.1:18081, usa volumen distinto y admite únicamente datos ficticios. No conecta n8n, SMTP o CRM. Desde la terminal del VPS ejecutar:
```bash
python3 - <<'PY'
import json, urllib.request
lead=json.load(open('fase3/integracion/solicitud.json'))
origin='http://127.0.0.1:18081'
req=urllib.request.Request(origin+'/api/requests',json.dumps(dict(lead,website='',test=True)).encode(),
    {'Content-Type':'application/json','Idempotency-Key':lead['id'],'Origin':origin})
for _ in range(2):
    with urllib.request.urlopen(req,timeout=10) as r:
        print(r.status,r.read().decode())
PY
```
Dos HTTP 201 y el mismo ID. Reiniciar solo el proyecto de prueba y repetir para verificar persistencia. Detener: docker compose -f deploy/compose.staging.yaml down (conserva volumen de ensayo). No usar pruebas reales aquí.

## Preparación de producción (pendiente)

1. Verificar espacio, RAM, carga, redes y puerto de prueba libre. Comprobar versiones y seguridad del host. Hacer prueba de carga y restauración de copia cifrada de SQLite (API de backup, no copiar un archivo activo sin procedimiento). Definir retención; no borrar pendientes.
2. Crear widget Turnstile autorizado para el hostname web. Añadir LG_TURNSTILE_SITE_KEY (público) y LG_TURNSTILE_SECRET (solo backend) a deploy/.env sin compartir ni sobrescribir valores; LG_STORAGE_TOKEN independiente ya generado. El build con site key permite exclusivamente el origen oficial del widget en CSP. La prueba no requiere widget. La producción falla cerrada si faltan claves. Probar widget real, expiración, replay, hostname y action antes de abrir el formulario.
3. Verificar red edge y elegir IP libre fija para Caddy. Reflejarla en el Compose original de Caddy sin detener BJC. LG_TRUSTED_PROXY_IP debe ser esa IP. Si Cloudflare está delante, validar trusted_proxies y client_ip contra rangos oficiales, impedir bypass del origen y configurar protección perimetral de POST /api/requests. El fragmento Caddy de ejemplo presupone conexión directa; no usar remote_host como IP de visitante si hay proxy por delante. No confiar en cabeceras que el cliente puede falsificar. No exponer puertos 80/443 nuevos.
4. Configurar docker compose --env-file deploy/.env -f deploy/compose.yaml config --quiet. No ejecutar up hasta que se autorice la configuración de red y TLS. No iniciar CRM o n8n desde aquí. Validar rutas, headers, red privada, pruebas de abuso y confirmación sin n8n.
5. Preparar únicamente 02-crm y 03-notificaciones con prepare_workflows.py. No importar 01-recepcion ni activar el webhook previo. La URL de storage es http://lg-storage:8080 dentro de logicgrit_automation. Asignar Header Auth Authorization Bearer con LG_STORAGE_TOKEN en n8n, nunca en el navegador. Validar/importar los flujos inactivos con credenciales temporales de pruebas. Configurar SMTP y CRM solo tras verificar permisos y conectividad; no contactar clientes de prueba reales. Si CRM privado aún no existe, no activar 02. Los correos no dependen del CRM; entrega SMTP es al menos una vez, no exactamente una vez.
6. Caddy: añadir únicamente el bloque web tras revisión y backup, validar antes de reload y comprobar BJC/Altiora antes y después. Nada de rutas n8n/storage/CRM públicas. Cambiar DNS solo con autorización y tras prueba HTTPS. Si se mantiene Cloudflare Pages, se necesita igualmente el receptor bajo el mismo origen con un proxy controlado; no publicar la raíz del repo.
7. Monitorizar cola, RAM, disco, fallos, edad de trabajos, 429 y 503. Límites iniciales: 120 intentos globales/10 min, 20/IP/10 min, 5 nuevos/correo/h, 100 altas/día, 10 000 leads, 20 000 claves y 128 MiB de páginas SQLite. Ajustar después de medir carga. Un atacante distribuido puede agotar cuota; el perímetro sigue siendo necesario. El volumen compartido también es un límite de aislamiento de datos.

## Reversión

No ejecutar down -v. Volver a la configuración DNS/Caddy previa solo con autorización. Detener workers si envían mal, preservar cola y conciliar IDs con CRM. No borrar pendientes. Ver fase3/OPERACION.md. Las pruebas locales no equivalen a una auditoría del VPS o una integración real.
