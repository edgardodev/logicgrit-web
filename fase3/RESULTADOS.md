# Candidata para revisión · fase 3

La aprobación de diseño corresponde al commit 6e597f5 de feature/web-evolution. La candidata conserva la portada, el logotipo, los colores, la órbita sin botón de pausa y las siete simulaciones que arrancan al elegir el caso. La generación del prototipo anterior sigue produciendo los mismos documentos. No se hizo merge, publicación ni cambio de DNS, VPS, Render, Neon, Meta o repositorio del CRM.

## Funciones terminadas en la candidata

- Dos portadas y ocho fichas comerciales completas por idioma. Se separaron automatización empresarial y automatización con n8n. Se implementaron enlaces de idioma equivalentes, navegación entre servicios, formulario contextual, metadatos, canonical, hreflang, Open Graph, datos estructurados, sitemap y robots para el entorno correspondiente.
- Formulario bilingüe con todos los campos solicitados, consentimiento, procedencia y UTM de la página de envío, validación doble, controles de abuso, persistencia y comprobación del recibo. Los enlaces manuales de correo y WhatsApp se conservan.
- Contrato v1 con ejemplos, cola duradera, reintentos, recuperación por vencimiento, alerta por fallo, tres plantillas por idioma y dos flujos de n8n inactivos. La recepción de ensayo es local. Las pruebas simularon la suspensión de Render, la disponibilidad inmediata de ambos correos y la recuperación del CRM sin volver a encolarlos.
- Preparación de las etiquetas de verificación y eventos sin medición activa. Plan de integración futura con LogicGrit Lía sin bot adicional.
- Se conservan los documentos legales españoles y las rutas originales. Las cabeceras y hashes del nuevo artefacto se generan a partir del contenido real.

## Comprobaciones funcionales y de SEO

Pasaron las 17 pruebas automatizadas de lógica, almacenamiento, concurrencia, validación, controles, contratos y estructura del sitio. Se comprobó que las 20 rutas canónicas están en el sitemap, las 18 comerciales tienen títulos y descripciones distintos, los enlaces internos tienen destino, cada página tiene un H1 y los datos estructurados se pueden analizar y coinciden con su URL. Es una verificación local. Queda pendiente el rastreo externo cuando se apruebe la publicación.

En Chromium se probaron las portadas en 1440, 768 y 390 px en los dos idiomas, y las fichas en 320, 390, 768, 900, 1024 y 1440 px. Se recorrieron los siete casos, las dos situaciones por caso, los tres pasos, las preguntas frecuentes, el menú, el cambio de idioma, las consultas contextuales y la validación del formulario. Se comprobó una respuesta de servidor sin recibo y la preservación de los datos para reintentar. Se verificó la lectura básica sin JavaScript. Los enlaces externos se inspeccionaron sin iniciar mensajes. No se observaron solicitudes externas en los recorridos.

## Rendimiento medido

Medición en Chromium 156 contra la vista privada por HTTP local con gzip, sin emular conexión móvil lenta. Se midieron dos idiomas en tres tamaños, sin inyectar el analizador de accesibilidad en estas mediciones. Los datos de la tabla son medianas de seis observaciones por tipo de página. El peso corresponde a cuerpos HTTP comprimidos de la carga inicial, sin cabeceras.

| Medida | Portada | Ficha de n8n |
|---|---:|---:|
| Carga inicial | 54,9 kB | 23,7 kB |
| Solicitudes iniciales | 6 | 5 |
| Evento load | 372 ms | 115 ms |
| Último LCP observado | 1200 ms | 188 ms |
| Desplazamiento acumulado observado | 0 | 0 |

El mayor desplazamiento observado fue 0,008. Se corrigió un salto del menú móvil y se separaron los paquetes de portada y fichas. Las fichas no descargan el código de la órbita ni del laboratorio. Los logotipos de pantalla utilizan WebP y el código se sirve con nombres derivados de su contenido. El alojamiento de producción debe habilitar compresión y caché. Estos resultados no son métricas de usuarios reales. Medir LCP, INP y CLS en dispositivos físicos, redes móviles y mercados objetivo tras recibir permiso.

## Accesibilidad

Se ejecutó axe-core 4.14.1 sobre las 18 páginas comerciales en 390 y 1440 px con movimiento reducido. No se detectaron infracciones automáticas en las 36 vistas tras corregir los nombres accesibles del selector de idiomas. La herramienta marcó el contraste sobre fondos complejos para comprobación manual. Se revisaron capturas y muestras de la paleta. Texto secundario #b4cadf sobre #0c263e dio 9,14 a 1, el botón #03111f sobre #14d9ef dio 11,05 a 1 y el extremo azul #4398ff sobre #041a30 dio 6,00 a 1. Las muestras no cubren cada píxel de los degradados.

Se revisaron el teclado y Escape, indicadores de foco, etiquetas de campos, avisos en vivo y desactivación de animaciones con movimiento reducido. Las simulaciones conservan la exploración por pasos. No es una certificación WCAG. Firefox y WebKit no estaban instalados y la descarga recibió HTTP 403. Quedan pruebas en esos motores, en dispositivos físicos y con lectores de pantalla.

## Pendiente de aprobación y acceso

No se han importado ni ejecutado los flujos en n8n, enviado correos, instalado etiquetas ni probado una API del CRM. Para activar se necesitan la verificación Turnstile y credencial privada de storage, volumen persistente protegido, contrato definitivo de la API y sus permisos, buzón y destinatarios autorizados, pruebas en staging y validación legal. Las instrucciones se encuentran en OPERACION.md, SEGURIDAD.md e integracion/README.md. La revisión termina en fase 3.
