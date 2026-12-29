"""Arma la página pública y las listas (RSS) que lee Pinterest. Solo incluye los juegos que ya están a la venta en Gumroad.

Uso:  python3 construye.py            consulta Gumroad y arma todo
      python3 construye.py --todos    vista previa con los 24 juegos (no publicar)
"""
import datetime, email.utils, json, os, sys, urllib.request
from html import escape as e

TIENDA = 'https://jirehjyd.gumroad.com'
SITIO = os.environ.get('SITIO', 'https://jirehjyd.github.io')
FONDO = {'fiesta-familia': '#dcebf4', 'fiesta-ninos': '#fbeec6', 'fiesta-adultos': '#f8ecca', 'daniel': '#f4e5bf', 'dinos': '#d5e5da', 'jonas': '#cbdfea', 'selva': '#d5e5da', 'panes': '#cbdfea', 'castillo': '#dcdfee', 'geometria': '#dfece4', 'fracciones': '#fdf0e2', 'multiplicar': '#ece6f5', 'oveja': '#cbdfea', 'piratas': '#f4e5bf'}
T = {
    'es': dict(nombre='Español', titulo='Juegos de escape para imprimir', grande='Hay un premio escondido en la casa', sub='Los niños siguen las pistas, resuelven los acertijos y lo encuentran en equipo. Sin pantallas.', ver='Ver los juegos',
        datos=['De 7 a 10 años', '2 a 6 jugadores', '%d acertijos'], juegos='Elijan su aventura', paquete='Ver el paquete', abrir='Ver el juego', comprar='Comprar por $%d', como='Así se juega',
        pasos=[('Imprimir', 'Descargan el PDF y lo imprimen en casa, a color o en blanco y negro.'), ('Esconder', 'Una persona adulta esconde el premio y coloca las pistas. La guía dice dónde va cada una.'), ('Jugar', 'Cada acertijo da una letra. Con las seis se abre el candado y aparece el premio.')],
        dentro='Así se ve por dentro', tres='Las tres historias', trae='Qué trae', traen='Qué trae cada juego', lista=['Guía rápida para la persona adulta', 'Carta de la misión', 'Seis acertijos: mensaje en clave, laberinto, sopa de letras, números, pistas y mapa', 'Candado final y diploma', 'Soluciones y ayudas', 'Acertijos propios: no se repiten en los demás juegos'], biblia='Hoja para conversar en familia, con versículo y lectura bíblica',
        necesitan='Lo que necesitan', cosas=['Impresora: %d páginas tamaño carta', 'Impresora: %d páginas tamaño carta por juego', 'Lápices, borrador y un reloj', 'Un premio para esconder'], pago='El pago se hace en Gumroad y el PDF se descarga de inmediato. No se envía nada por correo.', otros='Más aventuras', hojas=['Portada', 'Laberinto', 'Pistas y lógica', 'Diploma'], todos='Todos los juegos'),
    'en': dict(nombre='English', titulo='Printable escape games for kids', grande='There is a prize hidden in the house', sub='Kids follow the clues, solve the puzzles and find it as a team. No screens.', ver='See the games',
        datos=['Ages 7 to 10', '2 to 6 players', '%d puzzles'], juegos='Pick your adventure', paquete='See the pack', abrir='See the game', comprar='Buy for $%d', como='How to play',
        pasos=[('Print', 'Download the PDF and print it at home, in color or black and white.'), ('Hide', 'A grown-up hides the prize and places the clues. The guide says where each one goes.'), ('Play', 'Each puzzle gives a letter. All six open the lock and lead to the prize.')],
        dentro='A look inside', tres='The three stories', trae='What is included', traen='What each game includes', lista=['Quick guide for the grown-up', 'Mission letter', 'Six puzzles: secret code, maze, word search, numbers, clues and map', 'Final lock and certificate', 'Solutions and hints', 'Its own puzzles, not repeated in any other game'], biblia='Family talk page with a Bible verse and a reading',
        necesitan='What you need', cosas=['A printer: %d letter-size pages', 'A printer: %d letter-size pages per game', 'Pencils, an eraser and a timer', 'A prize to hide'], pago='You pay on Gumroad and download the PDF right away. Nothing is shipped.', otros='More adventures', hojas=['Cover', 'Maze', 'Clues and logic', 'Certificate'], todos='All the games'),
    'pt': dict(nombre='Português', titulo='Jogos de escape para imprimir', grande='Há um prêmio escondido em casa', sub='As crianças seguem as pistas, resolvem os desafios e o encontram em equipe. Sem telas.', ver='Ver os jogos',
        datos=['De 7 a 10 anos', '2 a 6 jogadores', '%d desafios'], juegos='Escolham a sua aventura', paquete='Ver o pacote', abrir='Ver o jogo', comprar='Comprar por $%d', como='Como se joga',
        pasos=[('Imprimir', 'Baixem o PDF e imprimam em casa, em cores ou em preto e branco.'), ('Esconder', 'Uma pessoa adulta esconde o prêmio e coloca as pistas. O guia diz onde vai cada uma.'), ('Jogar', 'Cada desafio dá uma letra. Com as seis, o cadeado se abre e o prêmio aparece.')],
        dentro='Veja por dentro', tres='As três histórias', trae='O que vem', traen='O que vem em cada jogo', lista=['Guia rápido para a pessoa adulta', 'Carta da missão', 'Seis desafios: mensagem em código, labirinto, caça-palavras, números, pistas e mapa', 'Cadeado final e diploma', 'Soluções e dicas', 'Desafios próprios: não se repetem nos outros jogos'], biblia='Folha para conversar em família, com versículo e leitura bíblica',
        necesitan='Do que vocês precisam', cosas=['Impressora: %d páginas, em tamanho carta ou A4', 'Impressora: %d páginas por jogo, em tamanho carta ou A4', 'Lápis, borracha e um relógio', 'Um prêmio para esconder'], pago='O pagamento é feito no Gumroad e o PDF é baixado na hora. Nada é enviado pelo correio.', otros='Mais aventuras', hojas=['Capa', 'Labirinto', 'Pistas e lógica', 'Diploma'], todos='Todos os jogos'),
    'fr': dict(nombre='Français', titulo='Ateliers et jeux à imprimer', grande='Apprendre avec les mains', sub='Des activités à imprimer, à découper et à jouer en famille ou en classe. Sans écrans.', ver='Voir les activités',
        datos=['De 7 à 10 ans', '2 à 6 joueurs', '%d énigmes'], juegos='Choisissez votre activité', paquete='Voir le pack', abrir='Voir le jeu', comprar='Acheter pour %d\u00a0$', como='Comment jouer',
        pasos=[('Imprimer', 'Téléchargez le PDF et imprimez-le à la maison, en couleurs ou en noir et blanc.'), ('Cacher', 'Un adulte cache le cadeau et place les indices. Le guide dit où va chacun.'), ('Jouer', 'Chaque énigme donne une lettre. Les six ouvrent le cadenas et révèlent le cadeau.')],
        dentro='Un aperçu', tres='Les trois histoires', trae='Ce que vous recevez', traen='Ce que contient chaque jeu', lista=['Guide rapide pour l’adulte', 'Lettre de mission', 'Six énigmes\u00a0: message secret, labyrinthe, mots mêlés, nombres, indices et plan', 'Cadenas final et diplôme', 'Solutions et aides', 'Ses propres énigmes, jamais répétées dans un autre jeu'], biblia='Page pour discuter en famille, avec un verset et une lecture biblique',
        necesitan='Ce qu’il vous faut', cosas=['Une imprimante\u00a0: %d pages, au format lettre ou A4', 'Une imprimante\u00a0: %d pages par jeu, au format lettre ou A4', 'Des crayons, une gomme et un minuteur', 'Un cadeau à cacher'], pago='Le paiement se fait sur Gumroad et le PDF se télécharge tout de suite. Rien n’est envoyé par la poste.', otros='À découvrir aussi', hojas=['Couverture', 'Labyrinthe', 'Indices et logique', 'Diplôme'], todos='Voir tout')}

# La tienda por secciones. Para abrir una categoría nueva: agregarla aquí y poner "seccion" en juegos.json.
PORTADA = {
    'es': dict(titulo='Juegos y talleres para imprimir', grande='Imprimir, jugar y aprender', sub='Juegos y talleres en PDF para la casa o la clase. Se imprimen, se recortan y se comparten. Sin pantallas.', otros='También les puede gustar', todos='Ver toda la tienda',
        secciones={'fiesta': ('Año Nuevo', 'Bingo, retos y risas mientras llega la medianoche.'), 'escape': ('Juegos de escape', 'Un premio escondido, seis acertijos y un solo equipo.'), 'talleres': ('Talleres para aprender', 'Matemáticas para recortar, armar y jugar.'), 'escuela': ('Para la escuela', 'Proyectos de una semana, listos para repartir en la clase.'), 'ninos': ('Para jugar en casa', 'Aventuras de papel para una tarde entera.'), 'familia': ('Para toda la familia', 'Para jugar grandes y chicos en la misma mesa.'), 'cristianos': ('Para la iglesia', 'La Biblia, contada con las manos.'), 'adultos': ('Para adultos', 'Reuniones que nadie va a olvidar.')},
        compra='Cómo comprar', video='El paso a paso, en 50 segundos', compras=[('Elegir', 'Toquen el que les guste y miren cómo es por dentro.'), ('Pagar', 'El pago se hace en Gumroad, con tarjeta. El precio está en dólares.'), ('Descargar', 'El PDF queda listo de inmediato. No se envía nada por correo.')]),
    'en': dict(titulo='Printable games and workshops for kids', grande='Print, play and learn', sub='PDF games and workshops for home or class. Print them, cut them out and share the fun. No screens.', otros='You may also like', todos='See the whole shop',
        secciones={'fiesta': ('New Year’s Eve', 'Bingo, dares and laughs while you wait for midnight.'), 'escape': ('Escape games', 'One hidden prize, six puzzles and one team.'), 'talleres': ('Hands-on learning', 'Math to cut out, build and play.'), 'escuela': ('For the classroom', 'One-week projects, ready to hand out.'), 'ninos': ('To play at home', 'Paper adventures for a whole afternoon.'), 'familia': ('For the whole family', 'Big and little players at the same table.'), 'cristianos': ('For church', 'The Bible, told with your hands.'), 'adultos': ('For adults', 'Get-togethers no one will forget.')},
        compra='How to buy', video='Step by step, in 50 seconds', compras=[('Choose', 'Tap the one you like and take a look inside.'), ('Pay', 'You pay on Gumroad, by card. Prices are in US dollars.'), ('Download', 'The PDF is ready right away. Nothing is shipped.')]),
    'pt': dict(titulo='Jogos e oficinas para imprimir', grande='Imprimir, brincar e aprender', sub='Jogos e oficinas em PDF para a casa ou a sala de aula. É só imprimir, recortar e brincar juntos. Sem telas.', otros='Vocês também podem gostar', todos='Ver a loja toda',
        secciones={'fiesta': ('Ano-Novo', 'Bingo, desafios e risadas enquanto a meia-noite não chega.'), 'escape': ('Jogos de escape', 'Um prêmio escondido, seis desafios e uma só equipe.'), 'talleres': ('Oficinas para aprender', 'Matemática para recortar, montar e brincar.'), 'escuela': ('Para a escola', 'Projetos de uma semana, prontos para a turma.'), 'ninos': ('Para brincar em casa', 'Aventuras de papel para uma tarde inteira.'), 'familia': ('Para toda a família', 'Para grandes e pequenos na mesma mesa.'), 'cristianos': ('Para a igreja', 'A Bíblia, contada com as mãos.'), 'adultos': ('Para adultos', 'Encontros que ninguém vai esquecer.')},
        compra='Como comprar', video='O passo a passo, em 50 segundos', compras=[('Escolher', 'Toquem no que gostarem e vejam como é por dentro.'), ('Pagar', 'O pagamento é feito no Gumroad, com cartão. O preço está em dólares.'), ('Baixar', 'O PDF fica pronto na hora. Nada é enviado pelo correio.')]),
    'fr': dict(titulo='Jeux et ateliers à imprimer', grande='Imprimer, jouer et apprendre', sub='Des jeux et des ateliers en PDF, pour la maison ou la classe. On imprime, on découpe et on joue ensemble. Sans écrans.', otros='Vous aimerez aussi', todos='Voir toute la boutique',
        secciones={'fiesta': ('Nouvel An', 'Du bingo, des défis et des rires en attendant minuit.'), 'escape': ('Jeux d’évasion', 'Un cadeau caché, six énigmes et une seule équipe.'), 'talleres': ('Ateliers pour apprendre', 'Des maths à découper, à construire et à jouer.'), 'escuela': ('Pour la classe', 'Des projets d’une semaine, prêts à distribuer.'), 'ninos': ('Pour jouer à la maison', 'Des aventures en papier pour tout un après-midi.'), 'familia': ('Pour toute la famille', 'Petits et grands autour de la même table.'), 'cristianos': ('Pour l’église', 'La Bible, racontée avec les mains.'), 'adultos': ('Pour les adultes', 'Des soirées dont on se souviendra.')},
        compra='Comment acheter', video='Étape par étape, en 50 secondes', compras=[('Choisir', 'Touchez celui qui vous plaît et regardez l’intérieur.'), ('Payer', 'Le paiement se fait sur Gumroad, par carte. Le prix est en dollars.'), ('Télécharger', 'Le PDF est prêt tout de suite. Rien n’est envoyé par la poste.')])}
for _i, _d in PORTADA.items(): T[_i].update(_d)
import tiquicia as TQ
CSS_TICO = TQ.CSS
def seccion(j): return j.get('seccion') or ('talleres' if 'hojas' in j else 'escape')

CSS = '''
:root{color-scheme:light;--t:#14314a;--o:#e3bd62;--od:#80590f;--m:clamp(20px,5vw,64px)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:Arial,Helvetica,sans-serif;color:var(--t);background:#fff;font-size:18px;line-height:1.5}
img{display:block;max-width:100%;height:auto}a{color:inherit}h1,h2,h3,p,ul{margin:0}h1,h2,h3{line-height:1.08;text-wrap:balance}
h1{font-size:clamp(38px,6.4vw,80px);letter-spacing:-.03em}h2{font-size:clamp(30px,4.2vw,50px);letter-spacing:-.025em}h3{font-size:clamp(22px,2.4vw,28px);letter-spacing:-.01em}
a:focus-visible{outline:4px solid var(--t);outline-offset:3px}
.an{max-width:1240px;margin:auto;padding-inline:var(--m)}
.cab{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:4px 20px;padding-block:18px 12px}
.cab b a{font-size:26px;letter-spacing:-.02em;text-decoration:none;display:flex;align-items:center;gap:12px}.cab nav{display:flex;gap:4px;margin-inline:-10px}.cab nav a{padding:10px;font-size:16px;text-decoration:none;display:flex;align-items:center;gap:8px}.cab nav span{text-decoration:underline;text-underline-offset:4px}.cab nav svg{border-radius:3px;box-shadow:0 0 0 1px #14314a33;flex:none}.cab nav a[aria-current] span{font-weight:bold;text-decoration:none}
.b{display:inline-block;background:var(--o);color:var(--t);font-weight:bold;font-size:20px;line-height:1.2;text-align:center;text-decoration:none;padding:18px 32px;border-radius:99px;transition:transform .15s,background .15s}
@media(hover:hover){.b:hover{background:#d3a840;transform:translateY(-2px)}.j:hover .esc img{transform:translateY(-6px) rotate(-2deg)}}
.hero{position:relative;isolation:isolate;overflow:hidden;background:linear-gradient(#d3e2eb,#eef4f7 70%);padding-bottom:clamp(20px,5vw,72px)}.hero::before{content:"";position:absolute;inset:0;z-index:-1;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 400'%3E%3Cdefs%3E%3ClinearGradient id='a' x2='0' y2='1'%3E%3Cstop stop-color='%239dbccd'/%3E%3Cstop offset='1' stop-color='%239dbccd' stop-opacity='0'/%3E%3C/linearGradient%3E%3ClinearGradient id='b' x2='0' y2='1'%3E%3Cstop stop-color='%238fb3c6'/%3E%3Cstop offset='1' stop-color='%238fb3c6' stop-opacity='0'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cg%3E%3Cpath d='M0 0C130 6 200 70 250 160 290 234 330 320 400 400H0z' fill='url(%23a)'/%3E%3Cpath d='M0 130C80 134 130 180 170 250 200 306 230 356 280 400H0z' fill='url(%23b)'/%3E%3C/g%3E%3C/svg%3E") left top/min(62vw,620px) auto no-repeat,url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 400'%3E%3Cdefs%3E%3ClinearGradient id='a' x2='0' y2='1'%3E%3Cstop stop-color='%239dbccd'/%3E%3Cstop offset='1' stop-color='%239dbccd' stop-opacity='0'/%3E%3C/linearGradient%3E%3ClinearGradient id='b' x2='0' y2='1'%3E%3Cstop stop-color='%238fb3c6'/%3E%3Cstop offset='1' stop-color='%238fb3c6' stop-opacity='0'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cg transform='matrix(-1 0 0 1 400 0)'%3E%3Cpath d='M0 0C130 6 200 70 250 160 290 234 330 320 400 400H0z' fill='url(%23a)'/%3E%3Cpath d='M0 130C80 134 130 180 170 250 200 306 230 356 280 400H0z' fill='url(%23b)'/%3E%3C/g%3E%3C/svg%3E") right top/min(62vw,620px) auto no-repeat}.hero::after{content:"";position:absolute;inset:auto 0 -1px;height:clamp(28px,5.4vw,84px);background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 90' preserveAspectRatio='none'%3E%3Cpath d='M0 46Q360 -26 720 40T1440 28V90H0z' fill='%23fff'/%3E%3C/svg%3E") center/100% 100% no-repeat}.hero .gr::before{content:"";position:absolute;width:34%;aspect-ratio:1;border-radius:50%;background:var(--o);right:4%;top:-2%}
.hero .an.g{display:grid;gap:20px;padding-block:8px 48px;align-items:center}
.hero p{font-size:clamp(18px,1.8vw,22px);max-width:34em;margin-top:18px}.hero .b{margin-top:26px}
.da{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:6px 22px;margin-top:20px;font-weight:bold}
.gr{position:relative;aspect-ratio:1/.86;width:100%;max-width:620px;margin:auto}.gr img{position:absolute;width:58%}
.gr img:nth-child(1){width:66%;left:17%;top:0;z-index:2}.gr img:nth-child(2){left:-3%;bottom:0;width:50%;z-index:3}.gr img:nth-child(3){right:-3%;bottom:0;width:50%;z-index:3}
.gr.u{aspect-ratio:1}.gr.u img{width:100%;left:0}
@keyframes flota{50%{transform:translateY(-10px)}}@media(prefers-reduced-motion:no-preference){.hero .gr img{animation:flota 6s ease-in-out infinite}.hero .gr img:nth-child(2){animation-delay:-2s}.hero .gr img:nth-child(3){animation-delay:-4s}}
section{padding-block:clamp(52px,7vw,96px)}section h2{margin-bottom:clamp(24px,3.4vw,44px)}
.r{display:grid;gap:44px 28px;grid-template-columns:1fr}
.j{text-decoration:none;display:flex;flex-direction:column}.esc{background:var(--c);border-radius:28px;padding:22px;overflow:hidden}.esc .gr{max-width:440px}.esc img{transition:transform .25s}
.j h3{margin-top:18px}.j p{margin-top:8px}.j .pr{margin-top:14px;font-weight:bold;font-size:20px;display:flex;gap:16px;align-items:baseline}.pr u{color:var(--od);text-underline-offset:5px;text-decoration-thickness:2px}
.como{background:#eef4f7}.pa{display:grid;gap:40px 32px}.pa .h{height:250px;overflow:hidden;margin-bottom:20px;-webkit-mask:linear-gradient(#000 78%,transparent);mask:linear-gradient(#000 78%,transparent);padding:12px 24px 0}.pa .h img{width:min(100%,280px);margin:auto;transform:rotate(-3deg)}.pa>div:nth-child(2) .h img{transform:rotate(2deg)}.pa p{margin-top:8px}
.hoja{border-radius:8px;box-shadow:0 2px 4px #14314a22,0 12px 28px #14314a22}
.ga{display:flex;gap:20px;overflow-x:auto;scroll-snap-type:x mandatory;margin-inline:calc(var(--m)*-1);padding:6px var(--m) 34px;scroll-padding:var(--m)}.ga figure{margin:0;flex:0 0 min(72%,300px);scroll-snap-align:start}.ga figcaption{margin-top:14px;font-weight:bold;text-align:center}
.hi{display:grid;gap:36px 28px}.hi div{display:grid;grid-template-columns:112px 1fr;gap:4px 18px;align-items:center}.hi img{grid-row:1/4}.so{grid-column:2;justify-self:start;display:inline-block;margin-top:10px;padding:10px 20px;border-radius:99px;box-shadow:inset 0 0 0 2px var(--t);font-weight:bold;font-size:17px;text-decoration:none;background:#fff}.hi h3{align-self:end}.hi p{align-self:start}
.li{display:grid;gap:44px 64px}.li h2{font-size:clamp(26px,3vw,36px);margin-bottom:18px}.li ul{padding-left:1.2em}.li li{margin-bottom:10px;padding-left:4px}.li li::marker{color:var(--od)}
.fin{background:#e8eff4;text-align:center}.fin h2{margin-bottom:24px}.fin p{max-width:36em;margin:22px auto 0}.nota{font-size:16px;margin-top:28px;max-width:46em}
footer{position:relative;margin-top:calc(-1*clamp(36px,6vw,90px));color:#fbf6ea;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 90' preserveAspectRatio='none'%3E%3Cpath d='M0 46Q360 -26 720 40T1440 28V90H0z' fill='%2314314a'/%3E%3C/svg%3E") top/100% clamp(36px,6vw,90px) no-repeat,linear-gradient(#14314a,#14314a) 0 clamp(35px,5.9vw,89px)/100% 100% no-repeat}main>section:last-child{padding-bottom:calc(clamp(52px,7vw,96px) + clamp(36px,6vw,90px))}footer .an{padding-block:calc(clamp(36px,6vw,90px) + 20px) 32px;font-size:16px;display:flex;align-items:center;flex-wrap:wrap;gap:8px 24px;justify-content:space-between}
.barra{display:none}@media(max-width:699px){.fi footer{padding-bottom:0}}
@media(max-width:699px){.cab{padding-block:16px 4px}.cab b img{width:104px}.cab{flex-wrap:nowrap}.cab nav{display:grid;grid-template-columns:auto auto;gap:0 4px;margin-inline:0 -7px}.cab nav a{padding:9px 7px;font-size:15px;gap:7px}.fi .hero .gr{max-width:290px!important}.fi .hero .gr{max-width:330px;order:-1}.fi .hero .an.g{padding-bottom:36px}.fi .hero .b{display:none}.barra{display:block;position:sticky;bottom:0;z-index:9;background:#fff;padding:12px var(--m) calc(12px + env(safe-area-inset-bottom));box-shadow:0 -4px 20px #14314a22}.barra .b{display:block;padding:16px}}
@media(min-width:700px){.hero .an.g{grid-template-columns:1.05fr 1fr;gap:36px;padding-block:24px 64px}.r{grid-template-columns:1fr 1fr}.pa,.hi{grid-template-columns:repeat(3,1fr)}.hi div{display:block}.hi img{width:100%;max-width:240px;margin-bottom:16px}.hi p{margin-top:6px}.li{grid-template-columns:1.4fr 1fr}.ga{display:grid;grid-template-columns:repeat(4,1fr);overflow:visible}}
.lema{font-size:clamp(18px,1.8vw,22px);margin-top:12px}.cat h2{margin:0}.cat .r{margin-top:clamp(24px,3.4vw,44px)}.cat .r+.r{margin-top:44px}.r.n2 .esc .gr{max-width:330px}.tono{background:#eef4f7}
.ir{display:flex;flex-wrap:wrap;gap:12px}.hero .ir{margin-top:26px}.hero .ir .b{margin-top:0}.b.l{background:#ffffffb3;box-shadow:inset 0 0 0 2px var(--t)}
.ps{list-style:none;padding:0;display:grid;gap:20px 32px;margin-top:40px;counter-reset:p}.ps li{counter-increment:p;display:grid;grid-template-columns:44px 1fr;gap:2px 16px;align-content:start}.ps li::before{content:counter(p);grid-row:1/3;width:44px;height:44px;border-radius:50%;background:var(--t);color:#fff;font-weight:bold;font-size:20px;display:grid;place-items:center}.ps b{font-size:20px;line-height:1.3;align-self:end}.ps span{grid-column:2}
.juego{background:#eef4f7;border-radius:28px;padding:clamp(24px,4vw,44px);margin-top:44px}.juego .ps{margin-top:24px}
.cv{display:grid;gap:36px 64px;align-items:center}.cv .ps{margin-top:28px;gap:26px}.cv figure{margin:0;text-align:center}.cv video{display:block;width:min(100%,290px);height:auto;aspect-ratio:9/16;margin:auto;border-radius:28px;background:#e4eef3;box-shadow:0 12px 32px #14314a2e}.cv figcaption{margin-top:16px;font-weight:bold}
@media(hover:hover){.b.l:hover{background:#fff}}
@media(max-width:699px){.r.dos{grid-template-columns:1fr 1fr;gap:28px 14px}.dos .esc{padding:12px;border-radius:20px}.dos h3{font-size:18px;margin-top:12px}.dos p{display:none}.dos .pr{font-size:16px;margin-top:8px;gap:8px;flex-wrap:wrap}.dos .j:only-child{grid-column:1/-1}.dos .j:nth-child(odd):last-child:not(:only-child){grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;column-gap:14px;grid-template-rows:1fr auto auto 1fr}.dos .j:nth-child(odd):last-child:not(:only-child) .esc{grid-row:1/5}.dos .j:nth-child(odd):last-child:not(:only-child) h3{grid-row:2;margin:0}.dos .j:nth-child(odd):last-child:not(:only-child) .pr{grid-row:3}.ir .b{font-size:18px;padding:16px 24px}}
@media(min-width:700px){.ps{grid-template-columns:repeat(3,1fr)}.cv{grid-template-columns:1.2fr 1fr}.cv .ps{grid-template-columns:1fr}.r .j:only-child{grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;column-gap:40px;grid-template-rows:1fr auto auto 1fr}.j:only-child .esc{grid-row:1/5}.j:only-child h3{align-self:end;font-size:clamp(26px,3.4vw,42px)}}
@media(min-width:700px){.r.n3{grid-template-columns:repeat(3,1fr)}.r.n3 .esc,.r.n4 .esc{padding:16px;display:grid;align-items:center;aspect-ratio:1}}@media(min-width:900px){.r.n4{grid-template-columns:repeat(4,1fr)}}
.cab{flex-wrap:nowrap!important;padding-block:clamp(24px,3vw,36px) 0;position:relative;z-index:20}.cab>b img,.pan .s img{width:112px}.hero>.an.g{padding-top:clamp(52px,6vw,84px)}
.ab{display:flex;align-items:center;gap:12px;background:#fff;font-weight:bold;font-size:17px;height:52px;padding:0 24px;border-radius:99px;box-shadow:0 6px 20px #14314a1a;text-decoration:none;white-space:nowrap;cursor:pointer}.ab i{width:20px;height:14px;border-block:3px solid var(--t);flex:none;position:relative}.ab i::after{content:"";position:absolute;inset:2.5px 0 auto;border-top:3px solid var(--t)}
.ab.x{box-shadow:none;background:#eef4f7}.ab.x i{border:0;height:20px;background:linear-gradient(45deg,transparent 43%,var(--t) 43% 57%,transparent 57%),linear-gradient(-45deg,transparent 43%,var(--t) 43% 57%,transparent 57%)}.ab.x i::after{display:none}
.cab .id{display:flex;gap:4px;margin:0;background:#ffffff8c;border-radius:99px;padding:5px}.cab .id a{display:flex;align-items:center;justify-content:center;gap:10px;height:42px;padding:0 16px;border-radius:99px;font-size:16px;text-decoration:none}.cab .id a[aria-current]{background:#fff;font-weight:bold;box-shadow:0 3px 10px #14314a1f}.cab .id span{text-decoration:none!important}.cab .id b{display:none}.cab .id svg{border-radius:3px;box-shadow:0 0 0 1px #14314a33;flex:none}
@media(max-width:899px){.cab{flex-wrap:wrap!important;row-gap:22px}.cab .id{order:3;flex:1 0 100%}.cab .id a{flex:1;padding:0;height:44px;font-size:17px}.cab .id span{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.cab .id b{display:inline;font-weight:inherit}.hero>.an.g{padding-top:44px}}
.pan{position:fixed;inset:0;z-index:60;background:#fff;padding:clamp(24px,3vw,36px) var(--m) 40px;overflow:hidden auto;visibility:hidden;opacity:0}.pan:target{visibility:visible;opacity:1}html:has(.pan:target){overflow:hidden}.pan .s{display:flex;justify-content:space-between;align-items:center}
.pan .g{display:flex;flex-direction:column;max-width:760px;margin:clamp(28px,6vh,60px) auto 0}.pan .g a{display:flex;justify-content:space-between;align-items:center;font-size:clamp(23px,2.6vw,32px);font-weight:bold;letter-spacing:-.02em;text-decoration:none;padding:clamp(20px,2.7vh,28px) 6px;line-height:1.15;border-bottom:1.5px solid #d5e1e8}.pan .g a::after{content:"";width:11px;height:11px;border:solid #7f9fb2;border-width:3px 3px 0 0;transform:rotate(45deg);margin-right:6px;flex:none}.pan .g a:hover{background:#eef4f7}
@media(prefers-reduced-motion:no-preference){.pan{transition:opacity .2s}}
.hero .ir .l:nth-child(n+3){display:none}.una .hero .gr img{width:92%;left:4%;top:auto;bottom:0}.una .hero .gr img+img{display:none}.una .hero .gr::before{opacity:.55}
@media(max-width:699px){.hero .ir .l{display:none}.hero .ir{margin-top:32px}.hero .da{margin-top:26px}.hero>.an.g{row-gap:44px}.hero h1+p{margin-top:20px}}
'''

# Banderas: Costa Rica, Estados Unidos y Brasil. Dibujadas aquí porque las de emoji no se ven en Windows.
BANDERA = {
    'es': '<path fill="#002b7f" d="M0 0h30v20H0z"/><path fill="#fff" d="M0 3.33h30v13.34H0z"/><path fill="#ce1126" d="M0 6.67h30v6.66H0z"/>',
    'en': '<path fill="#fff" d="M0 0h30v20H0z"/><path stroke="#b22234" stroke-width="1.54" d="M0 .77h30M0 3.85h30M0 6.92h30M0 10h30M0 13.08h30M0 16.15h30M0 19.23h30"/><path fill="#3c3b6e" d="M0 0h13v10.77H0z"/><g fill="#fff">' + ''.join('<circle cx="%.1f" cy="%.1f" r=".62"/>' % (1.7 + x * 2.4 + (y % 2) * 1.2, 1.5 + y * 1.95) for y in range(5) for x in range(5 - y % 2)) + '</g>',
    'pt': '<path fill="#009c3b" d="M0 0h30v20H0z"/><path fill="#ffdf00" d="M15 2.2 27.3 10 15 17.8 2.7 10z"/><circle cx="15" cy="10" r="4.4" fill="#002776"/><path d="M10.9 9.1q4.6-.7 8.2 2.6" fill="none" stroke="#fff" stroke-width=".9"/>',
    'fr': '<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#0055a4" d="M0 0h10v20H0z"/><path fill="#ef4135" d="M20 0h10v20H20z"/>'}
def bandera(i): return '<svg viewBox="0 0 30 20" width="27" height="18" aria-hidden="true">%s</svg>' % BANDERA[i]


def venta(i):
    try:
        with urllib.request.urlopen(urllib.request.Request('%s/l/%s' % (TIENDA, i), headers={'User-Agent': 'Mozilla/5.0'}), timeout=40) as r: return r.status == 200
    except OSError as x: print('Todavía no:', i, x); return False

def casa(i): return 'index.html' if i == 'es' else i + '.html'
def color(j): return FONDO.get(j['arte'][0], '#cbdfea')
def dibujo(j, pronto=False): return '<div class="gr%s">%s</div>' % ('' if len(j['arte']) > 1 else ' u', ''.join('<img src="arte/%s.webp" alt="" width="824" height="824"%s>' % (a, '' if pronto else ' loading="lazy"') for a in j['arte']))
def datos(j, t): return '<ul class="da">%s</ul>' % ''.join('<li>%s</li>' % x for x in j.get('datos') or (t['datos'][0], t['datos'][1], t['datos'][2] % (6 * max(1, len(j['juegos'])))))
def lista(x): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(i) for i in x)
def hoja(j, n, alt): return '<img class="hoja" src="hojas/%s-%d.webp?v=4" alt="%s" width="673" height="871" loading="lazy">' % (j['id'], n, e(alt, True))

SUELTOS = json.load(open('sueltos.json')) if os.path.exists('sueltos.json') else {}; HAY = set()   # juegos de los paquetes que también se venden solos
SOLO = {'es': 'Solo este: $3', 'en': 'Just this one: $3', 'pt': 'Só este: $3', 'fr': 'Seulement celui-ci\u00a0: 3\u00a0$'}
def suelto(i, a):
    k = SUELTOS.get(i, {}).get(a); return '<a class="so" href="%s/l/%s">%s</a>' % (TIENDA, k, SOLO[i]) if k in HAY else ''
def tarjeta(j, t):
    paq = len(j['juegos']) > 0; frase = j['sub'] if paq or 'hojas' in j else j['texto']
    return '<a class="j %s" href="%s.html" style="--c:%s"><div class="esc">%s</div><h3>%s</h3><p>%s</p><span class="pr">%s <u>%s</u></span></a>' % ('p' if paq else 's', j['id'], color(j), dibujo(j), e(j['corto']), e(frase), '%d\u00a0$' % j['precio'] if j['idioma'] == 'fr' else '$%d' % j['precio'], j.get('abrir') or t['paquete' if paq else 'abrir'])

MENU = {'es': ('Menú', 'Cómo comprar', 'Cerrar'), 'en': ('Menu', 'How to buy', 'Close'), 'pt': ('Menu', 'Como comprar', 'Fechar'), 'fr': ('Menu', 'Comment acheter', 'Fermer')}; SECC = {}   # las secciones que tienen algo a la venta, por idioma
LOGO_ = '<b><a href="%s"><img src="logo.svg?v=12" alt="Jireh J&amp;D" width="119" height="66"></a></b>'
def menu(i, aqui=''):
    """se abre con :target, sin programas; al elegir una sección de la misma página se cierra solo. Tiquicia es una opción igual a las demás"""
    a = [('%s#%s' % (casa(i), k), n) for k, n in SECC.get(i, [])] + [(TQ.RUTA[i], 'Tiquicia'), (casa(i) + '#compra', MENU[i][1])]
    x = ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == TQ.RUTA[i] and aqui == 'tq' else '', e(n)) for u, n in a)
    return '<a class="ab" href="#menu"><i></i><span>%s</span></a><div class="pan" id="menu" role="navigation" aria-label="%s"><div class="s">%s<a class="ab x" href="#inicio"><i></i>%s</a></div><div class="g">%s</div></div>' % (MENU[i][0], MENU[i][0], LOGO_ % casa(i), MENU[i][2], x)
def cabecera(i, enlaces, aqui=''):
    lista = ''.join('<a href="%s" lang="%s"%s>%s<span>%s</span><b aria-hidden="true">%s</b></a>' % (enlaces[k], k, ' aria-current="page"' if k == i else '', bandera(k), T[k]['nombre'], k.title()) for k in T)
    return '<header class="an cab" id="inicio">%s<nav class="id">%s</nav>%s</header>' % (LOGO_ % casa(i), lista, menu(i, aqui))
def escribe(ruta, i, tit, desc, imagen, cuerpo, clase='', extra=''):
    cod = open('pinterest.txt').read().strip() if os.path.exists('pinterest.txt') else ''
    m = '<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src \'self\' data:; media-src \'self\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><meta name="referrer" content="strict-origin-when-cross-origin"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>%s</title>' % e(tit)
    if cod: m += '<meta name="p:domain_verify" content="%s">' % e(cod, True)
    m += '<meta name="description" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:image" content="%s"><meta property="og:url" content="%s/%s"><meta name="theme-color" content="#d3e2eb">' % (e(desc, True), e(tit, True), e(desc, True), imagen, SITIO, ruta)
    m += '<link rel="icon" href="icono.svg?v=5" type="image/svg+xml"><link rel="apple-touch-icon" href="icono.png?v=5">' + extra
    open(ruta, 'w', encoding='utf-8').write('<!DOCTYPE html><html lang="%s"><head>%s<style>%s</style></head><body class="%s">%s</body></html>' % (i, m, CSS + (CSS_TICO if clase == 'tq' else ''), clase, cuerpo))

def rejilla(js, t):
    """Los paquetes van en grande y los demás en filas de tres (o de cuatro si son cuatro)."""
    paq = [j for j in js if j['juegos']]; otros = [j for j in js if not j['juegos']]; c = ''
    for x, k in ((paq, ''), (otros, ' dos' + {1: '', 2: ' n2', 4: ' n4'}.get(len(otros), ' n3'))):
        if x: c += '<div class="r%s">%s</div>' % (k, ''.join(tarjeta(j, t) for j in x))
    return c

def pasos_(x): return '<ol class="ps">%s</ol>' % ''.join('<li><b>%s</b><span>%s</span></li>' % (e(a), e(b)) for a, b in x)

def temporada():
    """la sección de Año Nuevo va de primera del 1 de diciembre al 2 de enero; el resto del año, de última"""
    h = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=6)).date(); return h.month == 12 or (h.month, h.day) <= (1, 2)
PUBLICO = {'es': 'Para niños, familias y adultos', 'en': 'For kids, families and adults', 'pt': 'Para crianças, famílias e adultos', 'fr': 'Pour les enfants, les familles et les adultes'}
def principal(i, t, mios):
    ticos = [j for j in mios if seccion(j) == 'tiquicia']   # tiene su propia página, con paisaje
    escribe(TQ.RUTA[i], i, 'Tiquicia · Jireh J&D', TQ.X[i]['sub'], SITIO + '/tiquicia.jpg', TQ.pagina(i, cabecera(i, TQ.RUTA, 'tq'), lambda js: ''.join(tarjeta(j, t) for j in js), casa(i), t['pago'], [(bool(j.get('taller')), j) for j in ticos]), 'tq')
    hay = [(k, n, d, [j for j in mios if seccion(j) == k]) for k, (n, d) in t['secciones'].items()]; hay = [x for x in hay if x[3]]; fiesta = any(x[0] == 'fiesta' for x in hay)
    if not temporada(): hay.sort(key=lambda x: x[0] == 'fiesta')
    arte = [a for k, a in (('escape', 'piratas'), ('escape', 'oveja'), ('talleres', 'geometria'), ('talleres', 'fracciones')) if any(a in j['arte'] for j in mios)]; hero = {'arte': ['piratas', 'oveja', 'geometria'] if len(hay) > 1 else (arte * 3)[:3], 'juegos': [1]}
    if fiesta and temporada(): hero['arte'] = ['fiesta-familia', 'fiesta-ninos', 'fiesta-adultos']
    if len(set(hero['arte'])) < 3: hero['arte'] = hero['arte'][:1]
    ir = ''.join('<a class="b%s" href="#%s">%s</a>' % ('' if n == 0 else ' l', x[0], e(x[1])) for n, x in enumerate(hay))
    c = '<div class="hero">%s<div class="an g"><div><h1>%s</h1><p>%s</p><div class="ir">%s</div><ul class="da"><li>%s</li></ul></div>%s</div></div><main>' % (cabecera(i, {k: casa(k) for k in T}), t['grande'], t['sub'], ir, PUBLICO[i] if fiesta else t['datos'][0], dibujo(hero, True))
    for n, (k, nom, lema, js) in enumerate(hay):
        extra = '<div class="juego"><h3>%s</h3>%s</div>' % (t['como'], pasos_(t['pasos'])) if k == 'escape' else ''
        c += '<section id="%s" class="cat%s"><div class="an"><h2>%s</h2><p class="lema">%s</p>%s%s</div></section>' % (k, ' tono' if n % 2 else '', nom, lema, rejilla(js, t), extra)
    c += '<section id="compra"%s><div class="an cv"><div><h2>%s</h2>%s</div><figure><video controls playsinline preload="none" poster="instagram/como-comprar-%s.jpg" width="1080" height="1920"><source src="instagram/como-comprar-%s.mp4" type="video/mp4"></video><figcaption>%s</figcaption></figure></div></section>' % (' class="tono"' if len(hay) % 2 else '', t['compra'], pasos_(t['compras']), i, i, t['video'])
    c += '</main><footer><div class="an"><img src="logo-color.svg?v=6" alt="Jireh J&amp;D" width="151" height="84"><span>%s</span></div></footer>' % t['pago']
    escribe(casa(i), i, 'Jireh J&D: ' + t['titulo'], t['sub'], '%s/pines/%s.jpg' % (SITIO, mios[0]['id']) if mios else '', c, 'una' if fiesta else '')

def ficha(j, i, t, mios, hermanas):
    paq = bool(j['juegos']); boton = '<a class="b" href="%s/l/%s">%s</a>' % (TIENDA, j['id'], t['comprar'] % j['precio'])
    c = '<div class="hero">%s<div class="an g"><div><h1>%s</h1><p>%s</p>%s%s</div>%s</div></div><main>' % (cabecera(i, hermanas), e(j['corto']), e(j['texto']), boton, datos(j, t), dibujo(j, True))
    c += '<section class="an"><h2>%s</h2><div class="ga">%s</div></section>' % (t['dentro'], ''.join('<figure>%s<figcaption>%s</figcaption></figure>' % (hoja(j, n + 1, x), x) for n, x in enumerate(j.get('hojas') or j.get('rotulos') or t['hojas'])))
    if paq: c += '<section class="como"><div class="an"><h2>%s</h2><div class="hi">%s</div></div></section>' % (t['tres'], ''.join('<div><img src="arte/%s.webp" alt="" width="824" height="824" loading="lazy"><h3>%s</h3><p>%s</p>%s</div>' % (a, e(b), e(d[0].upper() + d[1:]), suelto(i, a)) for a, b, d in j['juegos']))
    c += '<section class="an"><div class="li"><div><h2>%s</h2>%s</div><div><h2>%s</h2>%s</div></div>%s</section>' % (t['traen' if paq else 'trae'], lista(j.get('lista') or t['lista'] + ([t['biblia']] if j['cristiano'] else [])), t['necesitan'], lista(j.get('cosas') or [t['cosas'][1 if paq else 0] % j['paginas']] + t['cosas'][2:]), '<p class="nota">%s</p>' % e(j['nota']) if j['nota'] else '')
    c += '<section class="fin"><div class="an"><h2>%s</h2>%s<p>%s</p></div></section>' % (e(j['corto']), boton, t['pago'])
    otros = sorted([x for x in mios if x is not j], key=lambda x: (seccion(x) != seccion(j), not x['juegos']))[:4 if len(mios) > 4 else 2]
    if otros: c += '<section class="an"><h2>%s</h2><div class="r dos n%d">%s</div></section>' % (t['otros'], len(otros), ''.join(tarjeta(x, t) for x in otros))
    c += '</main><footer><div class="an"><img src="logo-color.svg?v=6" alt="Jireh J&amp;D" width="151" height="84"><a href="%s">%s</a></div></footer><div class="barra">%s</div>' % (casa(i), t['todos'], boton)
    extra = '<meta property="og:type" content="product"><meta property="product:price:amount" content="%d.00"><meta property="product:price:currency" content="USD">' % j['precio']
    escribe(j['id'] + '.html', i, j['titulo'], j['texto'], '%s/pines/%s.jpg' % (SITIO, j['id']), c, 'fi', extra)

PAUSA = ()   # idiomas que no reciben anuncios (por ejemplo ('pt',) para pausar portugués)
LINEA = {   # clave: título y texto del anuncio en cada idioma
 'invita': {'es': ('Hay un premio escondido en la casa', 'Juegos de escape para imprimir: los niños siguen las pistas, resuelven los acertijos y encuentran el premio en equipo. Sin pantallas.'), 'en': ('There is a prize hidden in the house', 'Printable escape games for kids: they follow the clues, solve the puzzles and find the prize as a team. No screens.'), 'pt': ('Há um prêmio escondido em casa', 'Jogos de escape para imprimir: as crianças seguem as pistas, resolvem os desafios e encontram o prêmio em equipe. Sem telas.'), 'fr': ('Un cadeau est caché dans la maison', 'Des jeux d’évasion à imprimer\u00a0: les enfants suivent les indices, résolvent les énigmes et trouvent le cadeau en équipe. Sans écrans.')},
 'como': {'es': ('Cómo se juega un juego de escape en casa', 'Imprimen el PDF, una persona adulta esconde el premio y los niños resuelven seis acertijos para encontrarlo. Cada juego trae acertijos distintos.'), 'en': ('How to play an escape game at home', 'Print the PDF, a grown-up hides the prize and the kids solve six puzzles to find it. Every game has different puzzles.'), 'pt': ('Como jogar um jogo de escape em casa', 'Imprimam o PDF, uma pessoa adulta esconde o prêmio e as crianças resolvem seis desafios para encontrá-lo. Cada jogo traz desafios diferentes.'), 'fr': ('Comment jouer à un jeu d’évasion à la maison', 'Imprimez le PDF, un adulte cache le cadeau et les enfants résolvent six énigmes pour le trouver. Chaque jeu a des énigmes différentes.')},
 'necesitan': {'es': ('Qué se necesita para un juego de escape en casa', 'Una impresora, lápices y borrador, un reloj y un premio para esconder.'), 'en': ('What you need for an escape game at home', 'A printer, pencils and an eraser, a timer and a prize to hide.'), 'pt': ('O que é preciso para um jogo de escape em casa', 'Uma impressora, lápis e borracha, um relógio e um prêmio para esconder.'), 'fr': ('Ce qu’il faut pour un jeu d’évasion à la maison', 'Une imprimante, des crayons et une gomme, un minuteur et un cadeau à cacher.')},
 'cuando': {'es': ('Juegos para cumpleaños, tardes de lluvia y vacaciones', 'Una actividad para imprimir y jugar en cumpleaños, tardes de lluvia, vacaciones o la escuela dominical.'), 'en': ('Games for birthdays, rainy days and vacations', 'An activity to print and play at birthdays, on rainy days, on vacation or in Sunday school.'), 'pt': ('Jogos para aniversários, tardes de chuva e férias', 'Uma atividade para imprimir e jogar em aniversários, tardes de chuva, férias ou na escola dominical.'), 'fr': ('Des jeux pour les anniversaires, les jours de pluie et les vacances', 'Une activité à imprimer pour les anniversaires, les jours de pluie, les vacances ou l’école du dimanche.')},
 'laberinto': {'es': ('¿Se animan con este laberinto?', 'Una muestra de los acertijos del paquete. Cada paquete trae los suyos, sin repetir.'), 'en': ('Can you solve this maze?', 'A peek at the puzzles in the pack. Every pack has its own, never repeated.'), 'pt': ('Topam este labirinto?', 'Uma amostra dos desafios do pacote. Cada pacote traz os seus, sem repetir.'), 'fr': ('Relevez-vous le défi de ce labyrinthe\u00a0?', 'Un aperçu des énigmes du pack. Chaque pack a les siennes, sans répétition.')},
 'pistas': {'es': ('¿Quién escuchó a la oveja?', 'Una muestra de los acertijos de pistas y lógica que trae el paquete.'), 'en': ('Who heard the sheep?', 'A peek at the clue and logic puzzles in the pack.'), 'pt': ('Quem ouviu a ovelha?', 'Uma amostra dos desafios de pistas e lógica do pacote.'), 'fr': ('Qui a entendu la brebis\u00a0?', 'Un aperçu des énigmes d’indices et de logique du pack. Chaque pack a les siennes, sans répétition.')},
 'diploma': {'es': ('Un diploma para celebrar al final del juego', 'Cada juego termina con un diploma para imprimir.'), 'en': ('A certificate to celebrate at the end of the game', 'Every game ends with a printable certificate.'), 'pt': ('Um diploma para celebrar no final do jogo', 'Cada jogo termina com um diploma para imprimir.'), 'fr': ('Un diplôme pour célébrer la fin du jeu', 'Chaque jeu se termine par un diplôme à imprimer.')}}

def anuncios(i, mios):
    """Lista de anuncios de un idioma en orden de salida: (clave, título, texto, enlace)."""
    may = lambda x: x[0].upper() + x[1:]; paq = {j['cristiano']: j for j in mios if j['juegos']}
    def general(k): n, d = LINEA[k][i]; return ('info-%s-%s' % (i, k), n, d, '%s/%s?ver=%s' % (SITIO, casa(i), k))
    def ficha_(j, k=''):
        c = j['id'] + ('--' + k if k else ''); u = '%s/%s.html?ver=%s' % (SITIO, j['id'], k or 'juego')
        if not k: return (c, j['titulo'], j['texto'], u)
        if k in LINEA: n, d = LINEA[k][i]; return (c, n, '%s %s.' % (d, j['titulo']), u)
        n, d = next((n, d) for a, n, d in j['juegos'] if a == k); return (c, n, '%s %s.' % (may(d), j['titulo']), u)
    temas = [ficha_(j) for j in reversed([j for j in mios if not j['juegos']])]   # el tema recién publicado sale de primero
    orden = [('g', 'invita'), (True, ''), ('g', 'como'), (False, ''), (True, 'arca'), (False, 'detectives'), ('g', 'necesitan'), (True, 'oveja'), (False, 'piratas'), ('g', 'cuando'), (True, 'belen'), (False, 'espacio'), (False, 'laberinto'), (True, 'pistas'), (True, 'diploma')]
    return temas + [general(k) if q == 'g' else ficha_(paq[q], k) for q, k in orden if paq and (q == 'g' or q in paq)]

ACELERA = True   # True: completa 5 anuncios por idioma y sigue con uno por día. Encender al confirmar que Pinterest ya tomó el primero.

def rss(i, t, mios, ahora):
    """Agrega un anuncio cada dos días (o cada día si ACELERA) y escribe la lista que lee Pinterest."""
    lee = email.utils.parsedate_to_datetime; F = 'pines.json'; ya = json.load(open(F)) if os.path.exists(F) else {}; lista_ = anuncios(i, mios); mias = [lee(ya[a[0]]) for a in lista_ if a[0] in ya]
    toca = not mias or lee(ahora) - max(mias) > datetime.timedelta(hours=20 if ACELERA else 40)
    cuantos = 0 if i in PAUSA else max(5 - len(mias) if ACELERA else 0, 1 if toca else 0)
    for n in [a[0] for a in lista_ if a[0] not in ya][:cuantos]: ya[n] = ahora
    prisa = [j['id'] for j in mios if seccion(j) == 'fiesta' and j['id'] not in ya] if temporada() and i not in PAUSA else []   # los de Año Nuevo no esperan turno
    for n in prisa: ya[n] = ahora
    if cuantos or prisa: json.dump(ya, open(F, 'w'), indent=1)
    filas = [] if i in PAUSA else sorted([(ya[c], n, u, d, c) for c, n, d, u in lista_ if c in ya], key=lambda f: lee(f[0]), reverse=True)
    items = ''.join('<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description><enclosure url="%s/pines/%s.jpg" type="image/jpeg" length="%d"/></item>' % (e(n), u, u, f, e(d), SITIO, a, os.path.getsize('pines/%s.jpg' % a)) for f, n, u, d, a in filas)
    open('rss-%s.xml' % i, 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Jireh J&amp;D: %s</title><link>%s/%s</link><description>%s</description><language>%s</language>%s</channel></rss>' % (t['titulo'], SITIO, casa(i), t['titulo'], i, items))

def main():
    js = json.load(open('juegos.json', encoding='utf-8')); fechas = json.load(open('fechas.json')) if os.path.exists('fechas.json') else {}
    ahora = email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc))
    for j in js:
        if j['id'] not in fechas and ('--todos' in sys.argv or venta(j['id'])): fechas[j['id']] = ahora
    for k in [k for d in SUELTOS.values() for k in d.values()]:
        if k not in fechas and ('--todos' in sys.argv or venta(k)): fechas[k] = ahora
    HAY.update(fechas)
    vivos = sorted([j for j in js if j['id'] in fechas], key=lambda j: email.utils.parsedate_to_datetime(fechas[j['id']]), reverse=True)
    for i, t in T.items():
        mios = [j for j in vivos if j['idioma'] == i]; hay = {seccion(j) for j in mios}; SECC[i] = [(k, n) for k, (n, _) in sorted(t['secciones'].items(), key=lambda x: x[0] == 'fiesta' and not temporada()) if k in hay]; principal(i, t, mios); rss(i, t, mios, ahora)
        for j in mios:
            pares = {x['idioma']: x['id'] + '.html' for x in vivos if x['arte'] == j['arte']}   # el mismo juego en los otros idiomas
            ficha(j, i, t, mios, {k: pares.get(k, casa(k)) for k in T})
    if '--todos' not in sys.argv: json.dump(fechas, open('fechas.json', 'w'), indent=1)
    print('En la página:', len(vivos), 'de', len(js), 'juegos')

if __name__ == '__main__': main()
