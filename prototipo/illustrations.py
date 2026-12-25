"""Lightweight vector illustrations for the seven service examples."""
from html import escape
from automation import ICONS


def box(x, y, width, height, kind='panel', radius=10):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" class="{kind}" rx="{radius}"/>'


def text(x, y, label, kind=''):
    return f'<text x="{x}" y="{y}" class="{kind}">{escape(label)}</text>'


def glyph(x, y, name, size=24):
    return f'<path class="glyph" transform="translate({x} {y}) scale({size/24:g})" d="{ICONS[name]}"/>'


def signal(line, delay=False):
    pulse = 'pulse delayed' if delay else 'pulse'
    return f'<path class="wire" d="{line}"/><path class="{pulse}" pathLength="100" d="{line}"/>'


def scene(key, lang):
    def t(es, en):
        return es if lang == 'es' else en

    if key == 'software':
        body = (box(52, 19, 376, 182) + glyph(72, 33, 'web') +
                text(110, 52, t('Órdenes de trabajo', 'Work orders')) +
                '<path class="wire" d="M52 69H428M239 69V201"/>' +
                text(76, 98, t('Por aprobar', 'Pending'), 'sub') +
                text(262, 98, t('Aprobadas', 'Approved'), 'sub') +
                box(74, 115, 144, 56, 'slot') + box(262, 115, 144, 56, 'slot') +
                '<g class="move-task">' + box(262, 115, 144, 56, 'focus') +
                glyph(274, 131, 'tool') + text(307, 149, 'T-082') + '</g>' +
                '<g class="confirm">' + glyph(373, 131, 'ok') + '</g>')
    elif key == 'automation':
        body = signal('M104 112H174Q188 112 188 98V71Q188 57 202 57H321')
        body += signal('M104 112H174Q188 112 188 126V155Q188 169 202 169H321', True)
        body += (box(26, 77, 112, 69) + glyph(65, 94, 'mail', 34) +
                 text(82, 175, t('Correo', 'Email'), 'middle') +
                 box(141, 86, 94, 52, 'focus', 22) + text(188, 119, t('Flujo', 'Flow'), 'middle accent'))
        for y, name, label in [(29, 'crm', t('Ventas', 'Sales')), (141, 'cal', t('Agenda', 'Calendar'))]:
            body += box(289, y, 159, 56) + glyph(306, y+15, name, 26) + text(346, y+34, label)
    elif key == 'ai':
        body = (box(53, 19, 170, 186) + glyph(72, 36, 'doc') + text(108, 55, 'F-128') +
                '<path class="paper" d="M76 84h120M76 99h80M76 114h120"/>' +
                box(70, 140, 135, 40, 'slot') + text(87, 166, t('12 cajas', '12 boxes')) +
                '<path class="laser" d="M41 138H236"/>' + signal('M223 111H286') +
                box(273, 51, 169, 123) + glyph(287, 64, 'ai') +
                text(320, 83, t('Revisión', 'Review')) +
                text(289, 118, t('Pedido · 10', 'Order · 10'), 'sub') +
                text(289, 150, t('+2 por revisar', '+2 to check'), 'warn'))
    elif key == 'web':
        # A brand-led landing page shown at desktop and mobile sizes.
        body = (box(24, 18, 360, 180, 'panel', 14) +
                '<path class="wire" d="M24 53H384"/><path class="dots" d="M44 35h.1m13 0h.1m13 0h.1"/>' +
                text(94, 42, t('Tu marca', 'Your brand'), 'accent brand-title') +
                '<path class="brand-nav" d="M281 36h24m13 0h15m13 0h17"/>' +
                box(40, 65, 328, 116, 'brand-canvas', 9) +
                text(57, 95, t('Tu identidad.', 'Your identity.'), 'brand-headline') +
                text(57, 118, t('Tu estilo.', 'Your style.'), 'brand-headline accent') +
                '<path class="brand-nav" d="M57 135h103m-103 10h77"/>' +
                box(57, 155, 112, 17, 'focus', 7) + text(113, 167, t('Contáctanos','Contact us'), 'middle brand-cta') +
                '<g class="brand-shape"><circle cx="295" cy="120" r="43" fill="#124765"/><circle cx="295" cy="120" r="32" fill="#126e7b"/><circle cx="295" cy="120" r="17" fill="#33d8c7"/><path class="brand-ring" d="M258 151Q226 134 272 93T340 98Q354 112 313 152T258 151"/></g>' +
                box(354, 68, 93, 146, 'panel', 14) +
                '<path class="brand-nav" d="M383 80h34"/>' +
                box(363, 89, 75, 104, 'brand-canvas', 6) +
                text(400, 106, t('Tu marca','Your brand'), 'middle brand-mobile') +
                '<circle cx="400" cy="133" r="19" fill="#126e7b"/><circle cx="400" cy="133" r="9" fill="#33d8c7"/>' +
                '<path class="brand-nav" d="M375 159h49m-49 7h34"/>' +
                box(376, 175, 48, 10, 'focus', 5) + text(400, 182.5, t('Contacto','Contact'), 'middle brand-mobile-cta') +
                '<path class="brand-nav" d="M388 204h25"/>')
    elif key == 'crm':
        body = signal('M184 90H296') + signal('M296 140H184', True)
        for x, name, label, detail in [(24, 'crm', 'CRM', t('Venta', 'Sale')),
                                       (290, 'box', t('Pedidos', 'Orders'), t('Preparar', 'Pick list'))]:
            body += (box(x, 42, 166, 143) + glyph(x+15, 60, name) + text(x+49, 79, label) +
                     text(x+17, 120, 'L-302', 'sub') + text(x+17, 158, detail, 'accent'))
        body += '<path class="glyph" d="M271 82l8 8-8 8M209 132l-8 8 8 8"/>'
    elif key == 'support':
        body = signal('M190 117H293') + box(280, 49, 164, 129)
        for y in (40, 92, 144):
            body += (box(38, y, 160, 42) + '<path class="dots" d="M58 %d h.1m15 0h.1"/>' % (y+21)
                     + f'<path class="paper" d="M124 {y+21}h50"/>')
        body += (text(362, 82, t('Recuperación', 'Recovery'), 'middle') +
                 '<path class="trace" pathLength="100" d="M300 115h29l8-13 10 28 16-38 10 23h50"/>' +
                 glyph(296, 141, 'ok', 22) + text(327, 158, t('Copia lista', 'Backup'), 'accent'))
    else:
        body = ('<g class="globe" transform="rotate(-19 240 112)">'
                '<circle cx="240" cy="112" r="104"/><ellipse cx="240" cy="112" rx="61" ry="104"/>'
                '<ellipse cx="240" cy="112" rx="104" ry="50"/><path d="M136 112H344M240 8V216"/></g>' +
                signal('M86 107Q223 -49 392 113') + signal('M392 112Q270 267 86 107', True) +
                box(19, 84, 169, 56) + glyph(32, 100, 'web') + text(65, 119, t('Desarrollo', 'Build')) +
                box(294, 84, 167, 56) + glyph(308, 100, 'globe') + text(340, 119, t('Tu marca', 'Your brand')))
    return f'<svg viewBox="0 0 480 224" focusable="false">{body}</svg>'
