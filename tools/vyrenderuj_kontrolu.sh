#!/bin/bash
# Přegeneruje vše, exportuje PDF a připraví podklady pro vizuální kontrolu:
#   <out>/pg/NN.png (stránky 2,5×), <out>/kroky/krokNN.png + parNN.png (předchozí | tento) + TEXTY.txt, <out>/sab/NN.png (šablony)
set -e
cd "$(dirname "$0")/.."
OUT=${1:?výstupní složka}
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
python3 generator/sablony.py >/dev/null && python3 generator/build.py >/dev/null && python3 generator/simulace.py > generator/simulace-vysledek.txt
grep -q "== CHYBA\|== VAROVÁNÍ" generator/simulace-vysledek.txt && { echo "SIMULACE MÁ CHYBY"; exit 1; }
mkdir -p "$OUT/chr"
timeout 150 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-navod.pdf" "file://$PWD/vystup/ptaci-bistro-tisk.html" 2>/dev/null
for F in A4 A3; do timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-sablony-$F.pdf" "file://$PWD/vystup/sablony-$F.html" 2>/dev/null; done
timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-stitky.pdf" "file://$PWD/vystup/stitky.html" 2>/dev/null
timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-pro-tatu.pdf" "file://$PWD/vystup/pro-tatu.html" 2>/dev/null
timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-karticka.pdf" "file://$PWD/vystup/karticka.html" 2>/dev/null
timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-dopis.pdf" "file://$PWD/vystup/dopis.html" 2>/dev/null
timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-krabice.pdf" "file://$PWD/vystup/krabice.html" 2>/dev/null
timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-plus.pdf" "file://$PWD/vystup/plus.html" 2>/dev/null
python3 generator/rezy.py >/dev/null && timeout 120 "$CHROME" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$OUT/chr" --print-to-pdf="vystup/Ptaci-bistro-rezy.pdf" "file://$PWD/vystup/rezy.html" 2>/dev/null
rm -rf "$OUT/pg" "$OUT/kroky" "$OUT/sab" "$OUT/sab3" "$OUT/st" "$OUT/tt" "$OUT/kk" "$OUT/dd" "$OUT/bx" "$OUT/pl" "$OUT/rz" "$OUT/sp"; mkdir -p "$OUT/rz" "$OUT/pg" "$OUT/sab" "$OUT/sab3" "$OUT/st" "$OUT/tt" "$OUT/kk" "$OUT/dd" "$OUT/bx" "$OUT/pl" "$OUT/sp"
swift -e '
import PDFKit; import AppKit
for (f, dir) in [("vystup/Ptaci-bistro-navod.pdf","pg"),("vystup/Ptaci-bistro-sablony-A4.pdf","sab"),("vystup/Ptaci-bistro-sablony-A3.pdf","sab3"),("vystup/Ptaci-bistro-stitky.pdf","st"),("vystup/Ptaci-bistro-pro-tatu.pdf","tt"),("vystup/Ptaci-bistro-karticka.pdf","kk"),("vystup/Ptaci-bistro-dopis.pdf","dd"),("vystup/Ptaci-bistro-krabice.pdf","bx"),("vystup/Ptaci-bistro-plus.pdf","pl"),("vystup/Ptaci-bistro-rezy.pdf","rz")] {
let doc = PDFDocument(url: URL(fileURLWithPath: f))!
print(f, doc.pageCount)
if dir == "pg" { for i in 0..<doc.pageCount { if (doc.page(at: i)!.string ?? "").count < 30 { print("CHYBA: prázdná strana", i + 1) } } }
for i in 0..<doc.pageCount {
  let page = doc.page(at: i)!; let r = page.bounds(for: .mediaBox); let k: CGFloat = 2.5
  let sz = NSSize(width: r.width*k, height: r.height*k); let img = NSImage(size: sz); img.lockFocus()
  NSColor.white.set(); NSRect(origin: .zero, size: sz).fill()
  let ctx = NSGraphicsContext.current!.cgContext; ctx.scaleBy(x: k, y: k); page.draw(with: .mediaBox, to: ctx); img.unlockFocus()
  try! NSBitmapImageRep(data: img.tiffRepresentation!)!.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "'"$OUT"'/\(dir)/\(String(format: "%02d", i+1)).png"))
}}'
python3 tools/krokove_vyrezy.py "$OUT/pg" "$OUT/kroky"
python3 - "$OUT/kroky/TEXTY.txt" <<'PY'
import re, sys
s = open('vystup/ptaci-bistro-tisk.html', encoding='utf-8').read()
out = ['%s: %s' % (m.group(1), re.sub(r'<[^>]+>', '', m.group(3)).replace('&nbsp;', ' ').strip())
       for m in re.finditer(r'<div class="sn">(\d+)</div>(.*?)<p class="cap">(.*?)</p>', s, re.S)]
open(sys.argv[1], 'w').write('\n'.join(out))
PY
# tiskové verze bez průhlednosti (copy centra kreslila světlé obdélníky přes plexi/zrní) → tisk/
mkdir -p tisk && for f in vystup/Ptaci-bistro-*.pdf; do swift tools/tisk_raster.swift "$f" "tisk/$(basename "$f")" 450 >/dev/null; done
echo hotovo
