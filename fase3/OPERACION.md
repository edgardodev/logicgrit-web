# Revisión, publicación futura y reversión

## Ejecutar la candidata en un PC

Extrae el paquete y entra en la carpeta `codigo`. En el repositorio, comienza desde la raíz. Requisitos de ejecución local probados con Python 3.12 y SQLite 3.53. Se requiere SQLite 3.35 o posterior. Con Windows se puede usar `py -3.12` en lugar de `python`.

```bash
python -B fase3/build_site.py
python -B -m unittest discover -s fase3/tests -v
python -B fase3/preview.py
```

Abre http://localhost:3000/es/ o http://localhost:3000/en/. El servidor solo escucha en el equipo local por defecto. Cierra con Ctrl+C. La compilación no descarga paquetes, usa los WebP aprobados y genera dos árboles independientes. El servidor local solo entrega la versión de prueba. No abras los documentos directamente con file, ya que las rutas absolutas y el formulario requieren HTTP.

- `dist/preview` contiene la versión de prueba, con aviso en el formulario, noindex, bloqueo en robots y restricción de correos.
- `dist/release` contiene los archivos estáticos destinados a una posible publicación. Su formulario solo reconoce una confirmación real del receptor de su mismo origen. No funciona como servidor autónomo.
- `var/trial-3000.sqlite` conserva las pruebas entre reinicios y queda fuera de Git, del paquete y del árbol público. No se debe migrar esta base a operación real. El usuario que inicia la prueba debe eliminar los datos de ensayo al cerrar la revisión, aplicando su política de conservación.
- Los parámetros de ejecución se documentan en [.env.example](.env.example). La aplicación lee el entorno del proceso. No carga archivos de secretos automáticamente. PREVIEW_ORIGIN autoriza un origen adicional exacto solo para revisión y BIND permite elegir la interfaz. No distribuir archivos de entorno reales.
- Para modificar textos de servicio, rutas o relaciones, revisar `pages.py`, `build_site.py` y `contract.py`. El generador usa la portada y los componentes gráficos de `prototipo/`. La compilación antigua con Pillow solo es necesaria para regenerar los WebP originales al cambiar de imagen.
- Para repetir la revisión de navegador, tener Playwright y Chromium instalados en un entorno de desarrollo separado y ejecutar `python -B fase3/tests/browser.py` mientras la vista local está activa. CHROMIUM permite indicar la ruta del ejecutable. TEST_ORIGIN permite otro puerto local. Cada recorrido crea seis solicitudes ficticias. Los límites son reales. Usar un puerto de prueba independiente para otra tanda o esperar el fin de la ventana.
- Si se utiliza el directorio de entrega opcional REVIEW_FILES en el servidor de desarrollo, reservarlo a los documentos de revisión. Mantenerlo separado del código y de la base.

## SEO y atribución

La raíz sirve la portada española con canonical en /es/. No se fuerza una ubicación geográfica, país ni idioma. El selector conserva las páginas equivalentes. Las rutas /es/ y /en/ y los ocho pares de servicios tienen hreflang recíproco es, en y x-default hacia la alternativa inglesa. Las páginas legales continúan en español y no se anuncian traducciones inexistentes. El sitemap de release incluye las 18 páginas comerciales y las dos legales. El origen absoluto procede del dominio canónico del repositorio. Las fichas tienen enlaces al servicio relacionado, al formulario y, cuando corresponde, a un ejemplo del laboratorio.

La propuesta internacional usa inglés común para Estados Unidos, Canadá, Reino Unido y mercados europeos, y español para España y América Latina. No se crean páginas regionales duplicadas ni direcciones de oficinas, promesas o reseñas locales sin evidencia. Revisar las consultas por mercado tras la autorización de Search Console y Bing.

Para verificación de propiedad, GOOGLE_SITE_VERIFICATION y BING_SITE_VERIFICATION son valores públicos opcionales de compilación. Solo se incluyen en release y no activan seguimiento. Mantenerlos vacíos hasta recibir los valores correctos. No se ha dado de alta ningún sitio ni subido sitemap alguno.

El navegador tiene preparado el evento de primera parte `logicgrit:conversion`. Solo se emite si el modo no es de prueba y un gestor autorizado establece `window.logicGritConsent.measurement === true`. Los datos permitidos son el canal y el idioma. Los eventos son inquiry_stored tras confirmación persistente, whatsapp_click y email_click al pulsar enlaces. Un clic no demuestra el envío de un mensaje ni una venta. No se incluyen correo, teléfono, nombre, importe, texto libre ni URL. No hay adaptador a terceros ni cookies publicitarias.

| Destino futuro | Configuración pendiente |
|---|---|
| Google Analytics | Medición autorizada y traducción del registro a generate_lead |
| Google Ads | Cuenta, acción de conversión, consentimiento publicitario separado y deduplicación por operación |
| Microsoft Advertising | UET y objetivos, limitados al consentimiento concedido |
| LinkedIn Ads | Etiqueta Insight y mapeo de conversiones tras autorización publicitaria |
| Meta Ads | Comprobar autorización, avisos y límites de consentimiento antes de considerar Pixel o Conversions API |

Cualquier activación exige revisar la política de privacidad, la revocación de consentimiento y la CSP por proveedor. El consentimiento comercial del formulario nunca habilita medición ni publicidad. La entrada actual solo incluye ruta del formulario, dominio de referencia externo y UTM admitidos al enviar.

## WhatsApp y LogicGrit Lía

El botón mantiene el enlace autorizado y no adjunta datos del formulario. Queda reservado el futuro uso de LogicGrit Lía del CRM existente. Un equipo autorizado deberá validar primero permisos, alcances y políticas del canal. El diseño posterior prevé preguntas frecuentes con contenido aprobado, solicitud separada de los datos mínimos necesarios y transferencia con contexto y consentimiento si el visitante pide hablar con una persona o hay una excepción. No hay bot paralelo, suscripciones, altas ni cambios de Meta. No se afirma que la función de IA en mensajería esté activa.

## Plan de despliegue, pendiente de aprobación

1. Etiquetar la revisión aprobada y conservar el artefacto anterior, sus cabeceras y reglas de rutas. Construir desde un checkout limpio para que no persistan rutas obsoletas. Revisar el inventario de archivos y ejecutar las pruebas. No publicar el directorio raíz, var, fase3, integracion o prototipo.
2. Antes de guardar datos reales, acordar la versión del aviso, tiempos de conservación, gestión de derechos, ubicación del almacenamiento, encargados y transferencias internacionales. Verificar que el contrato de CRM cubra el ID externo y la transacción de escritura.
3. En staging separado, provisionar un volumen local cifrado y persistente fuera de la raíz web. Probar copia consistente mediante la API de backup SQLite y restauración en un volumen distinto. Configurar LEADS_DB como ruta absoluta solo para el usuario de servicio. No usar la base de prueba ni almacenamiento efímero de Render. No se requieren claves de Neon en la web.
4. Preparar dos servidores WSGI de producción independientes con código de `fase3`, intérprete actualizado y versiones fijadas por el operador. Los destinos son `gateway:application` para POST /api/requests y `gateway:internal` solo en la red privada de n8n. Ambos deben usar la misma ruta de base y la misma máquina, pero redes y secretos separados. La pasarela no llama a n8n; la aplicación privada no expone /store. Usar credenciales distintas y un gestor de secretos. El servidor de vista previa no sirve para producción.
5. Configurar TLS, límite de cuerpo y tiempo, IP del visitante verificada por el proxy y límites del perímetro antes de la aplicación. No aceptar orígenes genéricos. Enviar solo /api/requests al receptor público y preservar Origin e Idempotency-Key. Ninguna ruta de almacenamiento debe ser pública. Configurar el proxy de manera que la aplicación reciba REMOTE_ADDR fiable y fijar tiempo y tamaño de recepción.
6. Importar los dos flujos en staging, aplicar credenciales de prueba, verificar las plantillas con un buzón de pruebas autorizado y simular la suspensión del CRM. Validar alertas, reintentos, cola vencida y conciliación. Una ejecución de pruebas nunca debe apuntar a clientes.
7. Con aprobación independiente, configurar secretos reales y activar el receptor privado, los trabajadores programados y la pasarela con Turnstile verificado. Promover únicamente `dist/release` compilado con la clave pública Turnstile al origen estático. _headers y vercel.json son alternativas según el alojamiento, no configuran el proxy por sí solas. Comprobar CSP, compresión, HTTPS, rutas legales, verificación de propiedad y que los buscadores reciban la versión indexable. No enviar notificaciones reales sin autorización.
8. Vigilar errores de recepción, latencia, capacidad del volumen, trabajos fallidos y antigüedad de pendientes. Realizar una prueba de restauración periódica. Verificar antes del lanzamiento los navegadores físicos y los límites de capacidad.

## Reversión

Si hay confirmaciones inconsistentes, errores de privacidad, fallos legales o problemas de navegación, retirar la candidata y restaurar el artefacto y las reglas de la versión anterior. Inhabilitar temporalmente la recepción con HTTP 503 si no se puede garantizar la escritura. Mantener el volumen, las claves de idempotencia y las copias seguras. Detener los trabajadores si hay riesgo de envíos incorrectos. No descartar solicitudes registradas ni repetir la importación. Conciliar cada ID con el CRM antes de reanudar. Restaurar la base solo ante corrupción confirmada, en un volumen nuevo y con conciliación de las escrituras posteriores. Revisar alertas, cabeceras y rutas tras la reversión y registrar el incidente.

## Control del artefacto público

Configurar el directorio de trabajo en la raíz del repositorio, la compilación con `python -B fase3/build_site.py` y el directorio público exclusivamente en `dist/release`. Antes de promover, ejecutar `python -B -m unittest discover -s fase3/tests -v` en una copia limpia. La prueba de inventario rechaza enlaces simbólicos y archivos inesperados, incluidos secretos, bases, informes privados y flujos. Ante un fallo, detener la publicación. No servir la raíz ni todo dist. La pasarela se instala por separado.

El trabajador de correo puede enviar ambos avisos antes de que Render responda. Validar esa situación en staging y comprobar que al recuperar el CRM no se vuelven a generar. Para instalaciones con solicitudes previas, conciliar los trabajos existentes antes del cambio. No se reencolan registros históricos automáticamente.

La instalación de n8n independiente existente se conserva. Ver deploy/README.md para la candidata de cola; los tests y datos de staging no se reutilizan en producción.
