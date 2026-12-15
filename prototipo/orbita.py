from math import cos, sin, pi
from random import Random

# Five stages of the same imaginary appointment, shown in the same order as the controls.
NODES = [
    ('WhatsApp','WhatsApp','Entrada','Input','Una persona pide cita por WhatsApp.','A customer requests an appointment on WhatsApp.', 'M20.5 11.8a8.6 8.6 0 0 1-12.6 7.6L3 21l1.5-4.8a8.6 8.6 0 1 1 16-4.4ZM9 8l1.3 2.2-1 1c.6 1.5 1.9 2.7 3.6 3.4l1-1 2.2 1.1c0 1.9-1.2 2.2-2.7 1.9-3-.7-5.8-3.6-6-6.3Q7 8 9 8Z'),
    ('IA','AI','Interpretación','Interpretation','La IA identifica el servicio y la fecha.','AI identifies the service and preferred date.', 'M10 4c.6 6 2.5 8 8 8.5-5.5.7-7.4 2.5-8 8.5-.6-6-2.5-7.8-8-8.5C7.5 12 9.4 10 10 4ZM18 2v6m-3-3h6m-2 12v4m-2-2h4'),
    ('Agenda','Calendar','Ejecución','Action','La agenda reserva el horario elegido.','The calendar books the selected time.', 'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM7 3v4m10-4v4M3 10h18M9 15l2 2 4-4'),
    ('CRM','CRM','Registro','Record','El CRM actualiza la ficha del cliente.','The CRM updates the customer record.', 'M20 6a8 3 0 1 1-16 0 8 3 0 1 1 16 0ZM4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0'),
    ('Confirmación','Confirmed','Resultado','Outcome','El cliente recibe la confirmación de su cita.','The customer receives a booking confirmation.', 'M21 12a9 9 0 1 1-9-9 9 9 0 0 1 9 9ZM7.5 12l3 3 6-6'),
]

def _sky():
    # Stable coordinates keep the celestial background identical between locales.
    rng = Random(141)
    # Each path draws one layer of points, avoiding a DOM node per star.
    layers = [[], [], [], []]
    for n in range(310):
        t = rng.random() * 2 * pi
        radius = rng.uniform(.32, 1)
        x, y = 330 + radius * 324 * cos(t), 250 + radius * 244 * sin(t)
        layer = rng.choice([0, 0, 1, 1, 2, 3])
        layers[layer].append(f'M{x:.1f} {y:.1f}h.01')
    paths = []
    for i, (width, opacity) in enumerate([(1.2, .48), (1.8, .45), (2.6, .35), (3.8, .25)]):
        group = 'orb-stars orb-far' if i % 2 else 'orb-stars'
        paths.append(f'<path class="{group}" d="{"".join(layers[i])}" stroke="#82e4ff" '
                     f'stroke-width="{width}" stroke-linecap="round" opacity="{opacity}"/>')
    return '<g opacity=".62">' + ''.join(paths) + '</g>'


def _track(n, rx, ry, angle, start):
    return f'''<g transform="rotate({angle} 330 250)" fill="none">
        <ellipse id="orb-rail{n}" cx="330" cy="250" rx="{rx}" ry="{ry}" pathLength="1000"/>
        <use href="#orb-rail{n}" stroke="url(#orb-spectrum)" stroke-width="1.3"/>
        <g stroke-dashoffset="{start}" class="orb-run orb-run{n}">
            <use href="#orb-rail{n}" stroke="#00c8ff" stroke-width="10" stroke-dasharray="94 906" opacity=".10"/>
            <use href="#orb-rail{n}" stroke="#00c8ff" stroke-width="5" stroke-dasharray="88 912" opacity=".18"/>
            <use href="#orb-rail{n}" stroke="#04baff" stroke-width="2" stroke-dasharray="130 870" opacity=".7"/>
            <use href="#orb-rail{n}" stroke="#38efff" stroke-width="2.5" stroke-dasharray="62 938"/>
            <use href="#orb-rail{n}" stroke="#eaffff" stroke-width="5" stroke-dasharray="1 999" stroke-linecap="round"/>
        </g></g>'''

def _world():
    rails=''.join(_track(i,*p) for i,p in enumerate([(309,144,-23,175),(301,169,23,560),(264,211,-9,810)]))
    spokes=''.join(f'<path class="orb-link" d="M330 250 L{x} {y}"/>' for x,y in [(128,113),(433,57),(556,223),(453,420),(132,385)])
    return f'''<svg class="orb-world" viewBox="0 0 660 500" aria-hidden="true" focusable="false">
    <defs>
        <linearGradient id="orb-spectrum" x1="0" x2="1" y1="0" y2="1">
        <stop stop-color="#108fff" stop-opacity=".12"/><stop offset=".26" stop-color="#1ed7ff" stop-opacity=".75"/><stop offset=".53" stop-color="#116bde" stop-opacity=".43"/><stop offset=".75" stop-color="#30fff1" stop-opacity=".63"/><stop offset="1" stop-color="#108fff" stop-opacity=".22"/>
        </linearGradient>
    </defs>
    {_sky()}
    <g fill="none" stroke="#42a3fb" stroke-width=".9">
        <ellipse cx="330" cy="250" rx="243" ry="223" stroke-dasharray="2 7" opacity=".66"/>
        <ellipse cx="330" cy="250" rx="292" ry="184" transform="rotate(-26 330 250)" opacity=".25"/>
        <ellipse cx="330" cy="250" rx="279" ry="142" transform="rotate(21 330 250)" opacity=".4"/>
        {spokes}
    </g>
    {rails}
    <g class="orb-gear" fill="none">
        <circle cx="330" cy="250" r="127" stroke="#0bbaff" stroke-dasharray="1 5" stroke-width="4" opacity=".55"/>
        <circle cx="330" cy="250" r="117" stroke="#5afff8" stroke-dasharray="56 53 10 8 20 100" stroke-width="2" opacity=".83"/>
        <circle cx="330" cy="250" r="110" stroke="#087bff" stroke-dasharray="192 95 63 88" stroke-width="1.5"/>
    </g>
    </svg>'''

def render(lang):
    e = int(lang == 'en')
    title,simulation,play,pause,previous,forward = (('Órbita Operativa','Simulación','Reproducir animación','Pausar animación','Paso anterior','Paso siguiente'), ('Operational Orbit','Simulation','Play animation','Pause animation','Previous step','Next step'))[e]
    buttons=[]
    copy=[]
    for i,row in enumerate(NODES):
        name,stage,body,d = row[e],row[e+2],row[e+4],row[6]
        buttons.append(f'''<button type="button" class="orb-node" aria-label="{i+1}. {name} · {stage}" aria-pressed="{'true' if not i else 'false'}" aria-controls="orb-status" disabled><svg aria-hidden="true" viewBox="0 0 24 24"><path d="{d}"/></svg>{name}</button>''')
        copy.append(f'<li><strong>{stage}</strong> {body}</li>')
    return f'''<section class="orb-demo" aria-label="{title} · {simulation}">
       <div class="orb-stage">
           {_world()}
           <div class="orb-core" aria-hidden="true"><picture><source srcset="../assets/logicgrit-mark.webp" type="image/webp"><img src="../assets/logicgrit-mark.png" alt="" width="132" height="132"></picture></div>
           <div class="orb-nodes">{''.join(buttons)}</div>
       </div>
       <div class="orb-foot">
           <div class="orb-message"><span class="orb-kicker">{simulation} <span class="orb-count"></span></span>
           <ol id="orb-status" aria-live="off">{''.join(copy)}</ol></div>
           <div class="orb-controls" hidden>
             <button type="button" aria-label="{previous}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
             <button type="button" data-play="{play}" data-pause="{pause}" aria-label="{play}"><svg aria-hidden="true" viewBox="0 0 24 24"><path class="orb-play" d="M6 4l13 8-13 8Z"/><path class="orb-pause" d="M6 4h4v16H6ZM14 4h4v16h-4Z"/></svg></button>
             <button type="button" aria-label="{forward}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
           </div>
       </div>
   </section>'''
