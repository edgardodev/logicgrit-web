# LogicGrit · Candidata de fase 3

La versión para revisión se construye desde `fase3/` y reutiliza los componentes visuales aprobados de `prototipo/`. No publiques la raíz del repositorio. Conserva la web anterior y sus archivos legales como referencia. Solo la salida estática `dist/release/` es candidata para una publicación futura, junto al receptor y a los flujos configurados por separado.

Con Python 3.12 y SQLite 3.35 o posterior, desde la raíz del proyecto:

```bash
python -B fase3/build_site.py
python -B -m unittest discover -s fase3/tests -v
python -B fase3/preview.py
```

Abre [la portada local](http://127.0.0.1:3000/es/) o [la versión inglesa](http://127.0.0.1:3000/en/). El formulario solo recibe direcciones de ejemplo en esta vista. El servicio no envía mensajes ni conecta con el CRM. No usa claves externas. Para Windows, `py -3.12` puede sustituir a `python`.

- [Operación, pruebas y reversión](fase3/OPERACION.md)
- [Contrato, n8n, CRM y notificaciones](fase3/integracion/README.md)
- [Revisión de seguridad y privacidad](fase3/SEGURIDAD.md)
- [Resultados y alcance](fase3/RESULTADOS.md)
- [Página de la fase 2](prototipo/README.md)

## Versiones y alcance

La versión anterior de la raíz permanece como referencia en Git. Sus instrucciones de hospedaje pertenecen a la web anterior. No ejecutes un servidor de archivos sobre el repositorio completo. El único servidor local de la candidata es `fase3/preview.py`. Los documentos de revisión y la base de prueba nunca deben formar parte del directorio público.

No se ha autorizado publicación ni conexión con las plataformas externas. Mantén inactivos los flujos hasta comprobar el contrato del CRM, las credenciales y los permisos.
