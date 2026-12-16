# LogicGrit · Prototipo de fase 2

El alcance se limita a una maqueta navegable. La referencia externa a esta carpeta es el sitio de `ba10cdf`. No desplegar esta carpeta ni integrarla en la rama de producción. No contiene un cliente del CRM ni realiza envíos.

## Vista previa

Con Python 3, desde `prototipo/`, ejecuta `python -m http.server 3000 --bind 127.0.0.1`. Abre la raíz de ese servidor o entra directamente en `/es/` o `/en/`. El entorno de revisión en la nube utiliza su propio servidor para excluir fuentes y listados. Abre la ruta de idioma explícita si el almacenamiento está bloqueado. No uses datos personales. Los enlaces a WhatsApp y correo abren canales externos reales.

## Edición

- `build.py` define el HTML común, la portada, el proceso y las preguntas frecuentes. `main.css` y `main.js` contienen estilos, navegación y detección del idioma.
- `orbita`, `lab`, `services` y `contacto` agrupan sus propias funciones Python, estilos y JavaScript cuando es necesario. La órbita selecciona una acción cada 4,2 segundos. Pulsar un nodo o usar las flechas mantiene el giro y concede 4,2 segundos de lectura antes de avanzar desde el paso elegido. Con movimiento reducido se cambia de paso manualmente. El laboratorio permite alternar dos entradas por caso y avanzar entre tres pasos.
- Tras editar fuentes, ejecuta `python -B build.py` desde esta carpeta con Python 3 y Pillow (probado con Pillow 13). El generador recrea las páginas en ambos idiomas, agrupa los recursos de la portada en `assets/preview.css` y `assets/preview.js`, y prepara los WebP desde los originales del repositorio. El sitio funciona sin dependencias externas en tiempo de ejecución.
- Las copias de las dos rutas legales se mantienen idénticas a sus originales. Las variantes `offline.html` solo adaptan rutas. Evita cambios editoriales en estos archivos generados.
- La selección manual se guarda en `logicgrit-language`. En la raíz, sin selección previa, se usa el idioma del navegador por falta de una señal de país verificable. Los idiomas distintos al español reciben inglés.
- El prototipo de revisión se marca como no indexable y no incorpora el JSON-LD del sitio publicado. Mantener desactivadas las conexiones externas automáticas, las escrituras al CRM y los envíos. Revisar el hash CSP de la web de origen y las autorizaciones de Meta antes de una publicación futura.

## Comprobaciones

Comparar portada y pie en español e inglés. Probar teclado y Escape en móvil, avance continuo al interactuar y movimiento reducido, las dos rutas legales, los siete casos del laboratorio y las cuatro intenciones del formulario. Comprobar al menos 320, 390, 768 y 1440 px sin desbordamiento. Los formularios solo muestran resultados locales de validación.

## Copia portátil

Después de generar el sitio, ejecuta `python -B portable.py RUTA_DE_SALIDA` para crear `LogicGrit.html` fuera del sitio. Esta edición incluye los recursos en el documento, conserva la navegación bilingüe y ofrece acceso a las dos páginas legales. Usa parámetros de URL para cambiar de vista y requiere JavaScript. La versión web usa las rutas completas y mantiene la navegación básica sin JavaScript.
