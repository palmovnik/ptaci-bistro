"""Stránky se zvuky ptáků pro QR kódy (GitHub Pages: https://palmovnik.github.io/ptaci-bistro/z/<druh>).
Jen kresba, jméno a velké tlačítko ▶. Nahrávky z xeno-canto (vybrané podle spektrogramu: jen jeden druh, bez šumu) a Wikimedia Commons, licence v z/zdroje.json,
zkrácené a srovnané na stejnou hlasitost (ffmpeg loudnorm). Spouští se jen po změně (potřebuje kresby z ptaci/web)."""
import json, os, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
Z = os.path.join(R, 'z')
NAME = {'konadra': ('Sýkora koňadra', 'zpěv'), 'strakapoud': ('Strakapoud velký', 'bubnování do stromu'), 'hyl': ('Hýl obecný', 'hlas'),
        'vrabec': ('Vrabec polní', 'hlas'), 'brhlik': ('Brhlík lesní', 'hlas'), 'modrinka': ('Sýkora modřinka', 'zpěv'), 'zvonek': ('Zvonek zelený', 'zpěv')}
src = json.load(open(os.path.join(Z, 'zdroje.json'), encoding='utf-8'))
PAGE = '''<!doctype html><html lang="cs"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>%(name)s – Ptačí bistro</title><link rel="icon" href="/ptaci-bistro/ikona.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/ptaci-bistro/ikona-180.png">
<style>
html,body{margin:0;height:100%%;background:#F4F8FC;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#1d2430}
main{min-height:100%%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:24px;box-sizing:border-box;text-align:center}
img{max-width:min(70vw,320px);max-height:40vh;width:auto;height:auto}
h1{margin:0;font-size:30px;font-weight:800}
p.t{margin:-10px 0 0;color:#5d6877;font-size:17px}
button{width:120px;height:120px;border-radius:50%%;border:0;background:#0B5CAD;color:#fff;cursor:pointer;box-shadow:0 6px 0 rgba(11,92,173,.25)}
button svg{width:52px;height:52px}
button:active{transform:translateY(3px);box-shadow:0 3px 0 rgba(11,92,173,.25)}
small{position:fixed;bottom:8px;left:0;right:0;text-align:center;font-size:11px;color:#8a95a3;padding:0 12px}
small a{color:inherit}
</style></head><body><main>
<img src="%(sp)s.webp" alt="%(name)s">
<h1>%(name)s</h1><p class="t">%(typ)s</p>
<button id="b" aria-label="Přehrát"><svg viewBox="0 0 24 24" id="i"><path d="M8 5v14l11-7z" fill="#fff"/></svg></button>
<audio id="a" src="%(sp)s.mp3" preload="auto"></audio>
</main>
<small>Nahrávka: %(artist)s, %(zdroj)s, <a href="%(licurl)s">%(lic)s</a> (zkráceno)</small>
<script>
var a=document.getElementById('a'),b=document.getElementById('b'),i=document.getElementById('i');
var P='<path d="M8 5v14l11-7z" fill="#fff"/>',S='<rect x="6" y="5" width="4" height="14" fill="#fff"/><rect x="14" y="5" width="4" height="14" fill="#fff"/>';
b.onclick=function(){a.paused?a.play():a.pause()};
a.onplay=function(){i.innerHTML=S;b.setAttribute('aria-label','Pozastavit')};
a.onpause=a.onended=function(){i.innerHTML=P;b.setAttribute('aria-label','Přehrát')};
</script></body></html>'''
for sp, (name, typ) in NAME.items():
    s = src[sp]
    LIC = {'CC BY-SA 4.0': 'https://creativecommons.org/licenses/by-sa/4.0/deed.cs', 'CC BY-NC-SA 4.0': 'https://creativecommons.org/licenses/by-nc-sa/4.0/deed.cs'}   # NC stačí: nekomerční dárek; ND ne (nahrávky se zkracují)
    shutil.copy(os.path.join(R, 'ptaci', 'web', sp + '-md.webp'), os.path.join(Z, sp + '.webp'))
    open(os.path.join(Z, sp + '.html'), 'w', encoding='utf-8').write(PAGE % dict(sp=sp, name=name, typ=typ, artist=s['artist'], lic=s['license'], licurl=LIC[s['license']],
        zdroj=('<a href="https://xeno-canto.org/%s">xeno-canto XC%s</a>' % (s['xc'], s['xc'])) if 'xc' in s else '<a href="%s">Wikimedia Commons</a>' % s['page']))
open(os.path.join(R, '.nojekyll'), 'w').close()
print('stránky:', ', '.join(NAME))
