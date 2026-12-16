# LogicGrit · Prototipo de fase 2

Versión privada para revisión de la fase 2. La referencia externa a esta carpeta es el sitio de `ba10cdf`. No desplegar esta carpeta ni integrarla en la rama de producción. No contiene un cliente del CRM ni realiza envíos.

## Vista previa

Con Python 3, desde `prototipo/`, ejecuta `python -m http.server 3000 --bind 127.0.0.1`. Abre la raíz de ese servidor o entra directamente en `/es/` o `/en/`. El entorno de revisión en la nube utiliza su propio servidor para excluir fuentes y listados. Abre la ruta de idioma explícita si el almacenamiento está bloqueado. No uses datos personales. Los enlaces a WhatsApp y correo abren canales externos reales.

## Edición

- `build.py` define el HTML común, la portada, el proceso y las preguntas frecuentes. `main.css` y `main.js` contienen estilos, navegación y detección del idioma.
- `orbita`, `automation`, `lab`, `services` y `contacto` agrupan sus propias funciones Python, estilos y JavaScript cuando es necesario. La órbita selecciona una acción cada 4,2 segundos. Pulsar un nodo o usar las flechas mantiene el giro y concede 4,2 segundos de lectura antes de avanzar desde el paso elegido. Con movimiento reducido se cambia de paso manualmente. El laboratorio arranca al elegir un proceso, una de sus dos situaciones o un enlace directo a un caso. Pulsar un paso fija la vista en ese punto. Volver a elegir el proceso o pulsar la flecha circular reinicia la simulación. Sin JavaScript, los siete casos principales se leen en elementos `details`.
- Tras editar fuentes, ejecuta `python -B build.py` desde esta carpeta con Python 3 y Pillow (probado con Pillow 13). El generador recrea las páginas en ambos idiomas, agrupa los recursos de la portada en `assets/preview.css` y `assets/preview.js`, y prepara los WebP desde los originales del repositorio. El sitio funciona sin dependencias externas en tiempo de ejecución.
- Las copias de las dos rutas legales se mantienen idénticas a sus originales. Las variantes `offline.html` solo adaptan rutas. Evita cambios editoriales en estos archivos generados.
- La selección manual se guarda en `logicgrit-language`. En la raíz, sin selección previa, se usa el idioma del navegador por falta de una señal de país verificable. Los idiomas distintos al español reciben inglés.
- El prototipo de revisión se marca como no indexable y no incorpora el JSON-LD del sitio publicado. Mantener desactivadas las conexiones externas automáticas, las escrituras al CRM y los envíos. Revisar el hash CSP de la web de origen y las autorizaciones de Meta antes de una publicación futura.

## Automatización, servicios y SEO

- `#automatizacion` presenta la comparación manual y automática. `automation.py` contiene también los iconos de línea compartidos. Las animaciones decorativas se detienen fuera del área visible y respetan la preferencia de movimiento reducido.
- `lab.py` organiza siete casos, sus variantes y las pantallas de cada paso. Para enlazar un caso usa el identificador compartido en los dos idiomas, por ejemplo `/es/#demo-orders` o `/en/#demo-orders`.
- `services.py` controla los textos, los enlaces a casos y las rutas futuras de cada servicio. Los identificadores de servicio coinciden con las opciones de `contacto.py`. Las ilustraciones SVG se generan en `illustrations.py`.
- El generador escribe [el plan de páginas de servicios](servicios-seo.md). Las rutas futuras quedan fuera de la navegación hasta que se apruebe cada página. Los enlaces actuales apuntan a los artículos de la portada. Las etiquetas canónicas y de idioma de la vista privada usan rutas relativas. Antes de indexar, definir el origen público aprobado y emitir las URLs absolutas recíprocas.

## Comprobaciones

Comparar portada y pie en español e inglés. Probar teclado y Escape en móvil, avance continuo al interactuar y movimiento reducido, las dos rutas legales, los siete casos del laboratorio y las cuatro intenciones del formulario. Comprobar al menos 320, 390, 768 y 1440 px sin desbordamiento. Validar que el formulario genere un resumen local, lo descarte al cambiar los datos y no haga solicitudes de red.

## Copia portátil

Después de generar el sitio, ejecuta `python -B portable.py RUTA_DE_SALIDA` para crear `LogicGrit.html` fuera del sitio. Esta edición incluye los recursos en el documento, conserva la navegación bilingüe y ofrece acceso a las dos páginas legales. Usa parámetros de URL para cambiar de vista y requiere JavaScript. La versión web usa las rutas completas y mantiene la navegación básica sin JavaScript.
