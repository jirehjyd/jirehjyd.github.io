"""Arma la página pública y las listas (RSS) que lee Pinterest. Solo incluye los juegos que ya están a la venta en Gumroad."""
import datetime, email.utils, html, json, os, sys, urllib.request
TIENDA = 'https://jirehjyd.gumroad.com'; SITIO = os.environ.get('SITIO', 'https://jirehjyd.github.io')
T = {'es': ('Juegos de escape para imprimir', 'Ver y comprar', 'Todos los juegos', 'Español'), 'en': ('Printable escape games for kids', 'See and buy', 'All the games', 'English'), 'pt': ('Jogos de escape para imprimir', 'Ver e comprar', 'Todos os jogos', 'Português')}
CSS = 'body{margin:0;font-family:Arial,sans-serif;color:#22303c;background:#eef4fa}main{max-width:960px;margin:auto;padding:24px 16px}h1{color:#1c5c8c;font-size:28px;margin:0 0 16px}nav a{margin-right:16px}a{color:#1c5c8c}.r{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px;margin-top:24px}.r a{background:#fff;border-radius:12px;overflow:hidden;text-decoration:none;color:inherit}.r img{width:100%;display:block}.r span{display:block;padding:12px}.f{max-width:480px;margin:auto}.f img{width:100%;border-radius:12px;margin:0 0 16px}.f p{line-height:1.5}.b{display:block;background:#1c5c8c;color:#fff;text-align:center;padding:16px;border-radius:12px;text-decoration:none;font-weight:bold;margin:24px 0}'
def venta(i):
    try:
        with urllib.request.urlopen(urllib.request.Request('%s/l/%s' % (TIENDA, i), headers={'User-Agent': 'Mozilla/5.0'}), timeout=40) as r: return r.status == 200
    except OSError as e: print('Todavía no:', i, e); return False
def pagina(idioma, tit, cuerpo, cab=''): return '<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><!--PINTEREST-->%s<style>%s</style></head><body><main>%s</main></body></html>' % (idioma, html.escape(tit), cab, CSS, cuerpo)
def escribe(r, t):
    cod = open('pinterest.txt').read().strip() if os.path.exists('pinterest.txt') else ''; open(r, 'w', encoding='utf-8').write(t.replace('<!--PINTEREST-->', '<meta name="p:domain_verify" content="%s">' % html.escape(cod) if cod else ''))
js = json.load(open('juegos.json', encoding='utf-8')); fechas = json.load(open('fechas.json')) if os.path.exists('fechas.json') else {}
for j in js:
    if j['id'] not in fechas and venta(j['id']): fechas[j['id']] = email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc))
json.dump(fechas, open('fechas.json', 'w'), indent=1); js = [j for j in js if j['id'] in fechas]; js.sort(key=lambda j: email.utils.parsedate_to_datetime(fechas[j['id']]), reverse=True)
nav = '<nav>' + ''.join('<a href="%s">%s</a>' % ('index.html' if i == 'es' else i + '.html', T[i][3]) for i in T) + '</nav>'
for i, (tit, boton, todos, _) in T.items():
    mios = [j for j in js if j['idioma'] == i]; casa = 'index.html' if i == 'es' else i + '.html'; items = ''
    escribe(casa, pagina(i, 'Jireh J&D: ' + tit, '<h1>Jireh J&amp;D: %s</h1>%s<div class="r">%s</div>' % (tit, nav, ''.join('<a href="%s.html"><img src="pines/%s.jpg" alt="%s"><span>%s · $%d</span></a>' % (j['id'], j['id'], html.escape(j['titulo'], True), html.escape(j['titulo']), j['precio']) for j in mios))))
    for j in mios:
        u, im, t, d = '%s/%s.html' % (SITIO, j['id']), '%s/pines/%s.jpg' % (SITIO, j['id']), html.escape(j['titulo'], True), html.escape(j['texto'], True)
        cab = '<meta name="description" content="%s"><meta property="og:type" content="product"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="product:price:amount" content="%d.00"><meta property="product:price:currency" content="USD">' % (d, t, d, u, im, j['precio'])
        escribe(j['id'] + '.html', pagina(i, j['titulo'], '<div class="f"><h1>%s</h1><img src="pines/%s.jpg" alt="%s"><p>%s</p><a class="b" href="%s/l/%s">%s · $%d</a><a href="%s">%s</a></div>' % (t, j['id'], t, d, TIENDA, j['id'], boton, j['precio'], casa, todos), cab))
        items += '<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description><enclosure url="%s" type="image/jpeg" length="%d"/></item>' % (t, u, u, fechas[j['id']], d, im, os.path.getsize('pines/%s.jpg' % j['id']))
    open('rss-%s.xml' % i, 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Jireh J&amp;D: %s</title><link>%s/%s</link><description>%s</description><language>%s</language>%s</channel></rss>' % (tit, SITIO, casa, tit, i, items))
print('En la página:', len(js), 'de 24 juegos')
