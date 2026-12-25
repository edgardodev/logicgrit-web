"""Localized commercial copy. The same key drives URLs, alternate links and the form."""
from typing import NamedTuple


class Page(NamedTuple):
    slug: str
    title: str
    description: str
    headline: str
    problem: str
    steps: tuple
    question: str
    answer: str


PAGES = {
'software': (
    Page('software-a-medida', 'Desarrollo de software a medida',
         'Desarrollo de software a medida para empresas: aplicaciones web, CRM, sistemas de gestión, portales y plataformas SaaS adaptados a tu operación.',
         'Una aplicación para tu forma de trabajar',
         'Diseñamos el sistema que tu empresa necesita, desde una aplicación de gestión de clientes hasta un portal de operaciones, inventarios o reservas. Centralizamos información, usuarios, tareas y decisiones sin depender de hojas dispersas.',
         (('Recibir la solicitud', 'El técnico registra el equipo, el problema y la prioridad desde el celular.'),
          ('Asignar la decisión', 'El responsable revisa la orden y el presupuesto con permisos adecuados a su cargo.'),
          ('Consultar el historial', 'Operaciones puede reconstruir quién tomó cada decisión y qué tarea falta.')),
         '¿Qué pasa con los datos de mis hojas actuales?', 'Revisamos duplicados y formatos, probamos una muestra y acordamos cómo comprobar la migración antes de sustituir una hoja.'),
    Page('custom-software-development', 'Custom software development for businesses',
         'Custom software development for businesses: web applications, CRM, management systems, portals and SaaS platforms built around your operations.',
         'Software that fits the way you work',
         'We build the system your business needs, from a customer management app to an operations, inventory or booking portal. Keep information, users, tasks and decisions in one place instead of scattered spreadsheets.',
         (('Capture the request', 'A technician records the machine, issue and priority from a phone.'),
          ('Route the approval', 'The owner reviews the work and budget with access appropriate to their role.'),
          ('Trace the decision', 'Operations can see who approved the work and which tasks remain open.')),
         'Can we keep our spreadsheet history?', 'We check formats and duplicates, run a sample import and agree on reconciliation checks before retiring a spreadsheet.')),
'automation': (
    Page('automatizacion-empresarial', 'Automatización de procesos empresariales',
         'Automatiza ventas, correos, compras, facturas, cobros, reservas, inventario y alertas con flujos que conectan tus herramientas y dejan las decisiones sensibles a tu equipo.',
         'Que cada solicitud tenga un siguiente paso',
         'Un pedido llega por correo, alguien copia los datos y otra persona consulta inventario. Si nadie avisa del cambio, la venta se queda esperando.',
         (('Entender el recorrido', 'Seguimos un pedido real desde la entrada hasta el despacho y localizamos dónde se transcribe información.'),
          ('Aplicar tus reglas', 'El flujo consulta existencias, reserva unidades y pide revisión si falta producto.'),
          ('Comprobar el cambio', 'Comparamos tiempos de gestión y correcciones antes y después del piloto para decidir qué ampliar.')),
         '¿Por qué proceso conviene empezar?', 'Prioriza una tarea frecuente con reglas claras y una persona que pueda validar las excepciones. La gestión de pedidos suele ser un buen punto de partida.'),
    Page('business-process-automation', 'Business process automation services',
         'Automate sales, email, purchasing, invoices, payments, bookings, inventory and alerts. Connect your tools and keep your team in control of sensitive decisions.',
         'Give every request a next step',
         'An order arrives by email. One person copies the details and another checks stock. If the handoff is missed, the sale waits.',
         (('Map the handoff', 'We follow an order from inbox to dispatch to find repeated data entry.'),
          ('Apply your rules', 'The workflow checks stock, reserves units and requests a review when quantities fall short.'),
          ('Evaluate the pilot', 'Compare handling times and corrections before and after the pilot to decide what to expand.')),
         'Which process should we automate first?', 'Choose a frequent task with clear rules and someone who can review exceptions. Order processing is often a good place to start.')),
'n8n': (
    Page('automatizacion-con-n8n', 'Automatización e integraciones con n8n',
         'Automatiza correos, facturas de proveedores, formularios y CRM con n8n: clasificación, archivos organizados, notificaciones, control de duplicados y reintentos.',
         'Conecta tus herramientas con n8n',
         'Una bandeja de correo puede acumular facturas, cotizaciones y avisos de entrega sin responsable. Con n8n clasificamos los mensajes, guardamos adjuntos y registramos cada solicitud para que compras, contabilidad o ventas reciban la información adecuada.',
         (('Validar la entrada', 'El flujo identifica el tipo de correo, verifica datos y utiliza una referencia única para evitar duplicados.'),
          ('Guardar antes de continuar', 'El correo y sus documentos se registran según tus reglas antes de sincronizar con el CRM o el sistema de compras.'),
          ('Recuperar pendientes', 'Se asignan responsables y recordatorios de seguimiento o vencimiento. Si falla la entrega, se reintenta con límites y se avisa al equipo.')),
         '¿Se puede trabajar con una instalación de n8n existente?', 'Revisamos la versión, los permisos y la capacidad de ejecución. Probamos el flujo con datos de ejemplo antes de solicitar acceso a sistemas operativos.'),
    Page('n8n-automation', 'n8n workflow automation and integrations',
         'Automate supplier email, invoices, forms and CRM with n8n: classification, organized documents, alerts, duplicate handling and retries.',
         'Connect your tools with n8n',
         'An inbox can fill up with invoices, quotes and delivery updates without an owner. We build n8n workflows to classify messages, save attachments and log requests so purchasing, accounting or sales receive the right information.',
         (('Validate incoming data', 'The workflow identifies the email type, checks required fields and uses a unique reference to avoid duplicates.'),
          ('Store the inquiry', 'Emails and documents are logged according to your rules before syncing with your CRM or purchasing system.'),
          ('Recover missed deliveries', 'Owners and follow-up or due-date reminders are assigned. Bounded retries handle delivery failures and alert the team when intervention is needed.')),
         'Can you use our existing n8n installation?', 'We review the version, permissions and execution capacity. We test with sample data before requesting production access.')),
'ai': (
    Page('inteligencia-artificial-empresas', 'Inteligencia artificial aplicada a empresas',
         'Clasifica solicitudes y revisa documentos con IA. Diseñamos controles para que tu equipo valide discrepancias y decisiones sensibles.',
         'Encuentra lo que necesita revisión',
         'Leer cada factura completa para descubrir una diferencia de dos unidades consume tiempo y atención. La IA puede extraer los datos y dirigir la revisión.',
         (('Elegir los campos', 'Definimos qué referencias, cantidades e importes necesita contabilidad.'),
          ('Contrastar documentos', 'Comparamos los campos de la factura con la orden y señalamos valores dudosos.'),
          ('Conservar el control', 'Una persona revisa los casos ambiguos y autoriza el pago según las reglas de tu empresa.')),
         '¿Cómo se comprueba la calidad?', 'Usamos muestras autorizadas, comparamos las extracciones con una revisión humana y acordamos qué errores requieren intervención.'),
    Page('applied-ai-services', 'Applied AI and document processing services',
         'Classify inquiries and review documents with AI. Keep staff in control of discrepancies and sensitive decisions through clear review rules.',
         'Find the items that need a closer look',
         'Reading an entire invoice to spot a two-unit discrepancy takes time and attention. AI can extract the important details and focus the review.',
         (('Choose the fields', 'We identify the references, quantities and amounts that accounting needs.'),
          ('Compare documents', 'The workflow checks invoice fields against purchase orders and flags uncertain values.'),
          ('Keep people in control', 'A reviewer resolves ambiguous cases and authorizes payments under your rules.')),
         'How do you check accuracy?', 'We use approved samples, compare extractions with human review and agree which errors must trigger intervention.')),
'web': (
    Page('desarrollo-web-saas', 'Diseño web premium y desarrollo web empresarial',
         'Diseñamos páginas web premium, sitios corporativos, landing pages y tiendas online con identidad de marca, diseño móvil, SEO técnico e integraciones.',
         'Una web que se sienta como tu marca',
         'Tu empresa no necesita verse como una plantilla más. Diseñamos sitios web a medida con tu estilo, colores y personalidad, desde una página de lanzamiento hasta una tienda online o plataforma SaaS. La web puede recibir solicitudes, conectarlas con tu equipo y ayudarte a presentar tus servicios con claridad.',
         (('Construimos tu estilo visual', 'Definimos la estética a partir de tu identidad: color, tipografía, imágenes, navegación y movimiento cuando aporte valor.'),
          ('Diseñamos para tus clientes', 'Creamos páginas rápidas, adaptables a celular y escritorio, con formularios, llamadas a la acción y catálogo según tus objetivos.'),
          ('Preparamos la web para crecer', 'Configuramos estructura para buscadores, versiones en idiomas cuando se requieran e integraciones con CRM, correo, reservas o pagos según el proyecto.')),
         '¿Pueden crear una página sin usar una plantilla genérica?', 'Sí. Partimos de los objetivos y de la identidad de tu empresa. Definimos el diseño, revisamos una propuesta contigo y construimos la experiencia a medida antes de publicarla.'),
    Page('web-and-saas-development', 'Premium web design and business web development',
         'Custom-branded websites, corporate sites, landing pages and online stores with mobile-friendly design, technical SEO and business integrations.',
         'A website that feels like your brand',
         'Your business deserves more than another template. We design custom websites around your style, colors and personality, from a launch page to an online store or SaaS platform. Connect inquiries to your team and present your services clearly.',
         (('Create your visual direction', 'Shape the look around your brand: color, typography, imagery, navigation and motion where it adds value.'),
          ('Design for your customers', 'Build fast, mobile-friendly pages with forms, clear calls to action and catalogs tailored to your goals.'),
          ('Prepare your site to grow', 'Set up search-friendly structure, multilingual pages when required, and CRM, email, bookings or payment integrations according to the project.')),
         'Can you design a website without a generic template?', 'Yes. We start with your goals and brand identity, review a design direction with you and build a tailored experience before launch.')),
'crm': (
    Page('integraciones-crm-api', 'Integraciones CRM y API para empresas',
         'Integramos tu CRM con tiendas, facturación y logística mediante API para mantener pedidos y fichas de clientes al día sin duplicar registros.',
         'Una venta, la misma información en cada equipo',
         'Cuando ventas confirma un trato por correo, logística puede trabajar con una dirección anterior. Conectamos los sistemas que necesitan compartir el pedido.',
         (('Definir el dato de referencia', 'Acordamos qué herramienta mantiene la dirección, el precio y el estado de cada envío.'),
          ('Conectar por API', 'Cada cambio autorizado actualiza los campos necesarios en el sistema de destino.'),
          ('Evitar duplicados', 'Una referencia de entrega permite reconocer un aviso repetido y revisar discrepancias.')),
         '¿Y si una herramienta no tiene API?', 'Estudiamos las exportaciones disponibles, su frecuencia y los permisos del proveedor antes de proponer una alternativa.'),
    Page('crm-api-integration', 'CRM and API integration services',
         'Integrate your CRM with e-commerce, billing and logistics systems. Keep customer records and order status current without duplicate entry.',
         'Keep sales and operations on the same order',
         'When sales confirms a deal by email, logistics may still have an old shipping address. We connect the systems that need to share the order.',
         (('Assign data ownership', 'Agree which tool owns the address, price and shipment status.'),
          ('Connect through APIs', 'Authorized changes update the necessary fields in the receiving system.'),
          ('Handle duplicates', 'A delivery reference identifies repeated notifications and makes discrepancies easier to review.')),
         'What if one tool has no API?', 'We look at supported exports, update frequency and provider permissions before proposing an alternative.')),
'support': (
    Page('infraestructura-tecnologica', 'Infraestructura tecnológica y soporte',
         'Prepara tus aplicaciones para incidentes con monitoreo, copias de seguridad, pruebas de restauración y procedimientos de recuperación.',
         'Prepara la recuperación antes de una interrupción',
         'Tener una copia de seguridad aporta poco si nadie ha probado cómo recuperarla. Definimos prioridades con quienes dependen de cada aplicación.',
         (('Identificar dependencias', 'Registramos servicios críticos, responsables y el orden en que deben volver a funcionar.'),
          ('Detectar incidencias', 'Configuramos controles de disponibilidad y alertas con una ruta de atención acordada.'),
          ('Ensayar la recuperación', 'Restauramos una copia en un entorno aislado y documentamos los pasos y tiempos observados.')),
         '¿Incluye atención fuera de horario?', 'La cobertura y los tiempos de respuesta se acuerdan según la criticidad de cada servicio y la disponibilidad del equipo.'),
    Page('it-infrastructure-support', 'IT infrastructure and recovery services',
         'Prepare applications for outages with monitoring, backups, restore tests and a documented recovery plan tailored to your operations.',
         'Plan for recovery before an outage',
         'A backup offers little reassurance until someone has tested a restore. We set recovery priorities with the people who depend on each application.',
         (('Identify dependencies', 'List critical services, owners and the sequence in which systems must return.'),
          ('Detect incidents', 'Set availability checks and alerts with an agreed escalation path.'),
          ('Rehearse recovery', 'Restore a copy in isolation and document the steps and observed recovery times.')),
         'Do you provide after-hours support?', 'Coverage and response times are agreed based on service criticality and team availability.')),
'agency': (
    Page('desarrollo-marca-blanca', 'Desarrollo de software de marca blanca',
         'Colaboramos con agencias de España y otros mercados en proyectos de software bajo su marca. Acordamos alcance, horarios, entregas y documentación.',
         'Tu agencia mantiene la relación con el cliente',
         'Un contrato nuevo puede exigir capacidad técnica adicional. Trabajamos bajo tu marca y acordamos quién se comunica con el cliente en cada etapa.',
         (('Delimitar responsabilidades', 'Definimos alcance, confidencialidad, propiedad del código y criterios de aceptación.'),
          ('Coordinar horarios', 'Acordamos ventanas de revisión entre Colombia, España y otros mercados europeos y documentamos decisiones para el siguiente turno.'),
          ('Transferir el proyecto', 'Tu equipo recibe código, pruebas y documentación para continuar el mantenimiento.')),
         '¿Quién presenta las entregas?', 'Tu agencia decide si participa nuestro equipo. Podemos preparar una demostración y las notas de entrega para que las presentes directamente.'),
    Page('white-label-software-development', 'White-label software development for agencies',
         'Extend your agency’s engineering capacity with white-label delivery. Plan reviews across the US, Canada, the UK and Europe with clear handoffs.',
         'Keep your agency in charge of the client relationship',
         'A new contract can stretch an engineering team. We deliver software under your brand and agree who speaks to the client at each stage.',
         (('Define responsibilities', 'Set scope, confidentiality, code ownership and acceptance criteria.'),
          ('Coordinate time zones', 'Plan review windows with teams in the United States, Canada, the United Kingdom or Europe. Record decisions for the next working day.'),
          ('Hand over the project', 'Receive source code, tests and operating notes so your team can support the client.')),
         'Who presents the work?', 'Your agency chooses whether we join client calls. We can prepare a demo and release notes for your team to present directly.')),
}


def route(key, lang):
    if not key:
        return f'/{lang}/'
    base = 'servicios' if lang == 'es' else 'services'
    return f'/{lang}/{base}/{PAGES[key][int(lang=="en")].slug}/'
