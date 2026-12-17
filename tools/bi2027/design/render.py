"""Renderiza opções visuais da tela inicial do BI 2027 (Fabiana) sem publicar.
Injeta CSS + imagens na página local (http://localhost:8765/fabiana-da8946/) e tira prints."""
import sys
from playwright.sync_api import sync_playwright

A = '/assets/design_tmp/'
URL = 'http://localhost:8765/fabiana-da8946/'

# JS comum: marca os cards e insere imagens
BASE_JS = """
(cfg)=>{
 const g=document.querySelector('.grid'); const ks=[...g.querySelectorAll(':scope > .k')];
 const [fn,orig,pet,pos]=ks; fn.classList.add('c-fn'); orig.classList.add('c-or'); pet.classList.add('c-pc'); pos.classList.add('c-po');
 document.querySelector('.base').classList.add('c-base');
 const add=(el,cls,src)=>{const i=document.createElement('img'); i.className='dz '+cls; i.src=src; el.appendChild(i); return i;};
 for(const [card,cls,src] of cfg){ add({fn,orig,pet,pos}[card],cls,src); }
 // origens: troca o logo pequeno pelo wordmark limpo quando pedido
 if(window.__swapOr){ const l=orig.querySelector('.lg'); if(l) l.src=window.__swapOr; }
 if(window.__petChip===false){ const ic=pet.querySelector('.ic'); if(ic) ic.remove(); }
 document.body.offsetHeight;
}
"""

COMMON = """
.k,.base{isolation:isolate}
.k .dz,.base .dz{position:absolute;pointer-events:none;z-index:0}
.k>*:not(.dz){position:relative;z-index:1}
"""

OPCOES = {
 # 1 — Escuro do Volume geral + brilho na cor de cada marca; imagens pequenas no canto superior direito
 'op1_brilho_marca': dict(css=COMMON + """
.c-fn{--gl:rgba(201,166,107,.45)!important;--c:#d9b97a!important}
.c-or{--gl:rgba(176,138,30,.55)!important;--c:#c9a23a!important}
.c-pc{--gl:rgba(242,140,0,.50)!important;--c:#ff9a1f!important}
.c-po{--gl:rgba(167,139,250,.40)!important}
.c-base:after{background:radial-gradient(circle,rgba(45,212,191,.28),transparent 70%)!important}
.c-or .dz.pets{right:10px;top:9px;width:48px;border-radius:50%;box-shadow:0 0 0 2px rgba(255,255,255,.85),0 6px 14px rgba(0,0,0,.5)}
.c-pc .dz.bowl{right:-22px;top:-26px;width:84px;transform:rotate(-14deg);filter:drop-shadow(0 8px 14px rgba(0,0,0,.55))}
.c-pc .ic{display:none}
""", img=[('orig', 'pets', A + 'pets_circulo.png'), ('pet', 'bowl', A + 'magnus_bowl.png')]),

 # 2 — Fundo no tom escuro de cada marca (marrom FN, azul-marinho Origens, laranja queimado Magnus)
 'op2_fundo_marca': dict(css=COMMON + """
.k.dk:after{display:none}
.c-fn{background:linear-gradient(155deg,#3d3226 0%,#1f1912 100%)!important;--c:#e2c48a!important}
.c-or{background:linear-gradient(155deg,#24365f 0%,#141d36 100%)!important;--c:#c9a23a!important}
.c-pc{background:linear-gradient(155deg,#5a2c08 0%,#2a1508 100%)!important;--c:#ff9a1f!important}
.c-po{background:linear-gradient(155deg,#2f2756 0%,#17142b 100%)!important}
.c-base{background:linear-gradient(155deg,#1d2b2f 0%,#111618 100%)!important}.c-base:after{display:none}
.c-or .dz.pets{right:-12px;top:-14px;width:72px;border-radius:50%;box-shadow:0 0 0 3px #fff,0 8px 18px rgba(0,0,0,.5)}
.c-pc .dz.bowl{right:-26px;top:-30px;width:90px;transform:rotate(-14deg);filter:drop-shadow(0 10px 16px rgba(0,0,0,.6))}
.c-pc .ic{display:none}
""", img=[('orig', 'pets', A + 'pets_circulo.png'), ('pet', 'bowl', A + 'magnus_bowl.png')]),

 # 3 — Foto em destaque: imagem grande no alto, esmaecendo em direção aos números
 'op3_foto_destaque': dict(css=COMMON + """
.c-fn{--gl:rgba(201,166,107,.40)!important;--c:#d9b97a!important}
.c-or{--gl:transparent!important;background:#17233d!important;--c:#c9a23a!important}
.c-pc{--gl:transparent!important;--c:#ff9a1f!important}
.c-po{--gl:rgba(167,139,250,.38)!important}
.c-or .dz.pets{right:-26px;top:-30px;width:136px;-webkit-mask-image:radial-gradient(120% 90% at 85% 10%,#000 30%,transparent 62%);mask-image:radial-gradient(120% 90% at 85% 10%,#000 30%,transparent 62%)}
.c-pc .dz.bowl{right:-34px;top:-42px;width:140px;transform:rotate(-10deg);-webkit-mask-image:radial-gradient(110% 85% at 80% 15%,#000 32%,transparent 60%);mask-image:radial-gradient(110% 85% at 80% 15%,#000 32%,transparent 60%)}
.c-pc .ic{display:none}
.c-or .v,.c-pc .v{text-shadow:0 2px 12px rgba(0,0,0,.75)}
""", img=[('orig', 'pets', A + 'pets_circulo.png'), ('pet', 'bowl', A + 'magnus_bowl.png')]),

 # 4 — Escuro neutro + faixa fina na cor da marca + marca d'água grande e discreta
 'op4_faixa_marca': dict(css=COMMON + """
.k.dk:after{display:none}.c-base:after{display:none}
.k.dk{box-shadow:inset 0 3px 0 var(--bd),0 14px 26px -14px rgba(0,0,0,.6)!important}
.c-base{box-shadow:inset 0 3px 0 #2dd4bf,0 14px 26px -14px rgba(0,0,0,.6)!important}
.c-fn{--bd:#c9a66b;--c:#d9b97a!important}.c-or{--bd:#b08a1e;--c:#c9a23a!important}.c-pc{--bd:#f28c00;--c:#ff9a1f!important}.c-po{--bd:#8b5cf6}
.c-or .dz.sym{right:-22px;top:-26px;width:104px;opacity:.13}
.c-pc .dz.bowl{right:-24px;top:-28px;width:84px;opacity:.28}
.c-pc .ic{background:#f28c00!important}
""", img=[('orig', 'sym', A + 'origens_simbolo.png'), ('pet', 'bowl', A + 'magnus_bowl.png')]),

 # 5 — Vidro fosco: a foto da marca desfocada vira o fundo; ícone nítido no canto
 'op5_vidro': dict(css=COMMON + """
.k.dk:after{display:none}
.c-fn{background:#2a2219!important;--c:#e2c48a!important}
.c-or{background:#17233d!important;--c:#c9a23a!important}
.c-pc{background:#2b1606!important;--c:#ff9a1f!important}
.c-po{background:#1c1830!important}
.c-or .dz.pets{left:-20%;top:-20%;width:140%;height:140%;object-fit:cover;filter:blur(22px) saturate(1.2);opacity:.30}
.c-pc .dz.bowl{left:-25%;top:-25%;width:150%;height:150%;object-fit:cover;filter:blur(18px) saturate(1.4);opacity:.5}
.c-or .dz.pets2{right:9px;top:8px;width:46px;border-radius:50%;box-shadow:0 0 0 2px rgba(255,255,255,.85),0 4px 10px rgba(0,0,0,.45)}
.c-pc .dz.bowl2{right:8px;top:6px;width:42px;filter:drop-shadow(0 4px 8px rgba(0,0,0,.5))}
.c-pc .ic{display:none}
.k.dk{box-shadow:0 14px 26px -14px rgba(0,0,0,.6),inset 0 0 0 1px rgba(255,255,255,.09)!important}
""", img=[('orig', 'pets', A + 'pets_circulo.png'), ('pet', 'bowl', A + 'magnus_bowl.png'), ('orig', 'pets2', A + 'pets_circulo.png'), ('pet', 'bowl2', A + 'magnus_bowl.png')]),
}

# Pet Care — 3 disposições dos biscoitos Magnus (sobre a opção 1)
PET = {
 'pc_a_tigela_canto': "",
 'pc_b_selo_titulo': """
.c-pc .dz.bowl{right:auto!important;left:9px!important;top:7px!important;width:34px!important;transform:none!important;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))!important}
.c-pc .top{padding-left:38px}""",
 'pc_c_biscoitos_soltos': """
.c-pc .dz.bowl{display:none}
.c-pc .dz.tex{right:-14px;top:-16px;width:104px;transform:rotate(-8deg);-webkit-mask-image:radial-gradient(circle at 72% 28%,#000 24%,transparent 56%);mask-image:radial-gradient(circle at 72% 28%,#000 24%,transparent 56%)}""",
}
PET_IMG = {'pc_c_biscoitos_soltos': [('pet', 'tex', A + 'magnus_textura.png')]}


def shot(pg, css, imgs, out, extra=''):
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate(BASE_JS, [[c, k, s] for c, k, s in imgs])
    pg.add_style_tag(content=css + extra)
    pg.wait_for_timeout(1700)
    pg.screenshot(path=out)


with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2); pg.on('pageerror', lambda e: errs.append(str(e)))
    sel = sys.argv[1:] or list(OPCOES) + list(PET)
    for k in sel:
        if k in OPCOES:
            o = OPCOES[k]; shot(pg, o['css'], o['img'], f'/home/claude/work/design/{k}.png')
        else:
            o = OPCOES['op1_brilho_marca']; shot(pg, o['css'], o['img'] + PET_IMG.get(k, []), f'/home/claude/work/design/{k}.png', PET[k])
        print(k, pg.evaluate("Math.round(document.querySelector('.nav').getBoundingClientRect().top-document.querySelector('.base').getBoundingClientRect().bottom)"))
    print(errs); b.close()
