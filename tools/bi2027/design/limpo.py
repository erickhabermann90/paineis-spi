"""Mockups da tela inicial do BI 2027 (Fabiana) — versões limpas, sem logos. Gera HTML e prints 390x844."""
from playwright.sync_api import sync_playwright

V = dict(pct=115, obj='145,0 t', fat='163,0 t', cart='3,3 t', exc=133)
K = [('Fórmula Natural', 134, '67,5 de 50,4 t', ''), ('Origens', 97, '46,7 de 48,1 t', 'faltam 1,4 t'),
     ('Pet Care', 119, '5,4 de 4,6 t', ''), ('Positivação', 83, '40 de 48 clientes', '8 sem compra')]
FQ = [('até 15', 20), ('16–30', 23), ('31–45', 1), ('46–60', 0), ('60+', 0)]
MIX, MIXR, FREQ, NOVO = '163,5', '36,1', 17, 4


def tone(p, pos=False):
    if pos: return '#16181d'
    return '#0f9d6b' if p >= 100 else '#c98a00' if p >= 80 else '#d64545'


BASE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0}body{font:14px/1.35 Inter,system-ui,sans-serif;color:#16181d;background:#f4f2ec;font-feature-settings:'tnum'}
.ph{height:844px;display:flex;flex-direction:column;overflow:hidden}.sc{flex:1;padding:18px 18px 12px;display:flex;flex-direction:column;gap:12px;min-height:0}
.hd h1{font-size:24px;font-weight:800;letter-spacing:-.03em}.hd p{font-size:12.5px;color:#8a8c94;margin-top:2px}
.hero{background:#16181d;color:#fff;border-radius:22px;padding:16px 16px 15px;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;right:-50px;top:-60px;width:170px;height:170px;border-radius:50%;background:radial-gradient(circle,rgba(255,192,0,.22),transparent 70%)}
.hero>*{position:relative;z-index:1}
.cap{font-size:11px;font-weight:800;letter-spacing:.12em;color:#9fa1a9;text-transform:uppercase}
.tabs{display:flex;gap:3px;background:rgba(255,255,255,.07);border-radius:11px;padding:3px;margin:10px 0 8px}
.tabs b{flex:1;text-align:center;font-size:12px;font-weight:700;color:#9fa1a9;padding:5px 0;border-radius:8px}.tabs b.on{background:#ffc000;color:#16181d}
.big{display:flex;align-items:baseline;gap:10px}.big b{font-size:46px;font-weight:900;letter-spacing:-.045em;color:#ffc000;line-height:1}.big span{font-size:13px;color:#c9cad0}
.trk{height:6px;border-radius:99px;background:rgba(255,255,255,.12);margin:12px 0 9px;position:relative}.trk i{position:absolute;left:0;top:0;bottom:0;border-radius:99px;background:#ffc000}
.leg{display:flex;justify-content:space-between;font-size:12px;color:#9fa1a9}.leg em{font-style:normal;color:#fff;font-weight:700}.leg .ok{color:#5fe0a8;font-weight:800}
.nav{display:grid;grid-template-columns:repeat(5,1fr);background:#fff;padding:9px 6px 18px;border-top:1px solid #ece9e1}
.nav div{display:flex;flex-direction:column;align-items:center;gap:3px;font-size:10.5px;font-weight:600;color:#6b6d75}
.nav span{width:38px;height:28px;border-radius:11px;display:grid;place-items:center;font-size:15px;background:#f3f1ea}
.nav .on span{background:#16181d}.nav .mid span{background:#ffc000;width:46px;height:38px;margin-top:-12px;box-shadow:0 6px 14px -6px rgba(201,138,0,.8)}.nav .mid{color:#16181d;font-weight:800}
.card{background:#fff;border-radius:20px;box-shadow:0 1px 0 rgba(0,0,0,.04),0 10px 24px -18px rgba(0,0,0,.35)}
.mut{color:#8a8c94}
%CSS%
</style></head><body><div class="ph"><div class="sc">
<div class="hd"><h1>Olá, Fabiana</h1><p>Dezembro · faltam 10 dias úteis · dados de 17/12</p></div>
<div class="hero"><div class="cap">Volume geral</div><div class="tabs"><b>Out</b><b>Nov</b><b class="on">Dez</b><b>4º tri</b></div>
<div class="big"><b>115%</b><span>vendido de 145,0 t</span></div><div class="trk"><i style="width:100%"></i></div>
<div class="leg"><span>faturado <em>163,0 t</em> · carteira <em>3,3 t</em></span><span class="ok">✓ batido</span></div>
<div class="leg" style="margin-top:4px"><span>com o excedente do tri <em style="color:#5fe0a8">133%</em></span></div></div>
%BODY%
</div><div class="nav"><div class="on"><span>🏠</span>Início</div><div><span>🛒</span>Mês atual</div><div class="mid"><span>🔎</span>Clientes</div><div><span>🎯</span>Campanhas</div><div><span>⭐</span>Star Max</div></div></div></body></html>"""


def fq_bars(h=40, w=14, gap=6, lbl=True):
    mx = max(v for _, v in FQ)
    cols = ['#0f9d6b', '#0f9d6b', '#c98a00', '#e0782a', '#d64545']
    out = f'<div class="fqb" style="display:flex;align-items:flex-end;gap:{gap}px;height:{h + 16 + (16 if lbl else 0)}px;margin-top:8px">'
    for (n, v), c in zip(FQ, cols):
        out += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:3px;flex:1">'
                f'<small style="font-size:10px;font-weight:800">{v}</small>'
                f'<i style="display:block;width:{w}px;height:{max(v / mx * h, 2):.0f}px;border-radius:4px;background:{c}"></i>'
                + (f'<span style="font-size:9px;color:#8a8c94;white-space:nowrap">{n}</span>' if lbl else '') + '</div>')
    return out + '</div>'


OP = {}

# 1 — Lista: um cartão branco com 4 linhas (nome, barra fina, %); rodapé com mix e frequência
rows = ''.join(f'<div class="r"><div class="t"><b>{n}</b><span class="mut">{d}{" · " + g if g else ""}</span></div>'
               f'<div class="p" style="color:{tone(p, n == "Positivação")}">{p}%</div>'
               f'<div class="bar"><i style="width:{min(p, 100)}%;background:{tone(p) if n != "Positivação" else "#16181d"}"></i></div></div>' for n, p, d, g in K)
OP['1_lista'] = dict(css="""
.lst{padding:6px 16px;flex:1;display:flex;flex-direction:column;justify-content:space-around}.r{display:grid;grid-template-columns:1fr auto;column-gap:10px;padding:11px 0;border-top:1px solid #f0ede6}.r:first-child{border-top:0}
.r .t b{display:block;font-size:14px;font-weight:700}.r .t span{font-size:11.5px}.r .p{font-size:22px;font-weight:900;letter-spacing:-.03em;align-self:center}
.r .bar{grid-column:1/-1;height:4px;border-radius:99px;background:#efece5;margin-top:8px;position:relative}.r .bar i{position:absolute;left:0;top:0;bottom:0;border-radius:99px}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px}.duo .card{padding:14px 14px}.duo b.n{font-size:24px;font-weight:900;letter-spacing:-.03em;display:block;line-height:1.1}.duo .l{font-size:11.5px}
""", body=f'<div class="card lst">{rows}</div><div class="duo"><div class="card"><b class="n">{MIX}</b><div class="l mut">itens por cliente</div><div class="l" style="margin-top:6px">Regional <b>{MIXR}</b></div></div>'
          f'<div class="card"><b class="n">{FREQ} <span style="font-size:12px;font-weight:600;color:#8a8c94">dias</span></b><div class="l mut">entre compras</div>{fq_bars(26, 12, 6, True)}</div></div>')

# 2 — Grade suave: 4 blocos brancos só com nome, % e barra fina; faixa inferior com mix e frequência
tiles = ''.join(f'<div class="card tl"><div class="nm">{n}</div><div class="pc" style="color:{tone(p, n == "Positivação")}">{p}%</div>'
                f'<div class="bar"><i style="width:{min(p, 100)}%;background:{tone(p) if n != "Positivação" else "#16181d"}"></i></div>'
                f'<div class="sb mut">{g or d}</div></div>' for n, p, d, g in K)
OP['2_grade'] = dict(css="""
.gr{display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:10px;flex:1}.tl{display:flex;flex-direction:column;justify-content:center}.tl{padding:13px 14px 12px}.tl .nm{font-size:12.5px;font-weight:700;color:#4a4c55}
.tl .pc{font-size:40px;font-weight:900;letter-spacing:-.045em;line-height:1;margin:8px 0 10px}.tl .bar{height:4px;border-radius:99px;background:#efece5;position:relative}.tl .bar i{position:absolute;left:0;top:0;bottom:0;border-radius:99px}
.tl .sb{font-size:11px;margin-top:7px}
.ft{display:grid;grid-template-columns:1fr 1px 1.25fr;gap:14px;padding:14px 16px;align-items:center}.ft .sep{background:#ece9e1;height:80%}
.ft b.n{font-size:26px;font-weight:900;letter-spacing:-.04em;line-height:1;display:block}.ft .l{font-size:11.5px}
""", body=f'<div class="gr">{tiles}</div><div class="card ft"><div><b class="n">{MIX}</b><div class="l mut">itens por cliente</div><div class="l">Regional <b>{MIXR}</b></div></div><div class="sep"></div>'
          f'<div><div class="l mut"><b style="font-size:18px;color:#16181d">{FREQ}</b> dias entre compras</div>{fq_bars(30, 14, 6)}</div></div>')

# 3 — Painel único: tudo num cartão branco, colunas tipográficas, sem barras extras
cols = ''.join(f'<div class="c"><div class="pc" style="color:{tone(p, n == "Positivação")}">{p}%</div><div class="nm">{n}</div><div class="sb mut">{g or "✓ coberto" if n != "Positivação" else g}</div></div>' for n, p, d, g in K)
OP['3_painel'] = dict(css="""
.pn{padding:18px 16px 16px;flex:1;display:flex;flex-direction:column;justify-content:space-between}.cap2{font-size:11px;font-weight:800;letter-spacing:.12em;color:#8a8c94;text-transform:uppercase;margin-bottom:12px}
.cols{display:grid;grid-template-columns:1fr 1fr;row-gap:16px;column-gap:14px}.c{border-left:3px solid #efece5;padding-left:10px}
.c .pc{font-size:36px;font-weight:900;letter-spacing:-.045em;line-height:1}.c .nm{font-size:12.5px;font-weight:700;margin-top:4px}.c .sb{font-size:11px;margin-top:1px}
.hr{height:1px;background:#efece5;margin:16px 0 14px}.row{display:flex;justify-content:space-between;align-items:flex-end;gap:12px}
.row b.n{font-size:26px;font-weight:900;letter-spacing:-.04em;line-height:1}
""", body=f'<div class="card pn"><div class="cap2">Linhas do mês</div><div class="cols">{cols}</div><div class="hr"></div>'
          f'<div class="row"><div><b class="n">{MIX}</b><div class="mut" style="font-size:11.5px">itens por cliente · Regional <b style="color:#16181d">{MIXR}</b></div></div>'
          f'<div style="text-align:right"><b class="n">{FREQ}</b><div class="mut" style="font-size:11.5px">dias entre compras</div></div></div>'
          f'<div style="margin-top:10px">{fq_bars(46, 26, 12)}</div></div>')

# 4 — Anéis: 4 anéis de progresso numa linha; mix e frequência abaixo
def ring(p, c, sz=70, st=7):
    r = (sz - st) / 2; L = 2 * 3.14159 * r; f = min(p, 100) / 100 * L
    return (f'<svg width="{sz}" height="{sz}" viewBox="0 0 {sz} {sz}"><circle cx="{sz/2}" cy="{sz/2}" r="{r}" fill="none" stroke="#efece5" stroke-width="{st}"/>'
            f'<circle cx="{sz/2}" cy="{sz/2}" r="{r}" fill="none" stroke="{c}" stroke-width="{st}" stroke-linecap="round" stroke-dasharray="{f:.1f} {L:.1f}" transform="rotate(-90 {sz/2} {sz/2})"/>'
            f'<text x="50%" y="54%" text-anchor="middle" dominant-baseline="middle" font-size="17" font-weight="900" fill="#16181d">{p}%</text></svg>')
rings = ''.join(f'<div class="rg">{ring(p, tone(p) if n != "Positivação" else "#16181d")}<b>{n.replace("Fórmula Natural","F. Natural")}</b><span class="mut">{g or "coberto" if n != "Positivação" else g}</span></div>' for n, p, d, g in K)
OP['4_aneis'] = dict(css="""
.rgs{display:grid;grid-template-columns:repeat(4,1fr);padding:16px 6px 14px;flex:1;align-items:center}.rg{display:flex;flex-direction:column;align-items:center;gap:5px;text-align:center}
.rg b{font-size:11.5px;font-weight:700}.rg span{font-size:10px;margin-top:-3px}
.duo{display:grid;grid-template-columns:1fr 1.25fr;gap:10px;flex:1}.duo .card{padding:16px 14px;display:flex;flex-direction:column;justify-content:center}.duo b.n{font-size:26px;font-weight:900;letter-spacing:-.04em;line-height:1;display:block}.duo .l{font-size:11.5px}
""", body=f'<div class="card rgs">{rings}</div><div class="duo"><div class="card"><b class="n">{MIX}</b><div class="l mut">itens por cliente</div><div class="l" style="margin-top:4px">Regional <b>{MIXR}</b></div></div>'
          f'<div class="card"><div class="l mut"><b style="font-size:20px;color:#16181d">{FREQ}</b> dias entre compras</div>{fq_bars(56, 14, 5)}</div></div>')

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    for k, o in OP.items():
        html = BASE.replace('%CSS%', o['css']).replace('%BODY%', o['body'])
        open(f'/home/claude/work/design/limpo_{k}.html', 'w').write(html)
        pg.set_content(html); pg.wait_for_timeout(1200)
        over = pg.evaluate("(()=>{const s=document.querySelector('.sc');return s.scrollHeight-s.clientHeight})()")
        pg.screenshot(path=f'/home/claude/work/design/limpo_{k}.png'); print(k, 'sobra' if over <= 0 else f'ESTOURA {over}px')
    b.close()
