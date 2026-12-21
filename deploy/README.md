# LogicGrit — candidata Docker Compose
No es una autorización de despliegue. Mantener BJC, Altiora, Render, Neon y Meta intactos hasta aprobar pruebas y plan de reversión. Nunca copiar el .env real a Git ni pegarlo en un chat.

## Arquitectura
Cinco contenedores, porque separamos físicamente la API pública de la API privada de almacenamiento. Web estática (solo dist/release), CRM Node (repositorio hermano), intake WSGI, storage WSGI y n8n con SQLite propio. Intake y storage comparten un volumen SQLite persistente, fuera de la raíz web. Storage no está en edge ni publica puertos. n8n sólo expone 127.0.0.1:15678; accede por SSH port forwarding, no por internet. El CRM usa Neon externo; NO usar el Compose anterior del CRM ni ejecutar schema.sql sobre Neon. Límite agregado propuesto: 1632 MiB y 2,10 CPU equivalentes; son techos individuales, no reservas, ajustarlos tras medir la carga. Verificar margen de RAM y CPU para BJC/Altiora. Sin modelos de IA locales.

## 1. Pruebas iniciales en el laboratorio
Organizar dos clones hermanos: logicgrit/web y logicgrit/crm. Usar las ramas feature/web-evolution y feature/crm-security-organization comprobando los SHA publicados. Desde web:
```bash
docker build -f deploy/Dockerfile.web -t logicgrit-web:lab .
docker build -f deploy/Dockerfile.receiver -t logicgrit-receiver:lab .
docker build -t logicgrit-crm:lab ../crm
docker run --rm -p 127.0.0.1:18080:80 logicgrit-web:lab
```
Abrir http://localhost:18080/es/ y /en/ en el equipo laboratorio. Esta vista estática release no sirve para enviar solicitudes (API deliberadamente ausente); no exponer al público. Probar rutas legales/SEO, navegación y headers. Para probar formulario aislado con correos ficticios, usar fase3/preview.py según OPERACION.md. La integración completa debe probarse por separado con un HTTPS de staging, una base de datos de prueba y n8n/SMTP de ensayo; la configuración de staging no debe contener secretos de producción.

## 2. Preparar red y entorno (solo cuando se autorice VPS)
Verificar primero subredes existentes, uso RAM, carga, disco y puertos. Crear una red edge dedicada que no se solape. Elegir una IP libre fija en esa red para Caddy; documentarla en LG_TRUSTED_PROXY_IP. La conexión manual de Caddy a edge debe reflejarse posteriormente en su Compose original como red externa con ipv4_address, preservando su red actual. No recrear ni detener Caddy durante las primeras pruebas. No conectar n8n/storage a edge. No reservar puertos 80/443 para LogicGrit. Si 15678 ya está ocupado cambiarlo coordinadamente (puerto Compose y N8N_EDITOR_BASE_URL).
Copiar deploy/.env.example a deploy/.env y chmod 600. Elegir imagen oficial n8n con versión o digest fijo y validarla en laboratorio. Mantener las claves de cifrado de CRM existentes de forma segura, porque cambiar la llave maestra invalida secretos TOTP actuales; no copiar claves de producción al laboratorio. Generar tres secretos independientes para intake, storage y n8n, además del Bearer CRM de 32 bytes, cuyo SHA256 va en LG_CRM_TOKEN_HASH. No activar integración hasta definir credenciales. La DB de prueba debe inicializarse con schema.sql y migraciones 001/002; para Neon existente verificar respaldo y aplicar sólo migraciones necesarias a copia aislada primero. Validar TLS y permisos con la configuración del CRM en sus docs.

```bash
docker compose --env-file deploy/.env -f deploy/compose.yaml config --quiet
docker compose --env-file deploy/.env -f deploy/compose.yaml build --pull
```
Estos comandos son referencia para laboratorio; todavía NO ejecutar up en VPS de producción.

## 3. n8n
Acceso por túnel SSH local a 127.0.0.1:15678 del servidor (no exponer al público). Abrir http://localhost:15678 desde el PC. Configurar administrador y 2FA si la versión lo permite. Mantener cookie segura; validar acceso vía localhost en el navegador elegido. Usar n8n con volumen propio y credenciales de mínimo privilegio. El webhook privado usa la URL exacta http://n8n:5678/webhook/logicgrit-intake-v1, activada exclusivamente por la configuración explícita del receptor; ninguna URL HTTP externa está permitida. No publicar ningún webhook ni rutas de storage directamente.
Para evitar depender de variables de proyecto de una edición comercial, preparar importaciones locales inactivas con deploy/prepare_workflows.py y parámetros no secretos (origen CRM HTTPS y correos autorizados). Importar tres JSON, asignar credenciales Header Auth separadas para recepción y storage (Bearer respectivos), Bearer Auth del CRM y SMTP. No activar hasta probar el circuito con datos ficticios. No usar correos existentes de clientes. Los workers siguen intervalo de un minuto, con reintentos y datos de ejecución limitados.

## 4. Caddy y migración
El fragmento Caddyfile.logicgrit.example es una propuesta para añadir, no sustituir el archivo existente. El gateway confía únicamente en la IP exacta de Caddy en edge y en el header X-LG-Client-IP que Caddy sobrescribe. Si el dominio usa Cloudflare proxy u otro proxy por delante, remote_host será el proxy, no el visitante: configurar y validar trusted_proxies/client_ip con rangos reales antes de habilitar captación. No confiar en headers del navegador. Validar Caddy con la configuración candidata antes de hacer reload, conservar copia del archivo y comprobar BJC/Altiora antes y después. No cambiar DNS hasta que TLS, rutas y pruebas estén autorizados. La web se publica por el mismo origen que /api/requests. No publicar /store, /claim, /finish ni editor n8n. El CRM conserva la base Neon y el Render anterior como reversión hasta verificar migración. Revisar política de privacidad, retención, backups externos y restauración de SQLite con una copia consistente, no copiar el archivo activo sin procedimiento.

## 5. Estado
Candidata de despliegue, no probada con Docker/Neon/n8n reales aún. Pruebas estáticas y unitarias no equivalen a aprobación de producción. No ejecutar docker compose down -v (borraría datos). Para reversión, conservar volúmenes, volver al Caddy/DNS previo y detener solo el proyecto LogicGrit después de conciliar la cola.
