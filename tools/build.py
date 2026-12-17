"""Gera os painéis dos RCs a partir de um extrato do Power BI.

Uso: python3 tools/build.py <extrato_dir> <AAAA-MM-DD atualização> "<Mês AAAA>"
O extrato_dir precisa ter clients.json e out.json (formato do extrator).
Os endereços (slugs) de cada RC ficam fixos em tools/rcs.json.
"""
import json, os, secrets, sys, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, 'tools')
SITE = os.path.join(ROOT, 'site')
ext, atualizado, mes = sys.argv[1], sys.argv[2], sys.argv[3]
clients = json.load(open(os.path.join(ext, 'clients.json')))
out = json.load(open(os.path.join(ext, 'out.json')))
rcs = json.load(open(os.path.join(T, 'rcs.json')))

# Meta 4º tri (reunião): metas fixas por RC/cliente + histórico mensal out/nov/dez gravado a cada rodada
import datetime
metas4t = json.load(open(os.path.join(T, 'metas4t.json')))
hist_path = os.path.join(T, 'q4_mensal.json')
q4hist = json.load(open(hist_path)) if os.path.exists(hist_path) else {}
MESES = {'outubro': 'out', 'novembro': 'nov', 'dezembro': 'dez'}
mes_key = MESES.get(mes.split()[0].lower())
# fechamento do mês anterior (opcional): extrato_dir/mes_anterior.json = {"out"|"nov": [[cod_rc, cod_cliente, kg], ...]}
ant = os.path.join(ext, 'mes_anterior.json')
if os.path.exists(ant):
    for k, linhas in json.load(open(ant)).items():
        q4hist[k] = {}
        for rc_, cli_, kg_ in linhas:
            q4hist[k].setdefault(rc_, {})[cli_] = kg_
if mes_key:
    q4hist[mes_key] = {}
    for x in clients:
        q4hist[mes_key].setdefault(x[0], {})[x[1]] = x[6]
    json.dump(q4hist, open(hist_path, 'w'), ensure_ascii=False)
hoje = datetime.date.fromisoformat(atualizado)
meses_rest = max(12 - hoje.month + 1, 0) if hoje.month >= 10 else 3
# meses do ano já fechados (o mês do painel conta como fechado só se não for o mês corrente)
mes_painel = ['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'].index(mes.split()[0].lower()) + 1
meses_fechados = mes_painel if mes_painel < hoje.month else mes_painel - 1

# código do RC -> nome, a partir das linhas de rebate e do histórico
nomes = {}
for r in out['reb']:
    c, n = r[0].split(' - ', 1); nomes[c] = n
plano = {p[0]: p for p in out['plano']}
flash = {f[0]: f for f in out['flash']}
cod_por_nome = {}
for c, n in nomes.items(): cod_por_nome[n] = c
for c in {x[0] for x in clients}:
    pass

def slugify(n):
    return re.sub(r'[^a-z]', '', n.split()[0].lower())

# todos os RCs do Plano Performance
alvo = []
for nome in plano:
    cod = next((c for c, v in rcs.items() if v['nome'] == nome), None) or cod_por_nome.get(nome)
    if cod is None:
        # procura pelo nome no extrato de clientes não é possível; usa mapa fixo
        raise SystemExit(f'Sem código para {nome}: adicione em tools/rcs.json')
    if cod not in rcs:
        rcs[cod] = {'nome': nome, 'slug': f'{slugify(nome)}-{secrets.token_hex(3)}'}
    alvo.append(cod)
json.dump(rcs, open(os.path.join(T, 'rcs.json'), 'w'), ensure_ascii=False, indent=2)

def split_tpl(nome_arq):
    pg = open(os.path.join(T, nome_arq)).read().replace('<meta name="dash-one-writer">\n', '')
    se_ = pg.index('</style>') + len('</style>'); bd = pg[se_:]; si_ = bd.index('<script>')
    return pg[:se_], bd[:si_], bd[si_:]
styles, markup, script = split_tpl('template.html')
# link paralelo de teste do formato novo (tools/teste.json: {"cod": ..., "slug": ...}) — o link oficial do RC segue no padrão
TJ = os.path.join(T, 'teste.json')
TESTE = json.load(open(TJ)) if os.path.exists(TJ) else None
TPL_TESTE = split_tpl('template_teste.html') if TESTE and os.path.exists(os.path.join(T, 'template_teste.html')) else None
SHIM = open(os.path.join(T, 'shim.js')).read()
HEAD = open(os.path.join(T, 'head.html')).read()

# Itens por cliente nos últimos 12 meses (Curva ABC: RC × cliente × família × produto × PESO, filtro MES/ANO = 12 meses)
# extrato_dir/itens.json = [[cod_cliente, produto, kg], ...] (formato antigo: [cod_rc, cod_cliente, produto, familia, kg])
# Itens são extraídos 1x por semana: o extrato novo é guardado compactado em tools/itens.json e reaproveitado nos outros dias
itens_path = os.path.join(ext, 'itens.json')
ITENS_REPO = os.path.join(T, 'itens.json')
if os.path.exists(itens_path):
    _novo = json.load(open(itens_path)); _novo = [[r[1], r[2], r[4]] if len(r) == 5 else r for r in _novo]
    _P = sorted({r[1] for r in _novo}); _ix = {p: i for i, p in enumerate(_P)}
    json.dump({'data': atualizado, 'produtos': _P, 'linhas': [[r[0], _ix[r[1]], r[2]] for r in _novo]}, open(ITENS_REPO, 'w'), ensure_ascii=False, separators=(',', ':'))
    itens_rows = _novo; itens_data = atualizado
elif os.path.exists(ITENS_REPO):
    _r = json.load(open(ITENS_REPO)); itens_rows = [[c, _r['produtos'][i], k] for c, i, k in _r['linhas']]; itens_data = _r['data']
else:
    itens_rows = []; itens_data = None
print('itens 12 meses:', len(itens_rows), 'linhas, extraídos em', itens_data)
itens_rows = [[None, r[0], r[1], '', r[2]] if len(r) == 3 else r for r in itens_rows]
EXCLUI_FAM = {f.strip().upper() for f in json.load(open(os.path.join(T, 'familias_excluidas.json')))} if os.path.exists(os.path.join(T, 'familias_excluidas.json')) else set()
itens_rows = [r for r in itens_rows if r[4] > 0 and str(r[3]).strip().upper() not in EXCLUI_FAM]
# ranking da Regional: nº de clientes distintos que compraram cada item
_cli_por_item = {}
for r in itens_rows: _cli_por_item.setdefault(r[2], set()).add(r[1])
ranking = [{'item': k, 'n': len(v)} for k, v in sorted(_cli_por_item.items(), key=lambda kv: (-len(kv[1]), kv[0]))][:300]

resumo = []
# Air Fryer: ranking da Regional dos itens por nº de clientes que compraram em 2026 (tools/airfryer/itens2026.json = {data, linhas: [[cli, produto, kg]]})
AF = None
_afd = os.path.join(T, 'airfryer')
if os.path.exists(os.path.join(_afd, 'itens2026.json')):
    _j = json.load(open(os.path.join(_afd, 'itens2026.json'))); _cli = {}; _n = {}
    for c_, p_, k_ in _j['linhas']:
        if k_ > 0 and p_ not in _cli.setdefault(str(c_), set()):
            _cli[str(c_)].add(p_); _n[p_] = _n.get(p_, 0) + 1
    AF = {'cfg': json.load(open(os.path.join(_afd, 'airfryer.json'))), 'cli': _cli, 'n': _n, 'data': _j.get('data', ''),
          'rank': sorted(_n, key=lambda p_: (-_n[p_], p_))}
    _f = AF['cfg'].get('filtro')
    if _f:  # teste 15/12: só a família (prefixo do nome) nas embalagens indicadas (fim do nome)
        _ok = lambda p_: p_.upper().startswith(_f['familia']) and any(p_.upper().replace(' ', '').endswith(e) for e in _f['embalagens'])
        AF['rank2'] = [p_ for p_ in AF['rank'] if not _ok(p_)]  # demais itens (botão "ver demais itens")
        AF['rank'] = [p_ for p_ in AF['rank'] if _ok(p_)]
    os.makedirs(os.path.join(SITE, 'assets', 'campanhas'), exist_ok=True)
    for _im in [AF['cfg']['img']] + [x['img'] for x in AF['cfg'].get('premios', [])]:
        shutil.copy(os.path.join(_afd, _im), os.path.join(SITE, 'assets', 'campanhas', _im))
# RCs pausados (ex.: desligados) não são regerados; a página fica com a última versão
alvo = [c for c in alvo if not rcs[c].get('pausado')]
# RCs só do gestor (ex.: Star Max/Fabiana, fora do Plano Performance): sem link próprio; a página fica só dentro do link do gestor.
# Objetivo do mês = OBJETIVO da página Gerentes e Gestores; objetivo do 4º tri = tools/acomp4t.json.
SO_GESTOR = {}
_a4 = {x['cod']: x for x in json.load(open(os.path.join(T, 'acomp4t.json'))).get('rcs', [])} if os.path.exists(os.path.join(T, 'acomp4t.json')) else {}
for _c, _v in rcs.items():
    if _v.get('so_gestor') and _v['nome'] in flash and not _v.get('pausado'):
        _o = flash[_v['nome']][1]
        plano[_v['nome']] = [_v['nome'], _o, round(_o * 1.05), round(_o * 0.75)]
        if _c not in metas4t and _c in _a4: metas4t[_c] = {'objetivo': _a4[_c]['objetivo'], 'clientes': []}
        alvo.append(_c)
# ---- Campanha Bicicleta / Baldes (4º tri; Dispenser encerrado em 13/11) ----
# tools/campanha_base.json (fixo): {"jan_set": {cli: [kg26, kg_fn, kg_origens]}, "hist": {"produtos": [...], "cli": {cli: [idx...]}}}
#   jan_set = kg jan–set/2026; hist = itens comprados de jan/2025 a set/2026 (para saber o que é item novo)
# extrato_dir/campanha.json (diário): {"q4": [[cli, kg26, fn, origens]], "q4_itens": [[cli, produto, kg]]} com filtro out–dez/2026
CAMP_BASE = os.path.join(T, 'campanha_base.json')
camp_base = json.load(open(CAMP_BASE)) if os.path.exists(CAMP_BASE) else None
_camp_ext = os.path.join(ext, 'campanha.json')
camp_dia = json.load(open(_camp_ext)) if os.path.exists(_camp_ext) else None
# sem a etapa da bike no dia: reaproveita a última extração e atualiza o volume out–dez de cada cliente pelo histórico mensal (q4_mensal)
CAMP_ULT = os.path.join(T, 'campanha_ult.json')
if camp_dia:
    json.dump(camp_dia, open(CAMP_ULT, 'w'), ensure_ascii=False, separators=(',', ':'))
elif os.path.exists(CAMP_ULT):
    camp_dia = json.load(open(CAMP_ULT)); camp_dia.pop('fo_mes_atual', None)
    _vol = {}
    for _m in ('out', 'nov', 'dez'):
        for _rc, _cl in q4hist.get(_m, {}).items():
            for _c, _kg in _cl.items(): _vol[str(_c)] = _vol.get(str(_c), 0) + _kg
    camp_dia['q4'] = [[r[0], _vol.get(str(r[0]), r[1]), r[2], r[3]] for r in camp_dia['q4']]
    print('campanha: etapa da bike pulada hoje — itens novos e baldes da última extração; volume out–dez atualizado')
CAMP_FO = os.path.join(T, 'campanha_fo_mes.json')
camp_fo = json.load(open(CAMP_FO)) if os.path.exists(CAMP_FO) else {}
# extrato_dir/campanha.json pode trazer "fo_mes_atual": [[cli, kg FN + Origens no mês vigente]] → regrava o mês vigente
if camp_dia and camp_dia.get('fo_mes_atual') is not None:
    camp_fo[str(hoje.month)] = {str(c): kg for c, kg in camp_dia['fo_mes_atual'] if kg}
    json.dump(camp_fo, open(CAMP_FO, 'w'), ensure_ascii=False, separators=(',', ':'))
CAMP_REGRAS = {'acrescimo': 0.30, 'meses_base': 9, 'meses_tri': 3, 'itens_novos': 15, 'dispenser_min_kg': 6000, 'bike_min_kg': 1000, 'balde_meses': ['11']}

def campanha_cli(carteira):
    if not (camp_base and camp_dia):
        return {}
    js = camp_base['jan_set']; P = camp_base['hist']['produtos']
    hist = {c: {P[i] for i in ix} for c, ix in camp_base['hist']['cli'].items()}
    q4 = {str(r[0]): r for r in camp_dia['q4']}
    q4it = {}
    for c, prod, kg in camp_dia['q4_itens']:
        if kg > 0:
            q4it.setdefault(str(c), set()).add(prod)
    R = CAMP_REGRAS; fator = (1 + R['acrescimo']) * R['meses_tri'] / R['meses_base']
    out = {}
    for c in carteira:
        b = js.get(c, [0, 0, 0]); q = q4.get(c, [c, 0, 0, 0])
        obj_vol = round(b[0] * fator); obj_fo = round((b[1] + b[2]) / R['meses_base'] * (1 + R['acrescimo']))  # baldes: só média mensal + 30% (sem × 3)
        novos = sorted(q4it.get(c, set()) - hist.get(c, set()))
        out[c] = {'base_mes': round(b[0] / R['meses_base']), 'obj_vol': max(obj_vol, R['bike_min_kg']) if obj_vol > 0 else 0, 'obj_vol_calc': obj_vol, 'obj_disp': max(obj_vol, R['dispenser_min_kg']),
                  'real_vol': q[1], 'base_fo_mes': round((b[1] + b[2]) / R['meses_base']), 'obj_balde': obj_fo,
                  # baldes: atingimento dentro de um mês (não soma meses) → kg FN + Origens de cada mês do tri
                  'balde_mes': [[m, camp_fo.get(m, {}).get(c, 0)] for m in R['balde_meses']],
                  'novos': novos}
    return out

def itens_cli(cod):
    # itens por cliente da carteira ATUAL do RC (Histórico), não pelo RC da venda — clientes transferidos levam o histórico
    carteira = {str(x[1]) for x in clients_ativos if x[0] == cod}
    out = {}
    for r in itens_rows:
        if str(r[1]) in carteira:
            out.setdefault(str(r[1]), {}).setdefault(r[2], 0)
            out[str(r[1])][r[2]] += r[4]
    return {c: sorted(([k, v] for k, v in d.items()), key=lambda x: -x[1]) for c, d in out.items()}

# campanhas: copia as imagens uma vez por build
import shutil
CJ = os.path.join(T, 'campanhas', 'campanhas.json')
CAMPANHAS = json.load(open(CJ)) if os.path.exists(CJ) else []
if CAMPANHAS:
    os.makedirs(os.path.join(SITE, 'assets', 'campanhas'), exist_ok=True)
    for _f in os.listdir(os.path.join(T, 'campanhas', 'img')):
        shutil.copy2(os.path.join(T, 'campanhas', 'img', _f), os.path.join(SITE, 'assets', 'campanhas', _f))
# clientes INATIVOS (filtro SITUAÇÃO CLIENTE do BI): saem de todas as listas do painel;
# entram só nos números de Performance 2025 x 2026 do RC (perf_total e famílias)
IJ = os.path.join(T, 'inativos.json')
INATIVOS = set(json.load(open(IJ))['clientes']) if os.path.exists(IJ) else set()
clients_all = clients
clients_ativos = [x for x in clients if str(x[1]) not in INATIVOS]
print('clientes inativos (BI):', len(INATIVOS), '| fora dos painéis:', len(clients) - len(clients_ativos))
gest = []
# ranking da Regional por % vendido (faturado + carteira) ÷ objetivo do Plano Performance — sem nomes
_vend = {}
for _c in alvo:
    if rcs[_c].get('so_gestor'): continue
    _n = rcs[_c]['nome']; _f = flash.get(_n, [_n, 0, 0, 0]); _o = plano[_n][1]
    if _o: _vend[_c] = (_f[2] + _f[3]) / _o
_lista = sorted(_vend.values(), reverse=True)
# modo acelerado: plano performance do tri, dias úteis da semana (até sexta) e até 31/12
_AC = json.load(open(os.path.join(T, 'acomp4t.json')))
_PT = json.load(open(os.path.join(T, 'plano_tri.json')))['plano'] if os.path.exists(os.path.join(T, 'plano_tri.json')) else {}
_d0 = hoje if hoje.weekday() < 5 else hoje + datetime.timedelta(days=7 - hoje.weekday())
_sex = _d0 + datetime.timedelta(days=4 - _d0.weekday())
_ACJ = json.load(open(os.path.join(T, 'acelerado.json'))) if os.path.exists(os.path.join(T, 'acelerado.json')) else {}
if _ACJ.get('fim') and datetime.date.fromisoformat(_ACJ['fim']) >= hoje: _sex = datetime.date.fromisoformat(_ACJ['fim'])  # data final definida pelo Erick
_FER = {datetime.date(hoje.year, 12, 25), datetime.date(hoje.year, 1, 1)}
_DS = sum(1 for i in range((_sex - _d0).days + 1) if (_d0 + datetime.timedelta(days=i)).weekday() < 5 and (_d0 + datetime.timedelta(days=i)) not in _FER)
_FS = _sex.strftime('%d/%m')
_DU = sum(1 for i in range((datetime.date(hoje.year, 12, 31) - hoje).days + 1) if (hoje + datetime.timedelta(days=i)).weekday() < 5 and (hoje + datetime.timedelta(days=i)) not in _FER)
_cg = os.path.join(ext, 'carteira_grupo.json')
CART_G = json.load(open(_cg)) if os.path.exists(_cg) else {}
REB_SEM_ADIC = {'191260'}  # Star Max (Fabiana): Prime com o objetivo do BI, sem os 5% adicionais
for cod in alvo:
    nome = rcs[cod]['nome']; p = plano[nome]; f = flash.get(nome, [nome, 0, 0, 0])
    cl = [{'cod': x[1], 'razao_social': x[2], 'rede': x[3], # médias do próprio BI (MED KG 25/26, mesmo período) quando vierem no extrato
           # 2025 = média do ano inteiro (Histórico MÉD KG 25, jan–dez ÷ 12) quando vier no extrato (x[12])
           'med_kg_25': x[12] if len(x) > 12 else (x[10] if len(x) > 11 else round(x[4] / 12)), 'med_kg_26': x[11] if len(x) > 11 else round((x[5] - (x[6] if mes_painel == hoje.month else 0)) / meses_fechados),
           'kg_mes': x[6], 'kg_carteira': x[7], 'dias_ult_compra': x[8], 'freq_media_dias': x[9], 'kg_2025': x[4], 'kg_2026': x[5]} for x in clients_ativos if x[0] == cod]
    reb = []
    for r in out['reb']:
        if r[0].split(' - ')[0] != cod: continue
        rc_cod, rede = r[1].split(' - ', 1)
        for g, vals in zip(['Total', 'G1', 'G2', 'G3'], r[2:6]):
            # peso não faturado (carteira) da rede como referência de atingimento: Total = carteira dos clientes da rede;
            # grupos = carteira por grupo de família (extrato/carteira_grupo.json = {cli: {G1, G2, G3}}), quando vier
            _cli_rede = [c for c in cl if c['rede'] == rede or str(c['cod']) == rc_cod]
            _cart_r = sum(c['kg_carteira'] for c in _cli_rede) if g == 'Total' else sum(CART_G.get(str(c['cod']), {}).get(g, 0) for c in _cli_rede)
            reb.append({'cod': rc_cod, 'rede': rede, 'grupo': g, 'objetivo': vals[0], 'realizado': vals[1], 'carteira': _cart_r, 'rs_faturado': vals[2], 'rebate': vals[3],
                        'fator': 1.0 if cod in REB_SEM_ADIC else 1.05})  # objetivo do BI + 5% (Star Max sem o adicional)
    # kg 2026 só dos meses fechados: tira a parte do mês vigente na proporção do RC (faturado do mês ÷ kg 2026 do RC)
    _k26 = sum(x[5] for x in clients if x[0] == cod); _mes = sum(x[6] for x in clients if x[0] == cod) if mes_painel == hoje.month else 0
    _fech = (_k26 - _mes) / _k26 if _k26 else 1
    fam = [{'familia': re.sub(r'(\d+)\s*-\s*', r'\1 - ', x[1]), 'kg_2026': x[2], 'kg_2025': x[3], 'positivacao_2026': x[4],
            'kg_2026_fech': round(x[2] * _fech), 'carteira': x[6] if len(x) > 6 else 0}
           for x in out['fam'] if x[0] == cod and (x[2] or x[3] or (len(x) > 6 and x[6]))]
    m4 = metas4t.get(cod)
    kg_m = {k: q4hist.get(k, {}).get(cod, {}) for k in ('out', 'nov', 'dez')}
    nomes_cli = {x[1]: x[2] for x in clients_ativos if x[0] == cod}
    _somar = [k for k, v in _AC['somar'].items() if v == cod]  # Wilian com o volume do Marcelo
    _cart = f[3] + sum(flash.get(rcs[k]['nome'], [0, 0, 0, 0])[3] for k in _somar)
    meta4t = [{'objetivo': m4['objetivo'] if m4 else 0, 'meses_rest': meses_rest, 'fechados': sum(1 for k in ('out', 'nov', 'dez') if kg_m[k]),
               **{k: sum(sum(q4hist.get(k, {}).get(c, {}).values()) for c in [cod] + _somar) for k in ('out', 'nov', 'dez')}, 'carteira': _cart}]
    # Objetivo 4º tri por cliente: objetivo do RC dividido só entre os clientes ativos (compra em 2026),
    # na proporção da média mensal 2026 de cada um. alvo25 (recuperar 2025) continua vindo da reunião.
    # alvo25 de qualquer RC da reunião (clientes transferidos de RC levam o alvo)
    alvo25 = {c['cod']: c.get('alvo25', 0) for m_ in metas4t.values() for c in m_.get('clientes', [])}
    alvo25.update({c['cod']: c.get('alvo25', 0) for c in (m4['clientes'] if m4 else [])})
    ativos = [c for c in cl if c['med_kg_26'] > 0]
    soma_med = sum(c['med_kg_26'] for c in ativos) or 1
    obj4t = m4['objetivo'] if m4 else 0
    clientes4t = [{'cod': c['cod'], 'razao_social': c['razao_social'], 'meta': round(obj4t * c['med_kg_26'] / soma_med),
                   'alvo25': alvo25.get(c['cod'], 0),
                   'realizado': sum(kg_m[k].get(c['cod'], 0) for k in ('out', 'nov', 'dez'))} for c in ativos]
    d = {'plano': [{'representante': nome, 'regional': 'Regional SPI Campinas', 'mes': mes, 'atualizado_em': atualizado,
                    'objetivo': p[1], 'acelerador': p[2], 'minimo': round(p[1] * 0.8), 'faturado': f[2], 'carteira': f[3], 'meses_fechados': meses_fechados}],
         'clientes': cl, 'rebate': reb, 'familias': fam, 'meta4t': meta4t, 'clientes4t': clientes4t,
         'itens': [itens_cli(cod)], 'ranking': ranking,
         'campanha': [campanha_cli([str(x[1]) for x in clients_ativos if x[0] == cod])], 'campanha_regras': [CAMP_REGRAS],
         'carteira_kg': [{str(x[1]): x[7] for x in clients_ativos if x[0] == cod}],
         'perf_total': [{'media_25': sum((x[12] if len(x) > 12 else x[10]) for x in clients_all if x[0] == cod), 'media_26': sum(x[11] for x in clients_all if x[0] == cod), 'inativos': sum(1 for x in clients_all if x[0] == cod and str(x[1]) in INATIVOS)}],
         'ranking_rc': [{'lista': _lista, 'meu': _vend.get(cod, 0), 'pos': sorted(_vend, key=lambda c: -_vend[c]).index(cod) + 1 if cod in _vend else None, 'n': len(_lista), 'objetivo': p[1]}]}
    # modo acelerado de fechamento (tela inicial): vendido = faturado + não faturado
    _vt = sum(sum(q4hist.get(k, {}).get(c, {}).values()) for k in ('out', 'nov', 'dez') for c in [cod] + _somar)
    _vt += _cart
    _rot = next((e['nome'] for e in _AC['rcs'] if e['cod'] == cod), nome + (' (+ MARCELO)' if _somar else ''))
    _pt = _PT.get(_rot)
    d['acel'] = [{'vend_tri': _vt, 'obj4t': obj4t, 'plano_tri': _pt, 'obj_mes': p[1], 'vend_mes': f[2] + f[3], 'cart': f[3],
                  'gap_sem': max(_pt - _vt, 0) if _pt else None, 'gap_4t': max(obj4t - _vt, 0), 'rec_ano': max(sum(x[4] for x in clients_all if x[0] == cod) - sum(x[5] for x in clients_all if x[0] == cod) - f[3], 0), 'dias_sem': _DS, 'fim_sem': _FS, 'du_ano': _DU}]
    # campanhas com arte e packshots (tools/campanhas/campanhas.json; imagens copiadas para site/assets/campanhas/)
    d['campanhas_extra'] = CAMPANHAS
    # piloto de positivação (só para RCs com "piloto": true em rcs.json, ou PILOTO=<cód> no ambiente para prévia)
    if rcs[cod].get('piloto') or os.environ.get('PILOTO') == cod:
        import base64
        pcfg = json.load(open(os.path.join(T, 'piloto', 'piloto.json')))
        for fx in pcfg['faixas']:
            fx['src'] = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(T, 'piloto', fx['img'] + '.webp'), 'rb').read()).decode()
        pcomp = os.path.join(T, 'piloto', 'compras.json')
        d['piloto'] = [pcfg]; d['piloto_compras'] = [json.load(open(pcomp)) if os.path.exists(pcomp) else {}]
    # 15/12/2026: card Air Fryer (Campanha Sell-Out) — só RCs com "airfryer": true em rcs.json (ou AIRFRYER=<cód>|todos para prévia)
    if AF and (rcs[cod].get('airfryer') or os.environ.get('AIRFRYER') in (cod, 'todos')):
        _ids = {}; _cl = {}; _cl2 = {}
        for c in cl:
            _comp = AF['cli'].get(str(c['cod']), set())
            _l = [p_ for p_ in AF['rank'] if p_ not in _comp][:AF['cfg'].get('n', 20)]
            _cl[str(c['cod'])] = [_ids.setdefault(p_, len(_ids)) for p_ in _l]
            if AF.get('rank2'):
                _cl2[str(c['cod'])] = [_ids.setdefault(p_, len(_ids)) for p_ in [p_ for p_ in AF['rank2'] if p_ not in _comp][:AF['cfg'].get('n', 20)]]
        d['airfryer'] = [dict(AF['cfg'], src='../assets/campanhas/' + AF['cfg']['img'], srcs=['../assets/campanhas/' + x['img'] for x in AF['cfg'].get('premios', [])], produtos=[[p_, AF['n'][p_]] for p_ in sorted(_ids, key=_ids.get)], cli=_cl, cli2=_cl2, base=AF['data'])]
    html = (HEAD % nome.title()) + styles + '\n</head><body>\n<div id="dash-root">' + markup + '</div>\n<script>window.__DATA = ' + json.dumps(d, ensure_ascii=False) + ';</script>\n' + SHIM + script + '\n<script>dash._runAll(); let __t, __w = innerWidth; addEventListener("resize", () => { if (innerWidth === __w) return; __w = innerWidth; clearTimeout(__t); __t = setTimeout(() => dash._runAll(), 200); });</script>\n</body></html>\n'
    if rcs[cod].get('so_gestor'):
        SO_GESTOR[rcs[cod]['slug']] = html
    else:
        os.makedirs(os.path.join(SITE, rcs[cod]['slug']), exist_ok=True)
        open(os.path.join(SITE, rcs[cod]['slug'], 'index.html'), 'w').write(html)
    if TPL_TESTE and str(TESTE['cod']) == str(cod):
        st_, mk_, sc_ = TPL_TESTE
        ht = (HEAD % (nome.title() + ' · teste')) + st_ + '\n</head><body>\n<div id="dash-root">' + mk_ + '</div>\n<script>window.__DATA = ' + json.dumps(d, ensure_ascii=False) + ';</script>\n' + SHIM + sc_ + '\n<script>dash._runAll(); let __t, __w = innerWidth; addEventListener("resize", () => { if (innerWidth === __w) return; __w = innerWidth; clearTimeout(__t); __t = setTimeout(() => dash._runAll(), 200); });</script>\n</body></html>\n'
        os.makedirs(os.path.join(SITE, TESTE['slug']), exist_ok=True)
        open(os.path.join(SITE, TESTE['slug'], 'index.html'), 'w').write(ht)
        print('teste (formato novo):', '/' + TESTE['slug'] + '/')
    q = meta4t[0]; rq = q['out'] + q['nov'] + q['dez']
    resumo.append((nome, f[2], p[1], f[2] / p[1], len(cl), sum(c['kg_mes'] for c in cl), q['objetivo'], rq))
    gest.append({'nome': nome.title(), 'slug': rcs[cod]['slug'], 'fat': f[2], 'carteira': f[3], 'obj': p[1], 'obj4t': q['objetivo'], 'real4t': rq + q.get('carteira', f[3])})

open(os.path.join(SITE, 'index.html'), 'w').write('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Acesso restrito</title><body style="background:#050505;color:#999;font-family:system-ui;display:grid;place-items:center;height:100vh;margin:0">Use o link enviado pelo seu gestor.</body>')
# página do gestor: lista dos RCs + espelho do painel de cada um (slug fixo em tools/gestor.json)
GJ = os.path.join(T, 'gestor.json')
if not os.path.exists(GJ): json.dump({'slug': 'gestor-' + secrets.token_hex(4)}, open(GJ, 'w'))
gslug = json.load(open(GJ))['slug']
# KPIs da Regional (página KPI do BI): extrato/kpi.json, senão o último salvo em tools/kpi_regional.json
_kx = os.path.join(ext, 'kpi.json'); _kt = os.path.join(T, 'kpi_regional.json')
if os.path.exists(_kx): import shutil as _sh; _sh.copy2(_kx, _kt)
KPI = json.load(open(_kt)) if os.path.exists(_kt) else None
# atualização diária dos KPIs: extrato/kpi_mes.json = {"mes": "11", "vals": {"vol": [obj, real], "rs": [...], "fn": [...], "orig": [...], "pet": [...]}, "rs_carteira": R$}
# carteira em kg por linha sai da própria extração de famílias (colunas extras: família geral, peso não faturado)
_km = os.path.join(ext, 'kpi_mes.json')
if os.path.exists(_km):
    km = json.load(open(_km)); KPI = KPI or {'meses': {}, 'carteira': {}}
    KPI['meses'][km['mes']] = km['vals']
    _cg = {}
    for x in out['fam']:
        if len(x) >= 7: _cg[x[5]] = _cg.get(x[5], 0) + x[6]
    KPI['carteira'] = {'vol': sum(_cg.values()), 'fn': _cg.get('FÓRMULA NATURAL', 0), 'orig': _cg.get('ORIGENS', 0), 'pet': _cg.get('PET CARE', 0), 'rs': km.get('rs_carteira', 0)}
    KPI['extraido_em'] = atualizado
    json.dump(KPI, open(_kt, 'w'), ensure_ascii=False, indent=1)
    print('KPIs da Regional atualizados:', km['mes'], '| carteira kg', KPI['carteira']['vol'])
os.makedirs(os.path.join(SITE, gslug), exist_ok=True)
open(os.path.join(SITE, gslug, 'index.html'), 'w').write(open(os.path.join(T, 'gestor.html')).read().replace('__DATA__', json.dumps(
    {'mes': mes, 'mes_num': atualizado[5:7], 'data': atualizado[8:10] + '/' + atualizado[5:7], 'rcs': sorted(gest, key=lambda r: r['nome']), 'kpi': KPI}, ensure_ascii=False)))
print('gestor: /' + gslug + '/')
open(os.path.join(SITE, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
open(os.path.join(SITE, '_headers'), 'w').write('/*\n  X-Robots-Tag: noindex, nofollow\n  Cache-Control: no-cache\n')
for r in resumo: print('%-34s fat %7d obj %7d %6.1f%% | 4T meta %7d real %7d %5.1f%%' % (r[0], r[1], r[2], r[3] * 100, r[6], r[7], (r[7] / r[6] * 100) if r[6] else 0))

# link de teste no modelo BI 2027 (várias páginas), gerado a partir do painel oficial do RC já pronto
if TESTE and TESTE.get('modelo') == 'bi2027' and os.path.exists(os.path.join(T, 'bi2027', 'gerar_teste.py')):
    import subprocess as _sp
    # 17/12/2026: o teste do Gabriel passa para o modelo BI 2027 revisado (mesmo da Fabiana; Prime com rebate padrão)
    _sp.run([sys.executable, os.path.join(T, 'bi2027', 'gerar_2027.py'), ext, str(TESTE['cod']), TESTE['slug'], rcs[str(TESTE['cod'])]['slug']], check=True)
    for _f in ('performance.html', 'roteiro.html'):
        if os.path.exists(os.path.join(SITE, TESTE['slug'], _f)): os.remove(os.path.join(SITE, TESTE['slug'], _f))

# Desde 27/11 os links têm login (Cloudflare Access, um aplicativo por RC). O espelho do gestor não consegue abrir
# ../<slug>/ dentro do iframe (outro aplicativo = outro login). Solução: cópia de cada painel dentro da pasta do gestor
# (/<gestor>/rc/<slug>/), protegida pelo login do gestor. Imagens apontam para /assets/ (liberado para a equipe).
import shutil as _sh2
_dst = os.path.join(SITE, gslug, 'rc')
if os.path.exists(_dst): _sh2.rmtree(_dst)
_slugs = [r['slug'] for r in gest] + ([TESTE['slug']] if TESTE and TESTE.get('slug') else [])
for _s in _slugs:
    _src = os.path.join(SITE, _s)
    if not os.path.isdir(_src): continue
    for _f in os.listdir(_src):
        if not _f.endswith('.html'): continue
        os.makedirs(os.path.join(_dst, _s), exist_ok=True)
        open(os.path.join(_dst, _s, _f), 'w').write(open(os.path.join(_src, _f)).read().replace('../assets/', '/assets/'))
for _s, _h in SO_GESTOR.items():
    os.makedirs(os.path.join(_dst, _s), exist_ok=True)
    open(os.path.join(_dst, _s, 'index.html'), 'w').write(_h.replace('../assets/', '/assets/'))
# 14/12/2026: o link da Fabiana (Star Max, só no gestor) passa para o modelo BI 2027 revisado (tools/bi2027/gerar_2027.py + v2/)
if '191260' in rcs and rcs['191260'].get('slug') in SO_GESTOR and os.path.exists(os.path.join(T, 'bi2027', 'gerar_2027.py')):
    import subprocess as _sp
    _fs = gslug + '/rc/' + rcs['191260']['slug']
    _sp.run([sys.executable, os.path.join(T, 'bi2027', 'gerar_2027.py'), ext, '191260', _fs, _fs], check=True)
    # 15/12/2026: link próprio da Fabiana, fora do gestor (o /gestor-*/ fica atrás do login do Cloudflare Access)
    _pub = rcs['191260'].get('slug_publico')
    if _pub:
        os.makedirs(os.path.join(SITE, _pub), exist_ok=True)
        open(os.path.join(SITE, _pub, 'index.html'), 'w').write(SO_GESTOR[rcs['191260']['slug']].replace('../assets/', '/assets/'))
        _sp.run([sys.executable, os.path.join(T, 'bi2027', 'gerar_2027.py'), ext, '191260', _pub, _pub], check=True)
        print('Fabiana (link sem login): /' + _pub + '/')
print('gestor: só no link do gestor:', list(SO_GESTOR))
print('gestor: cópias dos painéis em /' + gslug + '/rc/ (' + str(len(_slugs)) + ')')
