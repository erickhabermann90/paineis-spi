#!/usr/bin/env python3
"""Print PEDIDOS DA SEMANA: % do objetivo 4º tri (faturado + não faturado), previsão de entrada de pedidos e
entrada de pedidos por dia (segunda a sexta).

Uso: python3 tools/semana.py <pasta do extrato> <AAAA-MM-DD da atualização> <saída.png>
- Total do RC = faturado out–dez + peso não faturado (mesma conta do Acompanhamento 4º tri).
- A cada atualização grava uma foto do total por RC em tools/semana.json (snap[data]).
- Entrada do dia D = total na atualização seguinte − total na atualização do dia D
  (os dados da manhã vêm até o dia anterior). Ex.: segunda = foto de terça − foto de segunda.
- Previsão da semana: tools/semana.json → previsao {nome: kg} (informada pelo Erick; vale para a semana de 'inicio').
"""
import json, os, sys, datetime

T = os.path.dirname(os.path.abspath(__file__))
ext, data, saida = sys.argv[1], sys.argv[2], sys.argv[3]
hoje = datetime.date.fromisoformat(data)
rcs = json.load(open(os.path.join(T, 'rcs.json')))
metas = json.load(open(os.path.join(T, 'metas4t.json')))
extra = json.load(open(os.path.join(T, 'acomp4t.json')))
q4m = json.load(open(os.path.join(T, 'q4_mensal.json')))
flash = {r[0].strip('*'): r for r in json.load(open(os.path.join(ext, 'out.json')))['flash']}
SP = os.path.join(T, 'semana.json')
sem = json.load(open(SP)) if os.path.exists(SP) else {}

MESES = {10: 'out', 11: 'nov', 12: 'dez'}
mes_atual = hoje.month if hoje.month in MESES else 12
fechados = [m for m in (10, 11, 12) if m < mes_atual]
somar = extra.get('somar', {})

def totais():
    alvo = {cod: m['objetivo'] for cod, m in metas.items() if not rcs.get(cod, {}).get('pausado')}
    for e in extra['rcs']: alvo[e['cod']] = e['objetivo']
    out = {}
    for cod, obj in alvo.items():
        nome_bi = rcs[cod]['nome'] if cod in rcs else next(e['nome_bi'] for e in extra['rcs'] if e['cod'] == cod)
        rotulo = next((e['nome'] for e in extra['rcs'] if e['cod'] == cod), nome_bi)
        if somar and cod in somar.values(): rotulo += ' (+ MARCELO)'
        origem = [cod] + [k for k, v in somar.items() if v == cod]
        fech = sum(sum(q4m.get(MESES[m], {}).get(c, {}).values()) for m in fechados for c in origem)
        f = flash[nome_bi]; fat, cart = f[2], f[3]
        for k in origem[1:]:
            fp = flash.get(rcs[k]['nome'])
            if fp: fat += fp[2]; cart += fp[3]
        out[rotulo] = {'obj': obj, 'total': fech + fat + cart}
    return out

R = totais()
# semana corrente (segunda-feira); na segunda de manhã ainda é a semana anterior (dados até domingo)
ref = hoje - datetime.timedelta(days=1)            # os dados da manhã vão até o dia anterior
seg = ref - datetime.timedelta(days=ref.weekday())
if sem.get('inicio') != seg.isoformat():          # semana nova: previsão em branco até o Erick informar
    sem = {'inicio': seg.isoformat(), 'previsao': {}, 'snap': {k: v for k, v in sem.get('snap', {}).items() if k >= seg.isoformat()}}
sem.setdefault('snap', {})[data] = {k: v['total'] for k, v in R.items()}
json.dump(sem, open(SP, 'w'), ensure_ascii=False, indent=1)

dias = [seg + datetime.timedelta(days=i) for i in range(5)]
snaps = sorted(sem['snap'])
def entrada(d):  # foto da manhã do dia útil seguinte − foto da manhã do dia d
    a = d.isoformat()
    if a not in sem['snap']: return None
    prox = [s for s in snaps if s > a]
    if not prox: return None
    s0, s1 = sem['snap'][a], sem['snap'][prox[0]]
    return {k: s1.get(k, 0) - s0.get(k, 0) for k in s0}
ent = [entrada(d) for d in dias]

n = lambda v: f'{round(v):,}'.replace(',', '.')
p = lambda v, d=2: f'{v * 100:.{d}f}%'.replace('.', ',')
nomes = sorted(R)
prev = sem.get('previsao', {})
PT = json.load(open(os.path.join(T, 'plano_tri.json')))['plano'] if os.path.exists(os.path.join(T, 'plano_tri.json')) else {}
DS = ['SEG', 'TER', 'QUA', 'QUI', 'SEX']
th2 = ''.join(f'<th>{DS[i]}<br><small>{d.strftime("%d/%m")}</small></th>' for i, d in enumerate(dias))
def gapc(g):
    if g is None: return '<td>—</td>'
    return f'<td class="b red">{n(g)}</td>' if g > 0 else '<td class="b grn">✓ 0</td>'
def cor(v): return 'grn' if v >= 1 else ('amb' if v >= 0.8 else 'red')
linhas = ''
G = {'obj': 0, 'total': 0, 'prev': 0, 'dias': [0] * 5, 'sem': 0, 'min': 0}
for nm in nomes:
    r = R[nm]; pv = prev.get(nm); tot_sem = sum(e.get(nm, 0) for e in ent if e)
    G['obj'] += PT.get(nm, r['obj']); G['total'] += r['total']; G['prev'] += pv or 0; G['sem'] += tot_sem
    cels = ''
    for i, e in enumerate(ent):
        if e is None: cels += '<td class="vz"></td>'
        else: v = e.get(nm, 0); G['dias'][i] += v; cels += f'<td>{n(v)}</td>'
    pc = r['total'] / PT.get(nm, r['obj'])  # % do Plano Performance do trimestre
    base = sem['snap'].get(dias[0].isoformat(), {}).get(nm, r['total'])  # total no início da semana (foto da segunda)
    mn = max(PT[nm] - base, 0) if nm in PT else None; G['min'] += mn or 0
    linhas += (f'<tr><td class="l">{nm}</td><td class="b {cor(pc)}">{p(pc)}</td><td>{n(pv) if pv is not None else "—"}</td><td class="b {"grn" if mn == 0 else ""}">{("✓ 0" if mn == 0 else n(mn)) if mn is not None else "—"}</td>{cels}'
               f'<td class="b">{n(tot_sem)}</td>{gapc(mn - tot_sem if mn is not None else None)}</tr>')
gc = ''.join('<td class="vz"></td>' if ent[i] is None else f'<td>{n(G["dias"][i])}</td>' for i in range(5))
linhas += (f'<tr class="g"><td class="l">GERAL</td><td>{p(G["total"] / G["obj"], 0)}</td><td>{n(G["prev"])}</td><td>{n(G["min"])}</td>{gc}'
           f'<td>{n(G["sem"])}</td><td>{n(max(G["min"] - G["sem"], 0))}</td></tr>')
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin: 0; background: #fff; font-family: "Liberation Sans", Arial, Helvetica, sans-serif; color: #000; }}
.w {{ display: inline-block; padding: 6px; }}
table {{ border-collapse: collapse; font-size: 15px; border: 2px solid #000; }}
td, th {{ border: 1px solid #000; padding: 4px 10px; text-align: right; white-space: nowrap; }}
th {{ background: #ffc000; font-weight: 700; text-align: center; }} th small {{ font-weight: 400; }}
.l {{ text-align: left; }} .b {{ font-weight: 700; }}
.tit th {{ font-size: 16px; }}
.red {{ color: #c00000; }} .amb {{ color: #b8860b; }} .grn {{ color: #00703c; }}
td.vz {{ background: #fafafa; }}
tr.g td {{ background: #ffc000; font-weight: 700; }} tr.g td.l {{ text-align: center; }}
.rod {{ font-size: 12px; color: #444; margin-top: 4px; line-height: 1.45; }}
</style></head><body><div class="w" id="w"><table>
<tr class="tit"><th colspan="11">PEDIDOS DA SEMANA · {dias[0].strftime("%d/%m")} A {dias[4].strftime("%d/%m")}</th></tr>
<tr><th class="l" rowspan="2">REPRESENTANTE</th><th rowspan="2">% PLANO<br>PERF. 4º TRI</th><th rowspan="2">PREVISÃO<br>SEMANA</th><th rowspan="2">MÍNIMO<br>ESPERADO<br>DA SEMANA</th><th colspan="5">ENTRADA DE PEDIDOS (KG)</th><th rowspan="2">TOTAL<br>SEMANA</th><th rowspan="2">GAP DA<br>SEMANA</th></tr>
<tr>{th2}</tr>{linhas}</table>
<div class="rod">Atualizado em {hoje.strftime("%d/%m/%y")} · % plano perf. 4º tri = (faturado out–dez + peso não faturado) ÷ Plano Performance do trimestre (out+nov+dez)<br>Mínimo esperado da semana = Plano Performance do trimestre (out+nov+dez) − faturado − não faturado no início da semana (fixo na semana)<br>Gap da semana = mínimo esperado da semana − total da semana (✓ = mínimo atingido) · 
Entrada do dia = variação de faturado + não faturado de um dia para o outro (pedidos cancelados descontam) · Wilian com objetivo do Marcelo</div></div></body></html>'''
open(os.path.splitext(saida)[0] + '.html', 'w').write(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1700, 'height': 800}, device_scale_factor=2)
    pg.set_content(html); pg.locator('#w').screenshot(path=saida); b.close()
print('semana', dias[0], '| fotos', snaps, '| dias com entrada', [DS[i] for i, e in enumerate(ent) if e])
for nm in nomes: print('%-34s %6.1f%% prev %s' % (nm, R[nm]['total'] / R[nm]['obj'] * 100, prev.get(nm)))
