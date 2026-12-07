#!/usr/bin/env python3
"""Acompanhamento individual por RC (um PNG por representante, para mandar no WhatsApp).

Uso: python3 tools/individual.py <pasta do extrato> <AAAA-MM-DD> <pasta de saída>
- Realizado = faturado + peso não faturado (regra do fechamento).
- Mês: Plano Performance do mês (out.json → plano; Wilian com o do Marcelo; Star Max = objetivo da página Gerentes e Gestores).
- 4º tri: Plano Performance do trimestre (tools/plano_tri.json) e, quando for diferente, o Plano de Pouso
  (objetivo do 4º tri da reunião: tools/metas4t.json / acomp4t.json).
- Faturado de meses fechados: tools/q4_mensal.json; mês vigente: out.json → flash.
"""
import json, os, sys, datetime, re

T = os.path.dirname(os.path.abspath(__file__))
ext, data, saida = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(saida, exist_ok=True)
hoje = datetime.date.fromisoformat(data)
rcs = json.load(open(os.path.join(T, 'rcs.json')))
metas = json.load(open(os.path.join(T, 'metas4t.json')))
extra = json.load(open(os.path.join(T, 'acomp4t.json')))
q4m = json.load(open(os.path.join(T, 'q4_mensal.json')))
PT = json.load(open(os.path.join(T, 'plano_tri.json')))['plano']
out = json.load(open(os.path.join(ext, 'out.json')))
flash = {r[0].strip('*'): r for r in out['flash']}
plano = {r[0]: r[1] for r in out['plano']}
MES_NOME = {10: 'OUTUBRO', 11: 'NOVEMBRO', 12: 'DEZEMBRO'}
MESES = {10: 'out', 11: 'nov', 12: 'dez'}
mes_atual = hoje.month if hoje.month in MESES else 12
fechados = [m for m in (10, 11, 12) if m < mes_atual]
somar = extra.get('somar', {})

n = lambda v: f'{round(v):,}'.replace(',', '.')
p = lambda v: f'{v * 100:.1f}%'.replace('.', ',')
def cor(v): return '#00703c' if v >= 1 else ('#b8860b' if v >= 0.8 else '#c00000')

alvo = {cod: m['objetivo'] for cod, m in metas.items() if not rcs.get(cod, {}).get('pausado')}
for e in extra['rcs']: alvo[e['cod']] = e['objetivo']
cards = []
for cod, obj4t in alvo.items():
    nome_bi = rcs[cod]['nome'] if cod in rcs else next(e['nome_bi'] for e in extra['rcs'] if e['cod'] == cod)
    rotulo = next((e['nome'] for e in extra['rcs'] if e['cod'] == cod), nome_bi)
    origem = [cod] + [k for k, v in somar.items() if v == cod]
    fech = sum(sum(q4m.get(MESES[m], {}).get(c, {}).values()) for m in fechados for c in origem)
    fat = cart = 0; obj_mes = 0
    for c in origem:
        nb = rcs[c]['nome'] if c in rcs else nome_bi
        f = flash.get(nb)
        if f: fat += f[2]; cart += f[3]
        obj_mes += plano.get(nb, 0)
    if not obj_mes: obj_mes = flash[nome_bi][1]  # Star Max: objetivo da página Gerentes e Gestores
    tot_mes = fat + cart; tot_tri = fech + tot_mes
    chave_pt = rotulo + (' (+ MARCELO)' if len(origem) > 1 else '')
    pt = PT.get(chave_pt) or PT.get(rotulo)
    # fechamento do ano se atingir o Plano de Pouso: kg 2026 até hoje (faturado + não faturado) + o que falta para o Pouso, contra 2025 inteiro
    k25 = sum(x[3] for x in out['fam'] if x[0] in origem); k26 = sum(x[2] + (x[6] if len(x) > 6 else 0) for x in out['fam'] if x[0] in origem)
    fecha = k26 + max(obj4t - tot_tri, 0)
    cresc = (f'<br><small>Se atingir: 2026 fecha em {n(fecha)} kg · {"+" if fecha >= k25 else ""}{p(fecha / k25 - 1)} '
             f'({"+" if fecha >= k25 else "−"}{n(abs(fecha - k25))} kg) vs 2025 ({n(k25)} kg)</small>') if k25 else ''
    linhas = [('Plano Performance · ' + MES_NOME[mes_atual].capitalize(), obj_mes, tot_mes), ('Plano Performance · 4º tri', pt, tot_tri)]
    if cod in metas and obj4t and pt and round(obj4t) != round(pt):  # Star Max (fora de metas4t) não tem Plano de Pouso
        linhas.append(('Plano de Pouso · 4º tri' + cresc, obj4t, tot_tri))
    elif cod in metas and cresc:
        linhas[1] = ('Plano Performance · 4º tri <small>(= Plano de Pouso)</small>' + cresc, pt, tot_tri)
    nome_exib = rotulo.title().replace(' Da ', ' da ').replace(' Dos ', ' dos ').replace(' De ', ' de ')
    if len(origem) > 1: nome_exib += ' (+ carteira Marcelo)'
    trs = ''
    for lab, o, r in linhas:
        at = r / o if o else 0; gap = max(o - r, 0)
        trs += (f'<tr><td class="l">{lab}</td><td>{n(o)}</td><td>{n(r)}</td>'
                f'<td class="b" style="color:{cor(at)}">{p(at)}</td>'
                f'<td class="b" style="color:{"#00703c" if gap == 0 else "#c00000"}">{"✓ atingido" if gap == 0 else n(gap)}</td></tr>')
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin: 0; background: #fff; font-family: "Liberation Sans", Arial, Helvetica, sans-serif; color: #000; }}
.w {{ display: inline-block; padding: 8px; }}
table {{ border-collapse: collapse; font-size: 17px; border: 2px solid #000; }}
td, th {{ border: 1px solid #000; padding: 7px 14px; text-align: right; white-space: nowrap; }}
th {{ background: #ffc000; font-weight: 700; text-align: center; }}
.tit th {{ font-size: 19px; text-align: left; }} .tit small {{ font-weight: 400; font-size: 14px; }}
.l {{ text-align: left; font-weight: 700; }} .l small {{ font-weight: 400; font-size: 14px; color: #00703c; }} .b {{ font-weight: 700; }}
.cmp td {{ background: #fff8e1; font-size: 15px; text-align: left; }}
.rod {{ font-size: 12px; color: #444; margin-top: 5px; line-height: 1.45; }}
</style></head><body><div class="w" id="w"><table>
<tr class="tit"><th colspan="5">ACOMPANHAMENTO · {nome_exib.upper()}<br><small>atualizado em {hoje.strftime("%d/%m/%y")}</small></th></tr>
<tr><th style="text-align:left">OBJETIVO</th><th>OBJETIVO (KG)</th><th>REALIZADO (KG)</th><th>ATINGIMENTO</th><th>GAP (KG)</th></tr>
{trs}
<tr class="cmp"><td colspan="5">{MES_NOME[mes_atual].capitalize()}: faturado <b>{n(fat)} kg</b> + não faturado <b>{n(cart)} kg</b> · 4º tri: out–{MESES[mes_atual]} faturado <b>{n(fech + fat)} kg</b> + não faturado <b>{n(cart)} kg</b></td></tr>
</table>
<div class="rod">Realizado = faturado + peso não faturado · Gap = objetivo − realizado</div></div></body></html>'''
    slug = re.sub(r'[^a-z]+', '_', rotulo.lower()).strip('_')
    cards.append((slug, html, rotulo, [(lab, o, r) for lab, o, r in linhas]))

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 600}, device_scale_factor=2)
    for slug, html, rotulo, linhas in cards:
        pg.set_content(html); pg.locator('#w').screenshot(path=os.path.join(saida, f'acomp_{slug}.png'))
        print(f'{rotulo:36s} ' + ' | '.join(f'{re.sub("<[^>]+>", " ", lab)}: {n(r)}/{n(o)} {p(r / o if o else 0)}' for lab, o, r in linhas))
    b.close()
