#!/usr/bin/env python3
"""A játék kézikönyve: python3 konyv/build.py -> Night_Lightning_kezikonyv.pdf és Night_Lightning_manual.pdf
(kell: numpy, scipy, pillow, node + playwright). A játékképek: kepek/, a többi rajz a játék forrásából készül."""
import base64
import io
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..", "proba")
sys.path[:0] = [P, os.path.join(HERE, "..", "lib"), os.path.join(HERE, "..", "zene"), HERE]
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import betu  # noqa: E402
import vegso  # noqa: E402
import vilag, vilag2, vilag3, vilag4, vilag5  # noqa: E402,E401
from szoveg import HU, EN  # noqa: E402

PAL = np.array([[(c >> i & 1) * (255 if c & 8 else 170) for i in (2, 1, 0)] for c in range(16)], np.uint8)


def uri(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def kep(k, n=1):
    """színkódok -> átlátszó PNG"""
    k = np.asarray(k).astype(int)
    a = np.dstack([PAL[k], np.where(k == 8, 0, 255).astype(np.uint8)])
    return uri(Image.fromarray(np.kron(a, np.ones((n, n, 1), np.uint8)), "RGBA"))


SZIN = {"tuz": (15, 14, 14, 12), "kek": (15, 11, 11, 3), "lila": (15, 13, 13, 5)}
EKEZET = {"Á": "A'", "É": "E'", "Í": "I'", "Ó": "O'", "Ú": "U'", "Ö": "O:", "Ü": "U:", "Ő": 'O"', "Ű": 'U"'}


def cim(s, szin="feher", n=4):
    """pixeles cím a játék betűivel, ékezettel"""
    ki = []
    for c in s.upper():
        a, e = EKEZET.get(c, c + " ")
        m = betu.BETU.get(a, betu.BETU[" "])
        be = np.where(m.any(0))[0]
        q = np.zeros((16, 8 if a != " " else 5), bool)
        w = m[:, be[0]:be[-1] + 1] if len(be) else m[:, :0]
        q = np.zeros((16, w.shape[1] + 1 if a != " " else 4), bool)
        q[4:15, :w.shape[1]] = w
        m = w.shape[1] // 2
        if e == "'":
            q[1, m:m + 3] = q[2, m - 1:m + 1] = True
        elif e == ":":
            q[1:3, m - 2:m] = q[1:3, m + 1:m + 3] = True
        elif e == '"':
            q[1, m - 1:m + 1] = q[2, m - 2:m] = q[1, m + 2:m + 4] = q[2, m + 1:m + 3] = True
        ki.append(q)
    q = np.hstack(ki)
    f, a, b, s_ = SZIN.get(szin) or betu.SZIN[szin]
    sav = np.array([f, f, f, f, f, f, a, a, a, a, b, b, s_, s_, s_, s_])
    return '<img class="px" style="height:%.2fmm" src="%s">' % (16 * n * .115, kep(np.where(q, sav[:, None], 8), 4))


def sprite(k, mm=11):
    return '<img class="px spr" style="height:%.1fmm" src="%s">' % (mm, kep(k, 6))


def foto(nev, osztaly="foto"):
    return '<img class="px %s" src="%s">' % (osztaly, uri(Image.open(os.path.join(HERE, "kepek", nev + ".png"))))


def terkep(i, sor0, sorok=74):
    """a pálya egy darabja, nappali fényben; lassú, ezért kepek/sav<n>.png megmarad (újraszámoláshoz törölni kell)"""
    f = os.path.join(HERE, "kepek", "sav%d.png" % (i + 1))
    if not os.path.exists(f):
        k = (vilag, vilag2, vilag3, vilag4, vilag5)[i].minden()
        k = [q for q in k if isinstance(q, np.ndarray) and q.ndim == 2 and q.shape[1] == vilag.W][0]
        k = k[sor0 * 8:(sor0 + sorok) * 8]
        Image.fromarray(PAL[np.where(k == 8, 0, k)]).save(f, optimize=True)
    return uri(Image.open(f))


SP = [v.spriteok() for v in (vilag, vilag2, vilag3, vilag4, vilag5)]
GEPEK = [SP[0][14], SP[0][16], SP[0][62], SP[1][16], SP[2][14], SP[2][16], SP[3][14], SP[3][16], SP[4][14], SP[4][16]]
TITLE = np.array(Image.open(os.path.join(P, "title.png")))


def csillagos(w=256, h=363, db=110, mag=3):
    r = np.random.default_rng(mag)
    k = np.full((h, w), 8)
    for _ in range(db):
        k[r.integers(h), r.integers(w)] = r.choice([1, 1, 1, 1, 9, 3])
    return kep(k, 3)


CSILLAG = csillagos()
HOLD = vegso.kepek()


def lap(tartalom, osztaly="", szam=None):
    return '<section class="lap %s"><div class="be">%s</div>%s</section>' % (osztaly, tartalom, '<div class="szam">%d</div>' % szam if szam else "")


def bek(l):
    return "".join("<p>%s</p>" % x for x in l)


def konyv(s, fajl):
    L = []
    L.append(lap('<img class="px cimlap" src="%s"><div class="also">%s<p>%s</p></div>' % (kep(TITLE, 6), cim(s["alcim"], "lila", 3), s["gepre"]), "elso"))
    # történet
    L.append(lap('<img class="px holdkep" src="%s"><div class="tort">%s%s</div>' % (kep(HOLD[6], 5), cim(s["tort_cim"], "arany", 5), bek(s["tort1"])), "", 2))
    L.append(lap(bek(s["tort2"][:2]) + foto("s1_nap", "foto szeles") + bek(s["tort2"][2:]), "", 3))
    # indítás, irányítás
    L.append(lap(cim(s["ind_cim"], "arany", 5) + bek(s["ind"]) + '<ol class="fajlok">%s</ol>' % "".join("<li><b>%s</b><span>%s</span></li>" % q for q in s["fajlok"]) +
                 '<pre>%s</pre>' % s["load"] + bek(s["ind2"]) + foto("cimkep", "foto kozep kicsi cimfoto"), "", 4))
    L.append(lap(cim(s["ir_cim"], "arany", 5) + bek(s["ir"]) + '<table class="gomb">%s</table>' %
                 "".join('<tr><td>%s</td><td>%s</td></tr>' % ("".join("<kbd>%s</kbd>" % k for k in a.split("|")), b) for a, b in s["gombok"]) +
                 '<h3>%s</h3>' % s["neh_cim"] + '<table class="neh">%s</table>' % "".join("<tr><th>%s</th><td>%s</td></tr>" % q for q in s["neh"]) + foto("szunet", "foto kozep szunet"), "", 5))
    # a képernyő
    jel = "".join('<i style="left:%.1f%%;top:%.1f%%">%d</i>' % (x, y, i + 1) for i, (x, y) in enumerate(((98.5, 9), (98.5, 26.5), (98.5, 45), (98.5, 60), (60, 74), (10, 84))))
    L.append(lap(cim(s["kep_cim"], "arany", 5) + '<div class="magy">%s%s</div>' % (foto("kepernyo", "foto teljes"), jel) +
                 '<ol class="szamos">%s</ol>' % "".join("<li>%s</li>" % q for q in s["kep"]), "", 6))
    # fegyverek
    f = lambda i: sprite(SP[0][i], 13)  # noqa: E731
    fegy = [(f(29) + f(30) + f(31) + f(32), "kek"), (f(33) + f(34), "arany"), (f(35) + f(36) + f(37), "zold")]
    L.append(lap(cim(s["fegy_cim"], "arany", 5) + bek(s["fegy_be"]) + "".join(
        '<div class="fegy">%s<div class="kepek">%s</div><p>%s</p></div>' % (cim(n, sz, 3.4), k, t) for (k, sz), (n, t) in zip(fegy, s["fegy"])) +
        '<div class="fegy">%s<p>%s</p></div>' % (cim("ARC", "lila", 3.4), s["arc"]) + foto("arc", "foto szeles alacsony"), "", 7))
    # bónuszok, halál, pontok
    L.append(lap(cim(s["bon_cim"], "arany", 5) + '<div class="bon">%s</div>' % "".join(
        "<div>%s<p><b>%s</b> %s</p></div>" % (k, a, b) for k, (a, b) in zip((sprite(SP[0][40]), sprite(SP[0][42]) + sprite(SP[0][44]) + sprite(SP[0][46]), sprite(SP[0][19]), sprite(SP[0][4]), sprite(SP[0][12])), s["bon"], strict=True)) +
        '<h3>%s</h3>' % s["rang_cim"] + foto("ranglista", "foto kozep rang") + bek(s["rang"]), "", 8))
    # gépek
    L.append(lap(cim(s["gep_cim"], "arany", 5) + '<div class="gepek">%s</div>' % "".join(
        "<div>%s<p><b>%s</b><br>%s</p></div>" % (sprite(k, 16), a, b) for k, (a, b) in zip(GEPEK, s["gepek"])), "", 9))
    # pályák
    for i in range(5):
        q = s["palyak"][i]
        L.append(lap('<img class="px sav" src="%s"><div class="palya"><div class="lev">LEVEL %d</div>%s%s%s<div class="fon">%s%s%s</div></div>' % (
            TERK[i], i + 1, cim(q["nev"], "feher", 3.6), foto("p%d" % (i + 1), "foto palyakep"), bek(q["szoveg"]), cim(q["fonev"], "tuz", 2.7), foto("b%d" % (i + 1), "foto fokep"), bek(q["fo"])), "palyalap", 10 + i))
    # tanácsok, alkotók
    L.append(lap(cim(s["tan_cim"], "arany", 5) + '<ul class="tan">%s</ul>' % "".join("<li>%s</li>" % q for q in s["tan"]) +
                 '<h3>%s</h3>' % s["baj_cim"] + '<table class="neh">%s</table>' % "".join("<tr><th>%s</th><td>%s</td></tr>" % q for q in s["baj"]), "", 15))
    L.append(lap('<div class="stab">%s%s%s<p class="vegso">%s</p></div>' % (sprite(SP[0][4], 34), cim("NIGHT LIGHTNING", "arany", 5), "".join("<h3>%s</h3><p>%s</p>" % q for q in s["stab"]), s["zaro"]), "hatso"))
    html = """<!doctype html><html lang="%s"><meta charset="utf-8"><title>%s</title><style>%s</style>%s</html>""" % (
        s["lang"], s["cim"], CSS.replace("CSILLAG", CSILLAG), "".join(L))
    h = os.path.join(HERE, "build", fajl + ".html")
    os.makedirs(os.path.dirname(h), exist_ok=True)
    open(h, "w").write(html)
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://%s');
const t=await p.evaluate(()=>[...document.querySelectorAll('.lap')].map((l,i)=>[i+1,l.querySelector('.be').scrollHeight-l.clientHeight,l.querySelector('.be').scrollWidth-l.clientWidth,(p=>p?[...p.children].slice(0,-1).pop().getBoundingClientRect().bottom-p.lastElementChild.getBoundingClientRect().top:-1)(l.querySelector('.palya'))]).filter(x=>x[1]>0||x[2]>0||x[3]>0));
if(t.length)console.log('kilóg:',JSON.stringify(t));
await p.pdf({path:'%s',width:'148mm',height:'210mm',printBackground:true,preferCSSPageSize:true});await b.close()})()""" % (h, os.path.join(HERE, fajl + ".pdf"))
    subprocess.check_call(["node", "-e", js])
    print(fajl, os.path.getsize(os.path.join(HERE, fajl + ".pdf")) // 1024, "KB")


CSS = """
@page{size:148mm 210mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font:10.8pt/1.42 Carlito,Calibri,sans-serif;color:#dfe6f2;background:#04060e;-webkit-print-color-adjust:exact}
.px{image-rendering:pixelated;display:block}
.lap{position:relative;width:148mm;height:210mm;overflow:hidden;page-break-after:always;background:#04060e url(CSILLAG) 0 0/148mm auto}
.lap:last-child{page-break-after:auto}.be{padding:13mm 13mm 15mm;height:210mm}
.szam{position:absolute;bottom:6mm;right:13mm;font-weight:bold;color:#ffd83a;font-size:10pt}
p{margin:0 0 2.4mm}b{color:#fff}h3{font-size:12pt;color:#ff8cff;margin:4.5mm 0 1.8mm;font-weight:bold}
.be>img:first-child{margin-bottom:5mm}
.elso .be{padding:0}.cimlap{width:148mm;margin-top:12mm!important}.also{position:absolute;bottom:16mm;left:0;right:0;text-align:center}.also img{margin:0 auto 4mm}.also p{color:#9fb4d0;font-size:10.5pt}
.holdkep{position:absolute;top:-6mm;left:0;width:148mm}.tort{position:absolute;left:13mm;right:13mm;bottom:15mm;background:#04060ee0;box-shadow:0 0 6mm 5mm #04060ee0}.tort img{margin-bottom:4mm}
.foto{width:100%;border:.5mm solid #2f6f86}.foto.szeles{width:100%;margin:3mm 0 4mm}.foto.kozep{width:84%;margin:4mm auto}.foto.kicsi{width:42%;margin:2mm auto}.foto.cimfoto{width:29%;margin:0 auto}.foto.szunet{width:51%}.foto.rang{width:64%;margin:2mm auto}.foto.palyakep{height:58mm;object-fit:cover;object-position:50% 0}.foto.fokep{height:55mm;object-fit:cover;object-position:0 0}.alacsony{height:40mm;object-fit:cover;object-position:50% 62%}
pre{font:bold 11pt/1.5 'JetBrains Mono';background:#0000aa;color:#ffff55;padding:2mm 4mm;margin:2mm 0 3mm;white-space:pre-line}
.fajlok{list-style:none;margin:1mm 0 3mm}.fajlok li{display:flex;border-bottom:.2mm solid #274058;padding:.6mm 0}.fajlok b{width:40mm;font-family:'JetBrains Mono';font-size:9pt;color:#7ff}
table{border-collapse:collapse;width:100%}td,th{text-align:left;vertical-align:top;padding:1.3mm 0;border-bottom:.2mm solid #274058}
.gomb td:first-child{width:47mm;white-space:nowrap}kbd{display:inline-block;font:bold 8.6pt/1 'JetBrains Mono';color:#111;background:#e8e8e0;border-bottom:.7mm solid #8a8a80;padding:1.1mm 1.7mm;margin-right:1mm}
.neh th{width:30mm;color:#ffd83a;padding-right:3mm}
.magy{position:relative;margin-bottom:6mm}.magy i{position:absolute;transform:translate(-50%,-50%);width:6mm;height:6mm;line-height:6mm;border-radius:50%;background:#ffd83a;color:#000;font:bold 10pt/6mm Carlito;text-align:center}
.szamos{padding-left:6mm}.szamos li{margin-bottom:1.7mm;padding-left:1mm}.szamos li::marker{color:#ffd83a;font-weight:bold}
.fegy{margin-bottom:3mm}.fegy>img{margin-bottom:1.4mm}.kepek{display:flex;gap:2mm;margin:0 0 1mm}
.bon>div,.gepek>div{display:flex;gap:3.5mm;align-items:center;margin-bottom:1.6mm}.bon p,.gepek p{flex:1;margin:0}.gepek>div{margin-bottom:1.5mm}.spr{flex:none}
.gepek{line-height:1.34}
.palyalap .be{padding:0}.sav{position:absolute;left:0;top:0;height:210mm;width:44mm;object-fit:cover;border-right:.6mm solid #ffd83a}
.palya{position:absolute;left:51mm;right:10mm;top:11mm;bottom:12mm}.lev{color:#ff8cff;font-weight:bold;font-size:11pt;letter-spacing:.3mm}.palya>img{margin-bottom:3mm}
.fon{position:absolute;left:0;right:0;bottom:4mm}.fon img{margin-bottom:2.4mm}
.palya p{line-height:1.36;font-size:10pt}
.tan{padding-left:5mm}.tan li{margin-bottom:2mm}.tan li::marker{color:#ff8cff}
.stab{position:absolute;left:13mm;right:13mm;top:34mm;text-align:center}.stab img{margin:0 auto 10mm}.stab h3{margin-top:7mm}.vegso{margin-top:18mm;color:#9fb4d0}
"""

if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(3) as p:
        TERK = p.starmap(terkep, enumerate((430, 440, 380, 400, 410)))
    konyv(HU, "Night_Lightning_kezikonyv")
    konyv(EN, "Night_Lightning_manual")
