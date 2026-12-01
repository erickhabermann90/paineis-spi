#!/usr/bin/env python3
"""BI "modo acelerado" de fechamento (dezembro): uma tela só, voltada para a ação.
Uso: python3 tools/bi2027/acelerado.py <pasta_extrato> <AAAA-MM-DD> <cód RC> <saída.html> [tema: laranja|semaforo]
Blocos: dezembro (faturado, não faturado, falta) · ritmo por dia útil · 4º tri · minha semana · clientes para ligar hoje · Prime quase lá.
Sem ranking, sem menção a mínimo/acelerador/80% (regras do contrato PJ)."""
import json, os, sys, datetime

B = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(B)
ext, data, COD, saida = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
tema = sys.argv[5] if len(sys.argv) > 5 else 'laranja'
hoje = datetime.date.fromisoformat(data)
L = lambda p: json.load(open(p))
rcs = L(os.path.join(T, 'rcs.json')); nome_bi = rcs[COD]['nome']
clients = [x for x in L(os.path.join(ext, 'clients.json')) if str(x[0]) == COD]
inat = set(L(os.path.join(T, 'inativos.json'))['clientes'])
out = L(os.path.join(ext, 'out.json'))
plano = {r[0]: r for r in L(os.path.join(T, 'plano_mes.json'))['plano']}
metas = L(os.path.join(T, 'metas4t.json')); q4m = L(os.path.join(T, 'q4_mensal.json'))
sem = L(os.path.join(T, 'semana.json')); PT = L(os.path.join(T, 'plano_tri.json'))['plano']
IT = L(os.path.join(T, 'itens.json')); IP = IT['produtos']

FERIADOS = {datetime.date(2026, 12, 25)}
fim = datetime.date(hoje.year, 12, 31)
du = sum(1 for i in range((fim - hoje).days + 1) if (hoje + datetime.timedelta(days=i)).weekday() < 5 and hoje + datetime.timedelta(days=i) not in FERIADOS)

obj = plano[nome_bi][1]
fat = sum(x[6] for x in clients); cart = sum(x[7] for x in clients)
falta = max(obj - fat - cart, 0)
somar = [k for k, v in L(os.path.join(T, 'acomp4t.json')).get('somar', {}).items() if v == COD]
o4 = metas[COD]['objetivo']
r4 = sum(sum(q4m.get(m, {}).get(c, {}).values()) for m in ('out', 'nov') for c in [COD] + somar) + fat + cart
rot = nome_bi + (' (+ MARCELO)' if somar else '')
base = sem['snap'].get(sem['inicio'], {}).get(rot); atual = sem['snap'][max(sem['snap'])].get(rot)
min_sem = max(PT[rot] - base, 0) if base is not None else None
entrou = (atual - base) if base is not None else 0

# clientes para ligar hoje: ativos, sem pedido em dezembro (nem faturado nem carteira), maior média 2026 primeiro
itens = {}
for c, i, kg in IT['linhas']: itens.setdefault(str(c), []).append((kg, IP[i]))
lig = []
for x in sorted([x for x in clients if str(x[1]) not in inat and x[6] == 0 and x[7] == 0 and x[11] > 0], key=lambda x: -x[11])[:12]:
    its = [p for _, p in sorted(itens.get(str(x[1]), []), reverse=True)[:5]]
    lig.append({'n': x[2], 'm': x[11], 'd': x[8], 'f': x[9], 'it': its})
# Prime quase lá: total da rede entre 60% e 99,9% do objetivo + 5%
prime = []
for r in out['reb']:
    if r[0].split(' - ')[0] != COD: continue
    o, re_ = r[2][0] * 1.05, r[2][1]
    if o and 0.6 <= re_ / o < 1: prime.append({'rede': r[1].split(' - ', 1)[1], 'pct': re_ / o, 'falta': o - re_})
prime.sort(key=lambda x: x['falta'])

D = {'nome': nome_bi.split()[0].title(), 'data': hoje.strftime('%d/%m'), 'du': du, 'obj': obj, 'fat': fat, 'cart': cart, 'falta': falta,
     'dia': falta / du if du else falta, 'o4': o4, 'r4': r4, 'min_sem': min_sem, 'entrou': entrou, 'lig': lig, 'prime': prime[:4]}
C = {'laranja': {'ac': '#ff7a1a', 'ac2': '#ffb547', 'ok': '#3ddc97', 'bad': '#ff7a1a', 'bg': '#141518', 'card': '#1e2024', 'ln': '#2c2f35'},
     'semaforo': {'ac': '#ff4d4f', 'ac2': '#ff8a80', 'ok': '#22c55e', 'bad': '#ff4d4f', 'bg': '#121316', 'card': '#1c1e22', 'ln': '#2a2d33'}}[tema]

html = '''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>Fechamento acelerado</title><style>
:root{--ac:%(ac)s;--ac2:%(ac2)s;--ok:%(ok)s;--bad:%(bad)s;--bg:%(bg)s;--card:%(card)s;--ln:%(ln)s;--tx:#f4f4f5;--mut:#9a9ca3}
*{box-sizing:border-box;margin:0}body{background:var(--bg);color:var(--tx);font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;-webkit-font-smoothing:antialiased}
.w{max-width:480px;margin:0 auto;padding:18px 16px 40px;display:flex;flex-direction:column;gap:12px}
.top{display:flex;justify-content:space-between;align-items:flex-end}.top h1{font-size:22px;font-weight:800;letter-spacing:-.01em}.top small{display:block;color:var(--mut);font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase}
.cd{background:linear-gradient(135deg,var(--ac),var(--ac2));color:#16181d;border-radius:18px;padding:14px 16px;display:flex;align-items:center;gap:14px;box-shadow:0 12px 28px -14px var(--ac)}
.cd b{font-size:44px;font-weight:900;line-height:1;font-variant-numeric:tabular-nums}.cd span{font-weight:700;font-size:15px;line-height:1.25}.cd span small{display:block;font-weight:600;opacity:.75;font-size:12px}
.c{background:var(--card);border:1px solid var(--ln);border-radius:16px;padding:14px 16px}
.h{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);font-weight:700;margin-bottom:8px;display:flex;justify-content:space-between}
.big{font-size:34px;font-weight:900;font-variant-numeric:tabular-nums;letter-spacing:-.02em}.big small{font-size:14px;color:var(--mut);font-weight:600;margin-left:4px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}.g3 div{background:rgba(255,255,255,.04);border-radius:10px;padding:8px}.g3 small{display:block;color:var(--mut);font-size:11px;font-weight:600}.g3 b{font-size:16px;font-variant-numeric:tabular-nums}
.bar{height:10px;border-radius:6px;background:rgba(255,255,255,.08);overflow:hidden;margin-top:10px;display:flex}.bar i{display:block;height:100%%}
.f1{background:var(--ok)}.f2{background:repeating-linear-gradient(45deg,var(--ok) 0 6px,rgba(61,220,151,.45) 6px 12px)}
.note{color:var(--mut);font-size:12.5px;margin-top:8px;line-height:1.4}.note b{color:var(--tx)}
.ac{color:var(--ac)}.ok{color:var(--ok)}
.li{display:flex;align-items:center;gap:10px;padding:10px 0;border-top:1px solid var(--ln);cursor:pointer}.li:first-of-type{border-top:0}
.li .n{flex:1;min-width:0;font-weight:700;font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.li .n small{display:block;color:var(--mut);font-weight:600;font-size:11.5px}
.li .v{text-align:right;font-weight:800;font-variant-numeric:tabular-nums;font-size:15px}.li .v small{display:block;color:var(--mut);font-weight:600;font-size:11px}
.its{display:none;padding:0 0 10px;color:var(--mut);font-size:12px;line-height:1.55}.its.on{display:block}
.pr{display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-top:1px solid var(--ln);font-size:13.5px}.pr:first-of-type{border-top:0}.pr b{font-variant-numeric:tabular-nums}.pr>span:first-child{flex:1;min-width:0;padding-right:8px}.pr>span:last-child{white-space:nowrap}
.chip{font-size:11px;font-weight:800;padding:3px 8px;border-radius:99px;background:rgba(255,255,255,.08)}
.ft{text-align:center;color:var(--mut);font-size:11px;margin-top:4px}
</style></head><body><div class="w" id="app"></div>
<script>const D=%(D)s;
const f=n=>Math.round(n).toLocaleString('pt-BR'), pc=v=>Math.round(v*100)+'%%';
const d=D, pm=Math.min((d.fat)/d.obj,1)*100, pc2=Math.min((d.cart)/d.obj,1-Math.min(d.fat/d.obj,1))*100;
const p4f=Math.min(d.r4/d.o4,1)*100;
let h=`<div class="top"><div><small>Modo acelerado · fechamento</small><h1>${d.nome}</h1></div><small>dados de ${d.data}</small></div>
<div class="cd"><b>${d.du}</b><span>dias úteis para fechar o ano<small>até 31/12 · sem contar o Natal</small></span></div>
<div class="c"><div class="h"><span>Dezembro</span><span>objetivo ${f(d.obj)} kg</span></div>
<div class="big ${d.falta?'ac':'ok'}">${d.falta?f(d.falta):'✓ atingido'}<small>${d.falta?'kg faltam':''}</small></div>
<div class="bar"><i class="f1" style="width:${pm}%%"></i><i class="f2" style="width:${pc2}%%"></i></div>
<div class="g3"><div><small>Faturado</small><b>${f(d.fat)}</b></div><div><small>Não faturado</small><b>${f(d.cart)}</b></div><div><small>Por dia útil</small><b class="ac">${f(d.dia)}</b></div></div>
<div class="note">Para fechar dezembro: colocar <b>${f(d.dia)} kg por dia útil</b> até 31/12.</div></div>
<div class="c"><div class="h"><span>4º trimestre</span><span>${pc(d.r4/d.o4)}</span></div>
<div class="big">${d.o4>d.r4?f(d.o4-d.r4):'✓'}<small>${d.o4>d.r4?'kg para o objetivo do trimestre':'objetivo do trimestre atingido'}</small></div>
<div class="bar"><i class="f1" style="width:${p4f}%%"></i></div><div class="note">Faturado out–dez + não faturado: <b>${f(d.r4)}</b> de ${f(d.o4)} kg</div></div>`;
if(d.min_sem!==null){const g=Math.max(d.min_sem-d.entrou,0);
h+=`<div class="c"><div class="h"><span>Minha semana</span><span>${g?'gap '+f(g)+' kg':'✓ atingido'}</span></div>
<div class="g3"><div><small>Esperado</small><b>${f(d.min_sem)}</b></div><div><small>Já entrou</small><b class="ok">${f(d.entrou)}</b></div><div><small>Gap</small><b class="${g?'ac':'ok'}">${g?f(g):'✓ 0'}</b></div></div>
<div class="bar"><i class="f1" style="width:${d.min_sem?Math.min(d.entrou/d.min_sem,1)*100:100}%%"></i></div></div>`;}
h+=`<div class="c"><div class="h"><span>Ligar hoje</span><span>${d.lig.length} sem pedido em dezembro</span></div>`+
 d.lig.map((c,i)=>`<div class="li" onclick="document.getElementById('it${i}').classList.toggle('on')"><div class="n">${c.n}<small>${c.d} dias sem compra · compra a cada ${c.f||'—'} dias</small></div><div class="v">${f(c.m)}<small>kg/mês</small></div></div><div class="its" id="it${i}">${c.it.length?'Costuma comprar: '+c.it.join(' · '):'Sem itens nos últimos 12 meses'}</div>`).join('')+`<div class="note">Toque no cliente para ver os itens que ele costuma comprar.</div></div>`;
if(d.prime.length) h+=`<div class="c"><div class="h"><span>Prime · quase lá</span><span>falta para liberar</span></div>`+
 d.prime.map(r=>`<div class="pr"><span>${r.rede}</span><span><span class="chip">${pc(r.pct)}</span> <b class="ac">${f(r.falta)} kg</b></span></div>`).join('')+`<div class="note">Rebate só é liberado com o volume total da rede atingido.</div></div>`;
h+=`<div class="ft">Modo acelerado · prévia</div>`;
document.getElementById('app').innerHTML=h;</script></body></html>''' % dict(C, D=json.dumps(D, ensure_ascii=False))
open(saida, 'w').write(html)
print('acelerado', COD, '| du', du, '| falta dez', round(falta), '| ligar', len(lig), '| prime', len(prime))
