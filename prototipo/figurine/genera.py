#!/usr/bin/env python3
"""Genera gli SVG delle figurine Fenix dal registro.

Uso (dalla cartella del repo):  python3 prototipo/figurine/genera.py

Legge  prototipo/figurine/registro.json
Scrive prototipo/figurine/svg/NNN-cognome-tipo.svg  (una per uscita)
       prototipo/figurine/svg/ultima.svg             (sempre l'ultima uscita)
"""
import base64, json, os
from html import escape

QUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(QUI, '..', 'img')

# colori per tipo: cornice (2 stop), fascia (2 stop), testo fascia, sfondo foto (centro, bordo), accento
TIPI = {
    'base':        dict(fac='#40bec8', fascia='ROSA {stagione}', cor=('#ed701b', '#e8b977'), fa=('#0b474d', '#0b474d'), ft='#9fe6df', bg=('#0e3a40', '#030708'), acc='#ed701b', nome='#3fb8b0'),
    'top-scorer':  dict(fascia='TOP SCORER',          cor=('#ff5a1f', '#ffd9a0'), fa=('#ff5a1f', '#ed701b'), ft='#ffffff', bg=('#6a2c08', '#140703'), acc='#ed701b', nome='#ffd9a0'),
    'terzo-tempo': dict(fascia='RE DEL TERZO TEMPO',  cor=('#c58a1c', '#ffe7a3'), fa=('#f5c451', '#c58a1c'), ft='#1b1203', bg=('#4a3208', '#0d0902'), acc='#f5c451', nome='#f5c451'),
    'momenti':     dict(fascia='MOMENTI',             cor=('#3fb8b0', '#d8fffb'), fa=('#3fb8b0', '#088289'), ft='#03201e', bg=('#0e4a4f', '#02090a'), acc='#3fb8b0', nome='#9fe6df'),
}
LIVELLI = {
    'base':   ('#ed701b', '#e8b977'),
    'silver': ('#8e9aa3', '#f4f7f9'),
    'gold':   ('#b8862b', '#ffe39a'),
}
METALLO = {   # bande chiaro/scuro per l'effetto metallo
    'silver': ['#6f7a82', '#f7f9fb', '#a9b3ba', '#ffffff', '#7d8890', '#e3e8ec', '#8e9aa3'],
    'gold':   ['#8a5a12', '#ffe9a8', '#c8932c', '#fff4cc', '#9c6a18', '#f5cf6b', '#b8862b'],
}
SQUADRE = {'bf': 'B FEM', 'dr2': 'DR2', 'uisp': 'UISP'}
W, H, R = 630, 882, 38          # carta 2,5 x 3,5
B = 8                           # spessore cornice
FW = 70                         # larghezza fascia


# fenice wireframe disegnata da Paolo (vettoriale, coordinate della carta 630x882)
FENICE_SCALA = 2.0   # ingrandimento attorno alla testa
FENICE = open(os.path.join(QUI, 'fenice.svgfrag')).read()
FENICE_COL = {   # riempimento, occhi, linee
    'base':   ('#03564C', '#ABFFF5', '#038E81'),
    'silver': ('#4e575d', '#ffffff', '#c9d2d8'),
    'gold':   ('#5e3f0a', '#fff1c2', '#d9a740'),
    'top-scorer':  ('#6a2a08', '#ffd9a0', '#ff7a2a'),
    'terzo-tempo': ('#5e3f0a', '#fff1c2', '#d9a740'),
}


def fenice(u):
    f, o, s = FENICE_COL.get(u.get('livello') if u.get('livello') in ('silver', 'gold') else u['tipo'], FENICE_COL['base'])
    return f'<g id="fenice" opacity=".8" transform="translate(350 380) scale({FENICE_SCALA}) translate(-350 -380)">' + FENICE.replace('{F}', f).replace('{O}', o).replace('{S}', s) + '</g>'


def dim_cognome(c):
    # cognomi lunghi (es. CHESSA COLOMBINO): più piccoli, per non toccare il numero di serie in basso a destra
    n = len(c)
    return min(64, int(64 * 9 / max(9, n))) if n <= 12 else int(390 / (0.8 * n))


def data_uri(nome):
    p = os.path.join(IMG, nome)
    mime = 'image/png' if nome.endswith('.png') else 'image/jpeg'
    with open(p, 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()


def svg(u, stagione):
    t = dict(TIPI[u['tipo']])
    if u.get('livello'):
        t['cor'] = LIVELLI[u['livello']]
        if u['tipo'] == 'base' and u['livello'] != 'base':
            c0, c1 = LIVELLI[u['livello']]
            t.update(fa=(c1, c0), ft='#0b1416', acc=c1, nome=c1, fac=c1,
                     bg={'silver': ('#2c363c', '#05080a'), 'gold': ('#4a3509', '#0b0702')}[u['livello']])
    fascia = (u.get('fascia') or t['fascia']).format(stagione=stagione).upper()
    x0, y0, x1, y1 = B + FW, B, W - B, H - B          # area foto
    pw, ph = x1 - x0, y1 - y0
    e = escape
    if not u.get('foto'):
        fondo = (f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="url(#bg)"/>'
                 f'<polygon points="{x0},{y0} {x1},{y0} {x1},{y0+ph*.50:.0f} {x0},{y0+ph*.16:.0f}" fill="{t.get("fac", t["fa"][0])}" fill-opacity=".22"/>'
                 f'<polygon points="{x0},{y1} {x0},{y0+ph*.70:.0f} {x1},{y0+ph*.93:.0f} {x1},{y1}" fill="{t.get("fac", t["fa"][0])}" fill-opacity=".16"/>')
        fondo += fenice(u)
        mx = x0 + pw/2
        foto = (f'<g fill="#0b2c30" fill-opacity=".45" stroke="#3fb8b0" stroke-opacity=".35" stroke-width="3">'
                f'<circle cx="{mx}" cy="{y0+250}" r="92"/>'
                f'<path d="M{mx-200},{y1} C{mx-200},{y0+430} {mx-140},{y0+370} {mx},{y0+370} C{mx+140},{y0+370} {mx+200},{y0+430} {mx+200},{y1} Z"/></g>'
                f'<text x="{mx}" y="{y0+560}" text-anchor="middle" font-family="Montserrat" font-weight="600" font-size="20" letter-spacing="6" fill="#9fe6df">FOTO IN ARRIVO</text>')
    elif u.get('stile') == 'azione':
        if u.get('fuoco'):     # punto (px dell'immagine) da mettere al centro: la testa
            from PIL import Image
            iw, ih = Image.open(os.path.join(IMG, u['foto'])).size
            z = u.get('zoom', 1.0) * max(pw / iw, ph / ih)
            fxp, fyp = u['fuoco']
            cxp = x0 + pw * u.get('fuoco_pos', 0.5)          # dove va la testa (0 = sinistra, 1 = destra)
            ix = cxp - fxp * z; iy = y0 + ph * u.get('fuoco_v', 0.40) - fyp * z
            ix = min(x0, ix); iy = min(y0, iy)
            fondo_img = iy + ih * z
            W_, H_ = iw * z, ih * z
            # la foto sfuma a destra e in basso nello sfondo della carta (sfaccettature + fenice)
            dx = 0 if ix + W_ >= x1 - 4 else 110      # sfuma a destra solo se la foto non arriva al bordo
            dy = 0 if iy + H_ >= y1 - 4 else 160
            foto = (f'<linearGradient id="sfr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                    f'<linearGradient id="sfb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                    f'<mask id="sfR" maskUnits="userSpaceOnUse" x="{ix:.0f}" y="{iy:.0f}" width="{W_:.0f}" height="{H_:.0f}">'
                    f'<rect x="{ix:.0f}" y="{iy:.0f}" width="{W_-dx:.0f}" height="{H_:.0f}" fill="#fff"/>'
                    f'<rect x="{ix+W_-dx:.0f}" y="{iy:.0f}" width="{dx}" height="{H_:.0f}" fill="url(#sfr)"/></mask>'
                    f'<mask id="sfB" maskUnits="userSpaceOnUse" x="{ix:.0f}" y="{iy:.0f}" width="{W_:.0f}" height="{H_:.0f}">'
                    f'<rect x="{ix:.0f}" y="{iy:.0f}" width="{W_:.0f}" height="{H_-dy:.0f}" fill="#fff"/>'
                    f'<rect x="{ix:.0f}" y="{iy+H_-dy:.0f}" width="{W_:.0f}" height="{dy}" fill="url(#sfb)"/></mask>'
                    f'<g mask="url(#sfR)"><image href="{data_uri(u["foto"])}" x="{ix:.0f}" y="{iy:.0f}" width="{W_:.0f}" height="{H_:.0f}" mask="url(#sfB)"/></g>')
            fondo = (f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="url(#bg)"/>'
                     f'<polygon points="{x0},{y0} {x1},{y0} {x1},{y0+ph*.50:.0f} {x0},{y0+ph*.16:.0f}" fill="{t.get("fac", t["fa"][0])}" fill-opacity=".22"/>'
                     f'<polygon points="{x0},{y1} {x0},{y0+ph*.70:.0f} {x1},{y0+ph*.93:.0f} {x1},{y1}" fill="{t.get("fac", t["fa"][0])}" fill-opacity=".16"/>'
                     + fenice(u))
        else:
            foto = f'<image href="{data_uri(u["foto"])}" x="{x0}" y="{y0}" width="{pw}" height="{ph}" preserveAspectRatio="xMidYMid slice"/>'
            fondo = ''
    else:
        # sfaccettature come nel sito + fenice con la testa al centro della carta
        fondo = (f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="url(#bg)"/>'
                 f'<polygon points="{x0},{y0} {x1},{y0} {x1},{y0+ph*.50:.0f} {x0},{y0+ph*.16:.0f}" fill="{t.get("fac", t["fa"][0])}" fill-opacity=".22"/>'
                 f'<polygon points="{x0},{y1} {x0},{y0+ph*.70:.0f} {x1},{y0+ph*.93:.0f} {x1},{y1}" fill="{t.get("fac", t["fa"][0])}" fill-opacity=".16"/>'
                 + fenice(u))
        foto = f'<image href="{data_uri(u["foto"])}" x="{x0}" y="{y0 + ph*0.06:.0f}" width="{pw}" height="{ph:.0f}" preserveAspectRatio="xMidYMax meet"/>'
    stat = ''
    if u.get('valore'):
        stat = (f'<text x="{x1-24}" y="{y1-62}" text-anchor="end" font-family="Montserrat" font-weight="900" font-size="46" fill="{t["acc"]}">{e(str(u["valore"]))}</text>'
                f'<text x="{x1-24}" y="{y1-38}" text-anchor="end" font-family="Montserrat" font-weight="600" font-size="15" letter-spacing="3" fill="#fff">{e(u.get("etichetta_valore","").upper())}</text>')
    cx = B + FW/2
    liv = u.get('livello')
    met = METALLO.get(liv)
    mdefs = mov = ''
    corf, faf, numf = 'url(#cor)', 'url(#fa)', '#fff'
    if met:
        n = len(met) - 1
        st = ''.join(f'<stop offset="{i/n:.3f}" stop-color="{c}"/>' for i, c in enumerate(met))
        mdefs = (f'<linearGradient id="met" x1="0" y1="0" x2="1" y2="1">{st}</linearGradient>'
                 f'<linearGradient id="metv" x1="0" y1="0" x2="0.35" y2="1">{st}</linearGradient>'
                 '<linearGradient id="lucc" x1="0" y1="0" x2="1" y2="1"><stop offset=".30" stop-color="#fff" stop-opacity="0"/>'
                 '<stop offset=".42" stop-color="#fff" stop-opacity=".28"/><stop offset=".47" stop-color="#fff" stop-opacity=".05"/>'
                 '<stop offset=".55" stop-color="#fff" stop-opacity=".18"/><stop offset=".66" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                 '<filter id="spazz" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.004 0.9" numOctaves="2" seed="7"/>'
                 '<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .35 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
        corf, faf, numf = 'url(#met)', 'url(#metv)', 'url(#metv)'
        r2 = R - B
        anello = (f'M{R},0 H{W-R} A{R},{R} 0 0 1 {W},{R} V{H-R} A{R},{R} 0 0 1 {W-R},{H} H{R} A{R},{R} 0 0 1 0,{H-R} V{R} A{R},{R} 0 0 1 {R},0 Z '
                  f'M{B+FW},{B} H{W-B-r2} A{r2},{r2} 0 0 1 {W-B},{B+r2} V{H-B-r2} A{r2},{r2} 0 0 1 {W-B-r2},{H-B} H{B+FW} Z')
        mov = (f'<g id="effetto-metallo"><path d="{anello}" fill-rule="evenodd" fill="#fff" filter="url(#spazz)"/>'
               f'<rect width="{W}" height="{H}" rx="{R}" fill="url(#lucc)"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<title>Figurina Fenix n. {u["n"]:03d} · {e(u["nome"])} {e(u["cognome"])} · {e(fascia)}</title>
<defs>
 <linearGradient id="cor" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["cor"][0]}"/><stop offset=".5" stop-color="{t["cor"][1]}"/><stop offset="1" stop-color="{t["cor"][0]}"/></linearGradient>
 <linearGradient id="fa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["fa"][0]}"/><stop offset="1" stop-color="{t["fa"][1]}"/></linearGradient>
 <radialGradient id="bg" cx=".55" cy=".3" r=".8"><stop offset="0" stop-color="{t["bg"][0]}"/><stop offset="1" stop-color="{t["bg"][1]}"/></radialGradient>
 <linearGradient id="ov" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#071518" stop-opacity=".55"/><stop offset=".22" stop-color="#071518" stop-opacity="0"/><stop offset=".55" stop-color="#071518" stop-opacity="0"/><stop offset=".88" stop-color="#071518" stop-opacity=".95"/></linearGradient>
 {mdefs}
 <clipPath id="dentro"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" rx="{R-B}"/></clipPath>
</defs>
<g id="cornice"><rect width="{W}" height="{H}" rx="{R}" fill="{corf}"/></g>
<g id="foto" clip-path="url(#dentro)">
 <rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="#071518"/>
 {fondo}
 {foto}
 <rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="url(#ov)"/>
 <rect id="fascia" x="{B}" y="{B}" width="{FW}" height="{H-2*B}" fill="{faf}"/>
</g>
<text id="testo-fascia" transform="translate({cx+9:.0f} {H/2:.0f}) rotate(-90)" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="26" letter-spacing="9" fill="{t["ft"]}">{e(fascia)}</text>
<text id="numero" x="{x0+22}" y="{y0+92}" font-family="Montserrat" font-weight="900" font-size="88" fill="{numf}">{e(u["numero"])}</text>
<text id="squadra" x="{x1-24}" y="{y0+50}" text-anchor="end" font-family="Montserrat" font-weight="900" font-size="26" letter-spacing="2" fill="#fff">FENIX <tspan fill="#ed701b">{SQUADRE[u["squadra"]]}</tspan></text>
<rect x="{x0+22}" y="{y1-148}" width="62" height="6" fill="{t["acc"]}"/>
<text id="nome" x="{x0+22}" y="{y1-102}" font-family="Montserrat" font-weight="600" font-size="30" letter-spacing="7" fill="{t["nome"]}">{e(u["nome"].upper())}</text>
<text id="cognome" x="{x0+22}" y="{y1-38}" font-family="Montserrat" font-weight="900" font-size="{dim_cognome(u["cognome"])}" letter-spacing="2" fill="#fff">{e(u["cognome"].upper())}</text>
{stat}
{mov}
</svg>
'''


def prefissa(s, p):
    for i in ('cor', 'fa', 'bg', 'ov', 'dentro', 'sfr', 'sfb', 'sfR', 'sfB', 'metv', 'met', 'lucc', 'spazz'):
        s = s.replace(f'id="{i}"', f'id="{p}{i}"').replace(f'url(#{i})', f'url(#{p}{i})')
    return s


def base_rosa(stagione, uscite=()):
    """Una figurina base per ogni atleta delle rose (dati.json) + il foglio con tutte."""
    d = json.load(open(os.path.join(QUI, '..', 'dati.json')))
    out = os.path.join(QUI, 'svg', 'base'); os.makedirs(out, exist_ok=True)
    carte = []
    for sq in ('bf', 'dr2', 'uisp'):
        for a in d['rose'][sq]['atleti']:
            num, cogn, nome = a[0], a[1], a[2]
            if not cogn:            # numero segreto: niente figurina
                continue
            foto = stile = None
            sc = f'{cogn.lower().replace(" ", "-")}-sc.png'
            if os.path.exists(os.path.join(IMG, sc)): foto, stile = sc, 'scontornata'
            elif a[3]:
                for ext in ('.png', '.jpg'):
                    if os.path.exists(os.path.join(IMG, a[3] + ext)):
                        foto = a[3] + ext; stile = 'scontornata' if ext == '.png' else 'azione'
            u = dict(n=0, tipo='base', squadra=sq, numero=num, nome=nome, cognome=cogn, foto=foto, stile=stile)
            s = svg(u, stagione)
            nf = f'{sq}-{num}-{cogn.lower().replace(" ", "-")}.svg'
            open(os.path.join(out, nf), 'w').write(s)
            carte.append((sq, s))
    # foglio unico: una riga di titolo per squadra, 7 carte per riga
    COL, G, T = 7, 40, 120
    righe, y, parti = 0, 0, []
    tit = {'bf': 'SERIE B FEMMINILE', 'dr2': 'PROMOZIONE DR2', 'uisp': 'UISP MASCHILE'}
    carte = [('uscite', c) for c in uscite] + carte
    tit['uscite'] = 'USCITE'
    for sq in (('uscite',) if uscite else ()) + ('bf', 'dr2', 'uisp'):
        cs = [c for q, c in carte if q == sq]
        parti.append(f'<text x="{G}" y="{y+80}" font-family="Montserrat" font-weight="900" font-size="56" letter-spacing="6" fill="#e8b977">{tit[sq]} · {len(cs)}</text>')
        y += T
        for i, c in enumerate(cs):
            cx = G + (i % COL) * (W + G); cy = y + (i // COL) * (H + G)
            inner = prefissa(c, f'{sq}{i}_').split('>', 1)[1].rsplit('</svg>', 1)[0]
            parti.append(f'<svg x="{cx}" y="{cy}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{inner}</svg>')
        y += ((len(cs) + COL - 1) // COL) * (H + G) + G
    LW = G + COL * (W + G)
    foglio = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LW} {y}" width="{LW}" height="{y}"><rect width="{LW}" height="{y}" fill="#071518"/>' + ''.join(parti) + '</svg>'
    open(os.path.join(QUI, 'svg', 'tutte-le-figurine.svg'), 'w').write(foglio)
    print(len(carte), 'figurine base generate')


def template(stagione):
    """Base vuota delle figurine nelle tre versioni: base, silver, gold."""
    out = os.path.join(QUI, 'svg', 'template'); os.makedirs(out, exist_ok=True)
    parti, G = [], 40
    for i, liv in enumerate(('base', 'silver', 'gold')):
        u = dict(n=0, tipo='base', livello=liv, squadra='dr2', numero='00', nome='Nome', cognome='Cognome', foto=None,
                 fascia=f'{liv.upper()} · ROSA {stagione}')
        s = svg(u, stagione)
        open(os.path.join(out, f'template-{liv}.svg'), 'w').write(s)
        inner = prefissa(s, f't{i}_').split('>', 1)[1].rsplit('</svg>', 1)[0]
        parti.append(f'<svg x="{G + i*(W+G)}" y="{G+70}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{inner}</svg>'
                     f'<text x="{G + i*(W+G) + W/2}" y="{G+40}" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="40" letter-spacing="8" fill="{LIVELLI[liv][1]}">{liv.upper()}</text>')
    LW, LH = G + 3*(W+G), H + 2*G + 70
    open(os.path.join(out, 'template-base-silver-gold.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LW} {LH}" width="{LW}" height="{LH}"><rect width="{LW}" height="{LH}" fill="#071518"/>' + ''.join(parti) + '</svg>')


def main():
    reg = json.load(open(os.path.join(QUI, 'registro.json')))
    out = os.path.join(QUI, 'svg')
    os.makedirs(out, exist_ok=True)
    ultima = None
    usc = []
    for u in reg['uscite']:
        nome = f'{u["n"]:03d}-{u["cognome"].lower().replace(" ", "-")}-{u["tipo"]}.svg'
        u['svg'] = 'svg/' + nome
        s = svg(u, reg['stagione'])
        open(os.path.join(out, nome), 'w').write(s)
        ultima = s
        usc.append(s)
    if ultima:
        open(os.path.join(out, 'ultima.svg'), 'w').write(ultima)
    json.dump(reg, open(os.path.join(QUI, 'registro.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(reg['uscite']), 'figurine generate')
    base_rosa(reg['stagione'], usc)
    template(reg['stagione'])


if __name__ == '__main__':
    main()
