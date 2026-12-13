"""Návrhy vizuálního stylu: 5 variant × 3 ikonické stránky (obálka, ptačí přestávka, stavební strana).
Každá varianta přebarví 3D materiály a inkoust, vymění písmo a vzhled přes CSS. Výstup: design/out/<v>.html"""
import os, re, sys, importlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'generator'))
OUTD = os.path.join(ROOT, 'design', 'out')
os.makedirs(OUTD, exist_ok=True)

V = {
 'm1': dict(
   name='A · Fraunces + Lexend', note='Původní barvy a kresby. Nadpisy měkký serif Fraunces, text Lexend (navržené pro snadné čtení). Boxy bez obrysu, jen světlá plocha a ostré rohy.',
   fonts='Fraunces:opsz,wght@9..144,600;9..144,800&family=Lexend:wght@300;400;600',
   mats={}, ink='#1d2430', hexmap={},
   css='''
:root{--display:'Lexend',sans-serif}
.cover h1,.ptitle,.bc-txt h2,h2,.sn{font-family:'Fraunces',serif!important;letter-spacing:-.01em!important}
.cover h1{font-weight:800!important}
.sn{font-weight:600!important}
.callout{background:#EEF4FA!important;border:none!important}
.toolsbox,.tpl{background:#F6F6F3!important;border:none!important}
.pc b{font-weight:600!important}
.bc-kick{border-radius:0!important}
.callout,.toolsbox,.tpl{border-radius:0!important;box-shadow:none!important}
.ph{border-bottom-width:.12cqw!important}
.notice{border-radius:0!important;border:none!important}
.cvb{border-radius:0!important;border:none!important;border-top:.2cqw solid var(--ink)!important;background:none!important}
.pinbox,.subasm,.inset,.try{border-radius:0!important}
'''),
 'm2': dict(
   name='B · Bricolage + Atkinson', note='Původní barvy. Výraznější grotesk Bricolage pro nadpisy a čísla, Atkinson Hyperlegible pro text. Boxy jen s horní linkou, žádné rámečky.',
   fonts='Bricolage+Grotesque:opsz,wght@12..96,500;12..96,800&family=Atkinson+Hyperlegible:wght@400;700',
   mats={}, ink='#1d2430', hexmap={},
   css='''
:root{--display:'Atkinson Hyperlegible',sans-serif}
.cover h1,.ptitle,.bc-txt h2,h2,.sn{font-family:'Bricolage Grotesque',sans-serif!important;letter-spacing:-.03em!important}
.cover h1{font-weight:800!important}
.callout,.toolsbox,.tpl{background:transparent!important;border:none!important;border-top:.25cqw solid var(--blue)!important}
.toolsbox,.tpl{border-top-color:#c9d2dc!important}
.bc-kick{border-radius:0!important}
.callout,.toolsbox,.tpl{border-radius:0!important;box-shadow:none!important}
.ph{border-bottom-width:.12cqw!important}
.notice{border-radius:0!important;border:none!important}
.cvb{border-radius:0!important;border:none!important;border-top:.2cqw solid var(--ink)!important;background:none!important}
.pinbox,.subasm,.inset,.try{border-radius:0!important}
'''),
 'm3': dict(
   name='C · Nunito Sans + Recoleta-like', note='Původní barvy, o něco teplejší bílá. Nadpisy „Young Serif“ (přátelský serif jako z dětských knih), text Nunito Sans. Boxy jako lehce tónované štítky bez obrysu.',
   fonts='Young+Serif&family=Nunito+Sans:opsz,wght@6..12,400;6..12,700;6..12,800',
   mats={}, ink='#1d2430', hexmap={},
   css='''
:root{--display:'Nunito Sans',sans-serif}
.page{background:#FFFDF8!important}
.cover h1,.ptitle,.bc-txt h2,h2,.sn{font-family:'Young Serif',serif!important;font-weight:400!important;letter-spacing:-.01em!important}
.callout{background:#E8F1F9!important;border:none!important}
.toolsbox,.tpl{background:#F4F1EA!important;border:none!important}
.bc-kick{border-radius:0!important}
.callout,.toolsbox,.tpl{border-radius:0!important;box-shadow:none!important}
.ph{border-bottom-width:.12cqw!important}
.notice{border-radius:0!important;border:none!important}
.cvb{border-radius:0!important;border:none!important;border-top:.2cqw solid var(--ink)!important;background:none!important}
.pinbox,.subasm,.inset,.try{border-radius:0!important}
'''),

 'etiketa': dict(
   name='1 · Etiketa', note='Teplý šedobéžový papír, kapitálky s prostrkáním (jako PINOT NOIR), tenké linky, tlumené barvy dřeva.',
   fonts='Marcellus+SC&family=Hanken+Grotesk:wght@200;300;400;600',
   mats=dict(wood='#E8D9BE', wood2='#DEC9A4', green='#6F7B64', yellow='#C7A660', red='#8F3E38', metal='#BDB9B2', plexi='#D6DDD9', paper='#F4EEE4', tape='#E6DCC6', dark='#3d3134', mark='#7C8E9C', waste='#D9B3A8', orange='#A8743A', seed='#4a3d36'),
   ink='#3b2c2e', hexmap={'#0B5CAD': '#5B6B78', '#C8102E': '#8F3E38', '#F7D117': '#D9C08A', '#E07B00': '#A8743A', '#0A6CC4': '#5B6B78', '#2F86E8': '#7C8E9C'},
   css='''
:root{--badge:#D9C08A;--paper:#E3DCD1;--ink:#3b2c2e;--muted:#7a6c66;--display:'Hanken Grotesk',sans-serif;--sheet-line:#bfb3a6}
.page{background:#E3DCD1 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3CfeColorMatrix values='0 0 0 0 .3 0 0 0 0 .25 0 0 0 0 .2 0 0 0 .07 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")!important}
body,.cap,.bc-li p{font-weight:300}
h1,h2,.ptitle,.bc-txt h2,.cover h1{font-family:'Marcellus SC',serif!important;font-weight:400!important;letter-spacing:.14em!important;text-transform:uppercase}
.cover h1{font-size:6.4cqw!important;line-height:1.15!important}
.cv-r{background:transparent!important}.cv-sky{display:none}.cv-art{filter:none!important}
.cv-l{justify-content:center;text-align:center;align-items:center}.cv-badges{margin-top:3cqw!important}
.cvb{border:none!important;border-top:.1cqw solid var(--ink)!important;border-radius:0!important;background:none!important}
.cvb b{font-weight:200!important}
.sn{font-weight:200!important;font-size:6cqw!important;letter-spacing:-.02em}
.ph{border-bottom:.08cqw solid var(--ink)!important}.phase{color:var(--muted)!important;font-weight:400}
.callout,.toolsbox,.tpl{background:transparent!important;border:none!important;border-top:.08cqw solid #9d8f84!important;border-radius:0!important}
.ptab{display:none}.s-two>.step+.step{border-left:.08cqw solid #b9ada0}
.bc-kick{background:none!important;color:var(--muted)!important;letter-spacing:.3em!important;font-weight:400!important}
.bc-li{border-top:.08cqw solid #9d8f84!important}.bc-list{border-bottom:.08cqw solid #9d8f84!important}
.bc-li b{color:var(--muted)!important;font-weight:400;letter-spacing:.2em}
.notice{background:transparent!important;border:none!important;border-left:.12cqw solid #8F3E38!important;border-radius:0!important}
.notice b{color:#8F3E38!important}
.dad{background:#D9C08A!important}
.prog i{background:var(--ink)!important}
.fig svg :is(path,polygon,ellipse,circle,line,rect){stroke-width:.7px;vector-effect:non-scaling-stroke}.cv-art svg :is(path,polygon){stroke-width:.9px;vector-effect:non-scaling-stroke}
.eyebrow{color:var(--muted)!important}.prog{background:color-mix(in srgb,var(--ink) 15%,transparent)!important;height:.18cqw!important}
.openbag{background:var(--badge,#F7D117)!important}
'''),
 'list': dict(
   name='2 · Technický list', note='Chladný šedozelený papír jako technické listy vín, údaje v řádcích s linkami, velká tenká čísla, Copperplate-like nadpisy.',
   fonts='Marcellus+SC&family=Hanken+Grotesk:wght@200;300;400;600',
   mats=dict(wood='#E4DCCB', wood2='#D8CCB2', green='#5E7066', yellow='#B9A06E', red='#94493F', metal='#BCC2C2', plexi='#D2DEDE', paper='#EEF1EE', tape='#DDD8C6', dark='#2f3632', mark='#6E8A96', waste='#D3B0A6', orange='#9A7445', seed='#3e3a35'),
   ink='#2f3632', hexmap={'#0B5CAD': '#4F6C78', '#C8102E': '#94493F', '#F7D117': '#C9B98A', '#E07B00': '#9A7445', '#0A6CC4': '#4F6C78', '#2F86E8': '#6E8A96'},
   css='''
:root{--badge:#C9CFCC;--paper:#D9DFDD;--ink:#2f3632;--muted:#6b7570;--display:'Hanken Grotesk',sans-serif;--sheet-line:#aeb8b4}
.page{background:#D9DFDD!important}
body,.cap,.bc-li p{font-weight:300}
.ptitle,.bc-txt h2,.cover h1,h2{font-family:'Marcellus SC',serif!important;font-weight:400!important;letter-spacing:.12em!important;text-transform:uppercase}
.cover h1{font-size:6cqw!important;line-height:1.15!important}
.cv-r{background:#cfd6d4!important}.cv-sky{display:none}.cv-art{filter:none!important}
.cvb{border:none!important;border-top:.1cqw solid var(--ink)!important;border-radius:0!important;background:none!important}.cvb b{font-weight:200!important;font-size:3.4cqw!important}
.sn{font-weight:200!important;font-size:6.4cqw!important}
.ph{border-bottom:.1cqw solid var(--ink)!important}.phase{color:var(--muted)!important;font-weight:400;letter-spacing:.3em!important}
.callout,.toolsbox,.tpl{background:transparent!important;border:none!important;border-top:.1cqw solid var(--ink)!important;border-bottom:.06cqw solid #aeb8b4!important;border-radius:0!important}
.pc i,.toolsbox span{color:var(--muted)!important;font-weight:300!important}
.ptab{border-radius:0!important;width:1cqw!important}
.s-two>.step+.step{border-left:.08cqw solid #aeb8b4}
.bc-kick{background:none!important;color:var(--ink)!important;letter-spacing:.35em!important;font-weight:600!important;font-size:1cqw!important}
.bc-li{border-top:.06cqw solid #aeb8b4!important}.bc-list{border-bottom:.1cqw solid var(--ink)!important;border-top:.1cqw solid var(--ink)}
.bc-li b{color:var(--muted)!important;font-weight:300;letter-spacing:.02em;text-transform:none!important;font-size:1.4cqw!important}
.bc-li p{font-weight:400}
.notice{background:transparent!important;border:.08cqw solid var(--ink)!important;border-radius:0!important}.notice b{color:var(--ink)!important}
.dad{background:none!important;border:.08cqw solid var(--ink);color:var(--ink)}
.prog i{background:var(--ink)!important}
.fig svg :is(path,polygon,ellipse,circle,line,rect){stroke-width:.6px;vector-effect:non-scaling-stroke}.cv-art svg :is(path,polygon){stroke-width:.8px;vector-effect:non-scaling-stroke}
.eyebrow{color:var(--muted)!important}.prog{background:color-mix(in srgb,var(--ink) 15%,transparent)!important;height:.18cqw!important}
.openbag{background:var(--badge,#F7D117)!important}
'''),
 'tus': dict(
   name='3 · Tuš a akvarel', note='Krémový papír, díly jako kresba tuší s jemnou vodovou barvou, jediná akční barva (oranžová). Písmo Fraunces + Atkinson Hyperlegible (navržené pro snadné čtení).',
   fonts='Fraunces:opsz,wght@9..144,400;9..144,700;9..144,900&family=Atkinson+Hyperlegible:wght@400;700',
   mats=dict(wood='#FBF3E2', wood2='#F6EBD2', green='#DCE6D3', yellow='#F7E7B5', red='#F2CFC4', metal='#ECECEA', plexi='#E6F1F4', paper='#FFFDF8', tape='#F3EBD6', dark='#2a2522', mark='#F2A65A', waste='#F7D9D2', orange='#E2662B', seed='#5a4d43'),
   ink='#2a2522', hexmap={'#0B5CAD': '#2a2522', '#C8102E': '#E2662B', '#F7D117': '#F4D35E', '#E07B00': '#E2662B', '#0A6CC4': '#2a2522', '#2F86E8': '#F2A65A'},
   css='''
:root{--badge:#F4D35E;--paper:#FBF7EF;--ink:#2a2522;--muted:#7b7068;--display:'Atkinson Hyperlegible',sans-serif;--sheet-line:#e2d8c8}
.page{background:#FBF7EF!important}
.ptitle,.bc-txt h2,.cover h1,h2,.sn{font-family:'Fraunces',serif!important}
.cover h1{font-weight:900!important;letter-spacing:-.02em!important;font-size:9cqw!important}
.cv-r{background:#F4EBDA!important}.cv-sky{display:none}.cv-art{filter:none!important}
.sn{font-weight:400!important;font-style:italic;font-size:6cqw!important;color:#E2662B}
.ph{border-bottom:none!important}.phase{color:#E2662B!important}
.callout,.toolsbox,.tpl{background:#fff!important;border:.1cqw solid #e2d8c8!important;border-radius:2cqw!important}
.bc-kick{background:none!important;color:#E2662B!important;font-family:'Fraunces',serif;font-style:italic;text-transform:none!important;letter-spacing:0!important;font-size:1.8cqw!important;font-weight:400!important;padding:0!important}
.bc-txt h2{font-weight:700!important;font-size:5cqw!important}
.bc-li{border-top:.1cqw dashed #d8ccb8!important}.bc-list{border-bottom:.1cqw dashed #d8ccb8!important}
.bc-li b{color:var(--muted)!important;letter-spacing:.06em}
.notice{background:#FFF3E6!important;border:none!important;border-radius:1.4cqw!important}.notice b{color:#E2662B!important}
.dad{background:#F4D35E!important}.prog i{background:#E2662B!important}
.fig svg :is(path,polygon,ellipse,circle,line,rect),.cv-art svg :is(path,polygon){stroke-width:1.3px;vector-effect:non-scaling-stroke;stroke-linejoin:round}
.eyebrow{color:var(--muted)!important}.prog{background:color-mix(in srgb,var(--ink) 15%,transparent)!important;height:.18cqw!important}
.openbag{background:var(--badge,#F7D117)!important}
'''),
 'riso': dict(
   name='4 · Risograf', note='Tisk dvěma až třemi „spot“ barvami (modrá, růžová, žlutá) na krémovém papíře, výrazné tučné písmo. Hravé a odvážné.',
   fonts='Bricolage+Grotesque:opsz,wght@12..96,400;12..96,700;12..96,800',
   mats=dict(wood='#FFE9A8', wood2='#FFE08A', green='#3C5DA8', yellow='#FFD23F', red='#FF5A7A', metal='#C9D2E8', plexi='#CFE0F7', paper='#FFF7E6', tape='#FFEBB5', dark='#23305E', mark='#FF5A7A', waste='#FFC2CE', orange='#FF5A7A', seed='#23305E'),
   ink='#23305E', hexmap={'#0B5CAD': '#3C5DA8', '#C8102E': '#FF4F6E', '#F7D117': '#FFD23F', '#E07B00': '#FF4F6E', '#0A6CC4': '#3C5DA8', '#2F86E8': '#FF5A7A'},
   css='''
:root{--badge:#FFD23F;--paper:#FBF3E4;--ink:#23305E;--muted:#55628f;--display:'Bricolage Grotesque',sans-serif;--sheet-line:#c9cfe6}
.page{background:#FBF3E4!important}
.cover h1,.ptitle,.bc-txt h2,.sn{font-weight:800!important;letter-spacing:-.03em!important}
.cover h1{color:#FF4F6E;font-size:10cqw!important}
.cv-r{background:#3C5DA8!important}.cv-sky{opacity:.25}
.sn{color:#FF4F6E;font-size:6.4cqw!important}
.ph{border-bottom:.35cqw solid #3C5DA8!important}
.callout{background:#FFE08A!important;border:none!important;border-radius:.4cqw!important}
.toolsbox,.tpl{background:#E3E9F7!important;border:none!important;border-radius:.4cqw!important}
.bc-kick{background:#FF4F6E!important;border-radius:.3cqw!important}
.bc-li{border-top:.25cqw solid #3C5DA8!important}.bc-list{border-bottom:.25cqw solid #3C5DA8!important}
.bc-li b{color:#FF4F6E!important}
.notice{background:#FFE08A!important;border:none!important;border-radius:.4cqw!important}.notice b{color:#23305E!important}
.dad{background:#FFD23F!important}.prog i{background:#FF4F6E!important}
.fig svg polygon,.cv-art svg polygon{stroke:none!important}.fig svg,.cv-art svg{mix-blend-mode:multiply}
.eyebrow{color:var(--muted)!important}.prog{background:color-mix(in srgb,var(--ink) 15%,transparent)!important;height:.18cqw!important}
.openbag{background:var(--badge,#F7D117)!important}
'''),
 'prirodopis': dict(
   name='5 · Přírodopis', note='Jako stará přírodovědná tabule: krémový papír, sépiová tuš, Garamond s kurzívou, číslování „Tab.“, tlumené přírodní barvy.',
   fonts='EB+Garamond:ital,wght@0,400;0,600;0,700;1,400&family=Cormorant+SC:wght@500;600',
   mats=dict(wood='#EEDDBA', wood2='#E6D0A4', green='#7C8A5F', yellow='#CFA84E', red='#A4513B', metal='#C9C3B6', plexi='#E1E4DA', paper='#F8F1E2', tape='#E8DDC1', dark='#4b3a2a', mark='#8C7A5A', waste='#E0BFA7', orange='#A4513B', seed='#4b3a2a'),
   ink='#4b3a2a', hexmap={'#0B5CAD': '#6B5A41', '#C8102E': '#A4513B', '#F7D117': '#D8B868', '#E07B00': '#A4513B', '#0A6CC4': '#6B5A41', '#2F86E8': '#8C7A5A'},
   css='''
:root{--badge:#D8B868;--paper:#F3EADA;--ink:#4b3a2a;--muted:#86735d;--display:'EB Garamond',serif;--sheet-line:#cdbb9f}
.page{background:#F3EADA!important}
body{font-size:1.08em}
.cover h1,.ptitle,.bc-txt h2{font-family:'Cormorant SC',serif!important;font-weight:600!important;letter-spacing:.06em!important}
.cover h1{font-size:8cqw!important}
.cv-r{background:#EDE2CC!important}.cv-sky{display:none}.cv-art{filter:none!important}
.cv-r::after{content:'';position:absolute;inset:2.4cqw;border:.12cqw solid #4b3a2a;outline:.06cqw solid #4b3a2a;outline-offset:.5cqw;pointer-events:none}
.sn{font-family:'EB Garamond',serif!important;font-weight:400!important;font-style:italic;font-size:5.4cqw!important}
.sn::before{content:'Tab. ';font-size:1.4cqw;font-style:normal;letter-spacing:.15em;vertical-align:top}
.ph{border-bottom:.08cqw solid var(--ink)!important;box-shadow:0 .3cqw 0 -.18cqw var(--ink)}
.phase{color:var(--muted)!important;font-family:'Cormorant SC',serif;font-size:1.6cqw!important}
.callout,.toolsbox,.tpl{background:transparent!important;border:.08cqw solid #a8957a!important;border-radius:0!important}
.cap{font-style:normal;font-size:1.55cqw!important}
.bc-kick{background:none!important;color:var(--muted)!important;font-family:'Cormorant SC',serif;font-size:1.6cqw!important;letter-spacing:.2em!important}
.bc-li{border-top:.08cqw solid #cdbb9f!important}.bc-list{border-bottom:.08cqw solid #cdbb9f!important}
.bc-li b{color:var(--muted)!important;font-family:'Cormorant SC',serif;font-size:1.3cqw!important;letter-spacing:.1em}
.bc-li p{font-style:italic;font-size:1.7cqw!important}
.notice{background:transparent!important;border:none!important;border-top:.08cqw solid #a8957a!important;border-bottom:.08cqw solid #a8957a!important;border-radius:0!important;font-style:italic}
.notice b{color:#A4513B!important;font-style:normal}
.dad{background:#D8B868!important}.prog i{background:var(--ink)!important}
.fig svg :is(path,polygon,ellipse,circle,line,rect),.cv-art svg :is(path,polygon){stroke-width:.55px;vector-effect:non-scaling-stroke}
.eyebrow{color:var(--muted)!important}.prog{background:color-mix(in srgb,var(--ink) 15%,transparent)!important;height:.18cqw!important}
.openbag{background:var(--badge,#F7D117)!important}
'''),
}

PAGES = (0, 4, 38)   # obálka, ptačí přestávka 1, stavební strana (kroky 49–50: střecha s „Všimni si“)


def build_variant(key, cfg):
    import render3d, birds
    base_mats = dict(render3d.MATS)
    base_ink, base_bink = render3d.INK, birds.INK
    for m, c in cfg['mats'].items():
        render3d.MATS[m] = (c, render3d.MATS[m][1])
    render3d.INK = cfg['ink']; birds.INK = cfg['ink']
    src = open(os.path.join(ROOT, 'generator', 'build.py'), encoding='utf-8').read()
    src = src.replace("OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ptaci-bistro.html')",
                      "OUT = %r" % os.path.join(OUTD, '_full_' + key + '.html'))
    g = {'__file__': os.path.join(ROOT, 'generator', 'build.py'), '__name__': 'varianta'}
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        exec(compile(src, 'build.py', 'exec'), g)
    finally:
        os.chdir(cwd)
        render3d.MATS.clear(); render3d.MATS.update(base_mats)
        render3d.INK, birds.INK = base_ink, base_bink
    pages = ''.join(g['pages'][i] for i in PAGES)
    pages = pages.replace('#1d2430', cfg['ink']).replace('#1D2430', cfg['ink'])
    import render3d as _r
    hm = dict(cfg['hexmap'])
    for m, c in cfg['mats'].items():
        hm.setdefault(base_mats[m][0], c)
    hm.setdefault('#C8402E', cfg['hexmap'].get('#C8102E', '#C8402E'))
    hm.pop('#F7D117', None)
    for a, b in hm.items():
        pages = re.sub(re.escape(a), b, pages, flags=re.I)
    html = ('<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=%s&display=swap">'
            '<style>%s\n/* === varianta %s === */\n%s\n.page{box-shadow:none}</style></head><body><main class="book">%s</main></body></html>'
            % (cfg['fonts'], g['CSS'], key, cfg['css'], pages))
    out = os.path.join(OUTD, key + '.html')
    open(out, 'w', encoding='utf-8').write(html)
    for f in os.listdir(OUTD):
        if f.startswith('_full_'):
            os.remove(os.path.join(OUTD, f))
    return out


if __name__ == '__main__':
    keys = sys.argv[1:] or list(V)
    for k in keys:
        print(build_variant(k, V[k]))
