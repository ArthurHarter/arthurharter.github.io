"""Detalhes técnicos do Guia Elétrica Fácil: folha A3 (NBR 10068), carimbo, lista de materiais, notas,
   hachuras, cotas e itens numerados. Gera detalhe-GEF-XX.dxf (CAD), .pdf (vetorial) e .png (miniatura) + detalhes.json.
   Uso: python3 gerar-detalhes.py   (requer: pip install ezdxf matplotlib)"""
import json, math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy, LineweightPolicy
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

REV, DATA = 'R00', '12/2026'
W, H = 420, 297                      # A3 paisagem
CX = 232                             # início da coluna direita (lista, notas, carimbo)
CAM = {  # camada: (cor ACI, espessura em 1/100 mm, tipo de linha)
    'MOLDURA': (7, 70, 'CONTINUOUS'), 'CONTORNO': (7, 50, 'CONTINUOUS'), 'FINO': (7, 18, 'CONTINUOUS'),
    'HACHURA': (8, 13, 'CONTINUOUS'), 'COTA': (7, 18, 'CONTINUOUS'), 'TEXTO': (7, 25, 'CONTINUOUS'),
    'EIXO': (8, 18, 'CENTER'), 'OCULTO': (8, 18, 'DASHED'), 'FASE': (1, 50, 'CONTINUOUS'),
    'NEUTRO': (5, 50, 'CONTINUOUS'), 'PE': (3, 50, 'CONTINUOUS'), 'RETORNO': (30, 50, 'CONTINUOUS'),
    'BARRA': (7, 100, 'CONTINUOUS')}

class Folha:
    def __init__(s, cod, titulo, ref, escala='INDICADA'):
        s.doc = ezdxf.new('R2010', setup=True); s.m = s.doc.modelspace()
        s.cod, s.titulo, s.ref, s.escala = cod, titulo, ref, escala
        s.doc.styles.add('GEF', font='LiberationSans-Regular.ttf'); s.doc.styles.add('GEFN', font='LiberationSansNarrow-Regular.ttf')
        s.doc.styles.add('GEFB', font='LiberationSans-Bold.ttf')
        for n, (c, lw, lt) in CAM.items(): s.doc.layers.add(n, color=c, lineweight=lw, linetype=lt)
        s.doc.header['$LTSCALE'] = 5

    # primitivas ---------------------------------------------------------
    def l(s, *p, c='CONTORNO'): s.m.add_lwpolyline(p, dxfattribs={'layer': c})
    def pl(s, p, c='CONTORNO', fechado=False): s.m.add_lwpolyline(p, close=fechado, dxfattribs={'layer': c})
    def r(s, x, y, w, h, c='CONTORNO'): s.pl([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], c, True)
    def ci(s, x, y, rad, c='CONTORNO'): s.m.add_circle((x, y), rad, dxfattribs={'layer': c})
    def t(s, txt, x, y, h=2.5, al=TA.LEFT, st='GEF', c='TEXTO', rot=0):
        e = s.m.add_text(txt, height=h, dxfattribs={'layer': c, 'style': st, 'rotation': rot}); e.set_placement((x, y), align=al); return e
    def mt(s, txt, x, y, h=2.3, w=None, st='GEF', c='TEXTO'):
        a = {'layer': c, 'style': st, 'char_height': h, 'line_spacing_factor': 1.25}
        if w: a['width'] = w
        s.m.add_mtext(txt, dxfattribs=a).set_location((x, y), attachment_point=1)
    def hach(s, pts, pat='ANSI31', esc=1.0, ang=0, c='HACHURA'):
        h = s.m.add_hatch(dxfattribs={'layer': c})
        if pat == 'SOLID': h.set_solid_fill(color=CAM[c][0])
        else: h.set_pattern_fill(pat, scale=esc, angle=ang)
        h.paths.add_polyline_path(pts, is_closed=True)
    def cota(s, p1, p2, base, txt, ang=0):
        d = s.m.add_linear_dim(base=base, p1=p1, p2=p2, angle=ang, text=txt, dimstyle='EZDXF',
                               override={'dimtxt': 2.2, 'dimasz': 1.6, 'dimtxsty': 'GEF', 'dimexo': 1, 'dimexe': 1.5, 'dimgap': 0.8},
                               dxfattribs={'layer': 'COTA'})
        d.render()
    def item(s, n, x, y, alvo):  # balão numerado com chamada até o alvo
        b = s.m.add_hatch(dxfattribs={'layer': 'FINO'}); b.set_solid_fill(color=7, rgb=(255, 255, 255)); b.paths.add_polyline_path([(x+3.2*math.cos(a/12*math.pi), y+3.2*math.sin(a/12*math.pi)) for a in range(24)], is_closed=True)
        s.ci(x, y, 3.2, 'FINO'); s.t(str(n), x, y, 2.6, TA.MIDDLE_CENTER, 'GEFB')
        dx, dy = alvo[0]-x, alvo[1]-y; k = 3.2 / math.hypot(dx, dy)
        s.l((x+dx*k, y+dy*k), alvo, c='FINO'); s.m.add_circle(alvo, 0.6, dxfattribs={'layer': 'FINO'})
        s.hach([(alvo[0]+0.6*math.cos(a/8*math.pi), alvo[1]+0.6*math.sin(a/8*math.pi)) for a in range(16)], 'SOLID', c='FINO')
    def titulo_vista(s, txt, x, y, escala=None):
        s.t(txt, x, y, 3.2, st='GEFB'); w = len(txt) * 2.3
        s.l((x, y-1.6), (x+w, y-1.6), c='CONTORNO')
        if escala: s.t('ESCALA ' + escala, x, y-6, 2.2)
    def tabela(s, x, ytop, larg, cab, linhas, h=5.2, tam=2.1, titulo=None):
        if titulo: s.t(titulo, x, ytop+2, 2.6, st='GEFB')
        W_ = sum(larg); n = len(linhas) + 1
        s.r(x, ytop - n*h, W_, n*h, 'CONTORNO'); s.hach([(x, ytop-h), (x+W_, ytop-h), (x+W_, ytop), (x, ytop)], 'SOLID', c='HACHURA')
        for i in range(1, n): s.l((x, ytop - i*h), (x+W_, ytop - i*h), c='FINO')
        cx = x
        for w_ in larg[:-1]: cx += w_; s.l((cx, ytop), (cx, ytop - n*h), c='FINO')
        for j, linha in enumerate([cab] + linhas):
            cx = x
            for w_, v in zip(larg, linha):
                s.t(str(v), cx + 1.2, ytop - j*h - h/2, tam, TA.MIDDLE_LEFT, 'GEFB' if j == 0 else 'GEFN'); cx += w_
        return ytop - n*h
    # símbolos (unifilar, IEC 60617) ------------------------------------
    def disj(s, x, y, polos=1, c='FASE', rot=''):  # contato superior em (x,y), comprimento 16
        s.l((x, y), (x, y-5), c=c); s.l((x, y-5), (x+3.5, y-11.5), c='CONTORNO'); s.l((x, y-11), (x, y-16), c=c)
        s.l((x-1.2, y-3.8), (x+1.2, y-6.2), c='CONTORNO'); s.l((x-1.2, y-6.2), (x+1.2, y-3.8), c='CONTORNO')
        for k in range(polos): s.l((x-1.8, y-13.2-k*1.3), (x+1.8, y-12.2-k*1.3), c='FINO')
        if rot: s.t(rot, x+5, y-8, 2.3, TA.MIDDLE_LEFT, 'GEFN')
    def dr(s, x, y, rot=''):
        s.disj(x, y, 2, rot=''); s.m.add_ellipse((x, y-14), major_axis=(3.2, 0), ratio=0.4, dxfattribs={'layer': 'CONTORNO'})
        s.l((x+3.2, y-14), (x+6, y-14), (x+6, y-9), (x+2.4, y-9), c='OCULTO')
        if rot: s.t(rot, x+8, y-9, 2.3, TA.MIDDLE_LEFT, 'GEFN')
    def terra(s, x, y, c='PE'):
        s.l((x, y), (x, y-3), c=c)
        for k, w_ in enumerate((3, 2, 1)): s.l((x-w_, y-3-k*1.2), (x+w_, y-3-k*1.2), c=c)
    def dps(s, x, y):
        s.r(x-2.5, y-9, 5, 7, 'CONTORNO'); s.l((x, y), (x, y-2), c='FASE'); s.l((x-1, y-3.5), (x+1, y-5.5), (x-1, y-5.5), (x+1, y-7.5), c='CONTORNO')
        s.l((x, y-9), (x, y-12), c='PE')
    # moldura, carimbo, notas -------------------------------------------
    def notas(s, txt, ytop):
        s.t('NOTAS', CX+2, ytop, 2.8, st='GEFB'); s.mt(txt, CX+2, ytop-3.5, 2.15, 172, 'GEFN')
    def carimbo(s):
        s.r(25, 10, W-35, H-20, 'MOLDURA'); x0, y0, w = CX, 10, W-10-CX
        s.r(x0, y0, w, 56, 'MOLDURA')
        for yy in (44, 33, 22): s.l((x0, y0+yy), (x0+w, y0+yy), c='FINO')
        s.t('GUIA ELÉTRICA FÁCIL', x0+3, y0+49.6, 4.2, st='GEFB'); s.t('guiaeletricafacil.com.br  ·  eletric.facil@gmail.com', x0+w-3, y0+50, 2.0, TA.RIGHT, 'GEFN')
        s.t('TÍTULO', x0+2, y0+41.2, 1.7, st='GEFN'); s.t(s.titulo.upper(), x0+3, y0+35.6, 3.2, st='GEFB')
        s.t('REFERÊNCIA NORMATIVA', x0+2, y0+30.2, 1.7, st='GEFN'); s.t(s.ref, x0+3, y0+24.6, 2.1, st='GEFN')
        cols = [('DETALHE', s.cod, 40), ('ESCALA', s.escala, 34), ('DATA', DATA, 28), ('FOLHA', '01/01', 26), ('REVISÃO', REV, w-128)]
        cx = x0
        for i, (k, v, cw) in enumerate(cols):
            if i: s.l((cx, y0), (cx, y0+22), c='FINO')
            s.t(k, cx+2, y0+19.5, 1.7, st='GEFN'); s.t(v, cx+2, y0+12.5, 5.5 if i == 0 else 3, st='GEFB'); cx += cw
        s.l((x0, y0+8), (x0+w, y0+8), c='FINO')
        s.t('RESP. TÉCNICO / ART:', x0+2, y0+3.2, 2, st='GEFN')
        s.t('Detalhe de referência: adaptar ao projeto e à obra.', x0+w-2, y0+3.2, 1.9, TA.RIGHT, 'GEFN')
    def salvar(s):
        s.carimbo(); base = f'detalhe-{s.cod}'; s.doc.saveas(base + '.dxf')
        cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                            lineweight_policy=LineweightPolicy.ABSOLUTE, lineweight_scaling=1.0)
        fig = plt.figure(figsize=(W/25.4, H/25.4)); ax = fig.add_axes([0, 0, 1, 1])
        Frontend(RenderContext(s.doc), MatplotlibBackend(ax), config=cfg).draw_layout(s.m)
        ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')
        fig.savefig(base + '.pdf'); fig.savefig(base + '.png', dpi=72); plt.close(fig)
        return base

def legenda_cond(f, x, y, itens=('FASE', 'NEUTRO', 'PE', 'RETORNO')):
    nome = {'FASE': 'Fase (preto, vermelho ou branco)', 'NEUTRO': 'Neutro (azul-claro)', 'PE': 'Proteção PE (verde-amarelo)', 'RETORNO': 'Retorno (cor distinta das anteriores)'}
    f.t('LEGENDA', x, y, 2.8, st='GEFB')
    for i, k in enumerate(itens): f.l((x, y-6-i*5), (x+12, y-6-i*5), c=k); f.t(nome[k], x+15, y-6-i*5, 2.1, TA.MIDDLE_LEFT, 'GEFN')

# ===================================================================== GEF-01
def unifilar():
    f = Folha('GEF-01', 'Quadro residencial: diagrama unifilar', 'ABNT NBR 5410:2004 Versão Corrigida 2008 — 5.1.3.2.2, 6.3.5, 9.5.3, Tabelas 36, 42 e 47', 'SEM ESCALA')
    f.titulo_vista('DIAGRAMA UNIFILAR — QD-1 (2F + N + PE, 220/127 V)', 32, 280)
    x0 = 70
    f.l((x0, 270), (x0, 262), c='FASE'); f.mt('Ramal de entrada\n(padrão da concessionária)', x0+5, 271, 2.1, st='GEFN')
    f.disj(x0, 262, 2, rot='Geral 2P 50 A\ncurva C'); yb = 241
    f.l((x0, 246), (x0, yb), c='FASE'); f.l((40, yb), (222, yb), c='BARRA'); f.t('Barramento F1 + F2 + N', 40, yb+2, 2.1, st='GEFN')
    for k, x in enumerate((48, 56, 64)):
        f.l((x, yb), (x, yb-4), c='FASE' if k < 2 else 'NEUTRO'); f.dps(x, yb-4)
    f.l((48, yb-16), (64, yb-16), c='PE'); f.terra(56, yb-16); f.t('DPS classe II\n275 V · 20 kA', 38, yb-27, 2.0, st='GEFN')
    grupos = [(100, 'DR-1 2P 63 A\n30 mA', [('C2', 1, 10), ('C4', 1, 16), ('C5', 1, 16), ('C6', 2, 40)], 84, 144),
              (180, 'DR-2 2P 40 A\n30 mA', [('C1', 1, 10), ('C3', 1, 16), ('C7', 2, 16)], 166, 202)]
    desc = {'C1': 'Ilum. social\n1,5 mm²', 'C2': 'Ilum. serviço\n1,5 mm²', 'C3': 'TUG sala/\nquartos 2,5 mm²', 'C4': 'TUG cozinha\n2,5 mm²',
            'C5': 'TUG serv./\nbanho 2,5 mm²', 'C6': 'Chuveiro\n6 mm²', 'C7': 'Ar-cond.\n2,5 mm²'}
    for xdr, rot, cs, xa, xb in grupos:
        f.l((xdr, yb), (xdr, yb-6), c='FASE'); f.dr(xdr, yb-6, rot); ys = yb-30
        f.l((xdr, yb-22), (xdr, ys), c='FASE'); f.l((xa, ys), (xb, ys), c='BARRA')
        passo = (xb - xa) / (len(cs) - 1) if len(cs) > 1 else 0
        for i, (cid, p, In) in enumerate(cs):
            x = xa + i*passo; f.l((x, ys), (x, ys-4), c='FASE'); f.disj(x, ys-4, p)
            f.t(f'{In} A', x+2.5, ys-16, 2.0, st='GEFN'); f.l((x, ys-20), (x, ys-40), c='FASE')
            f.t(cid, x, ys-44, 2.6, TA.MIDDLE_CENTER, 'GEFB'); f.mt(desc[cid], x-7, ys-48, 1.9, 16, 'GEFN')
    f.l((222, yb), (222, yb-34), c='FINO'); f.r(219, yb-50, 6, 16, 'OCULTO'); f.t('Reserva', 216, yb-54, 2.0, st='GEFN')
    f.l((40, yb-86), (222, yb-86), c='PE'); f.t('Barramento PE (todos os circuitos com condutor de proteção)', 40, yb-90, 2.0, st='GEFN')
    # quadro de cargas
    cab = ['Circ.', 'Descrição', 'Fase', 'V', 'VA', 'Ib (A)', 'Seção', 'Disj.', 'Prot.']
    L = [('C1', 'Iluminação social', 'F1', 127, 600, '4,7', '1,5 mm²', '1P 10 A', 'DR-2'), ('C2', 'Iluminação serviço', 'F2', 127, 500, '3,9', '1,5 mm²', '1P 10 A', 'DR-1'),
         ('C3', 'TUG sala e quartos', 'F2', 127, 1200, '9,4', '2,5 mm²', '1P 16 A', 'DR-2'), ('C4', 'TUG cozinha', 'F1', 127, 1900, '15,0', '2,5 mm²', '1P 16 A', 'DR-1'),
         ('C5', 'TUG área serv./banheiro', 'F2', 127, 1300, '10,2', '2,5 mm²', '1P 16 A', 'DR-1'), ('C6', 'Chuveiro 7500 W', 'F1+F2', 220, 7500, '34,1', '6 mm²', '2P 40 A', 'DR-1'),
         ('C7', 'Ar-cond. 12000 BTU', 'F1+F2', 220, 1200, '5,5', '2,5 mm²', '2P 16 A', 'DR-2'), ('—', 'Total instalado', '', '', '14.200', '', '', '', '')]
    f.tabela(32, 112, [11, 42, 14, 10, 14, 13, 18, 18, 14], cab, [list(map(str, x)) for x in L], titulo='QUADRO DE CARGAS — QD-1')
    legenda = [('Disjuntor (traços = n.º de polos)', lambda x, y: f.disj(x, y+8, 2, 'FINO')), ('Interruptor diferencial residual (DR)', lambda x, y: f.dr(x, y+8)),
               ('Dispositivo de proteção contra surtos', lambda x, y: f.dps(x, y+6)), ('Aterramento / barramento PE', lambda x, y: f.terra(x, y+3))]
    f.t('LEGENDA DE SÍMBOLOS', CX+2, 280, 2.8, st='GEFB')
    for i, (nome, fn) in enumerate(legenda): fn(CX+8, 266 - i*20); f.t(nome, CX+22, 262 - i*20, 2.2, TA.MIDDLE_LEFT, 'GEFN')
    f.notas('1. Exemplo de casa de 2 quartos. Dimensionar pela corrente de projeto com Ib ≤ In ≤ Iz, cobre, PVC 70 °C, método B1, 30 °C (Tabela 36).\n'
            '2. Seções de 1,5 e 2,5 mm² verificadas com FCA 0,70 (3 circuitos no mesmo eletroduto, Tabela 42). Chuveiro em eletroduto próprio.\n'
            '3. DR de 30 mA obrigatório em circuitos de banheiro, cozinha, área de serviço e áreas externas (5.1.3.2.2).\n'
            '4. Circuito exclusivo para equipamento com corrente acima de 10 A (9.5.3.1). Seção mínima: 1,5 mm² iluminação; 2,5 mm² tomadas (Tabela 47).\n'
            '5. Disjuntor geral e ramal conforme cálculo de demanda e padrão de entrada da concessionária local.\n'
            '6. Prever espaço reserva no quadro (Tabela 59) e identificar todos os circuitos.', 172)
    return f.salvar()

# ===================================================================== GEF-02
def montagem_qd():
    f = Folha('GEF-02', 'Montagem do quadro de distribuição', 'ABNT NBR 5410:2004 Versão Corrigida 2008 — 6.5.4 (quadros), 6.1.5 (identificação)', '1:2,5')
    f.titulo_vista('VISTA FRONTAL SEM TAMPA — QD-1', 32, 280, '1:2,5'); k = 0.4
    x0, y0, cw, ch = 45, 70, 360*k, 400*k; mod, hb = 18*k, 90*k
    f.r(x0, y0, cw, ch); f.r(x0+3, y0+3, cw-6, ch-6, 'FINO')
    for (cx_, cy_) in ((x0+8, y0+8), (x0+cw-8, y0+8), (x0+8, y0+ch-8), (x0+cw-8, y0+ch-8)): f.ci(cx_, cy_, 1.8, 'FINO')
    filas = [(y0+300*k, [('2P', 'GERAL 50A', 2), ('DPS', 'DPS', 1), ('DPS', 'DPS', 1), ('DPS', 'DPS', 1), ('DR', 'DR-1 63A', 2), ('DR', 'DR-2 40A', 2)]),
             (y0+160*k, [('1P', 'C1 10A', 1), ('1P', 'C2 10A', 1), ('1P', 'C3 16A', 1), ('1P', 'C4 16A', 1), ('1P', 'C5 16A', 1), ('2P', 'C6 40A', 2), ('2P', 'C7 16A', 2), ('R', 'RES', 2)])]
    pos = {}
    for yt, fila in filas:
        f.r(x0+14, yt-3.5*k*2, cw-28, 7*k*2, 'FINO')
        xx = x0+20
        for tipo, rot, nm in fila:
            w_ = nm*mod; y1 = yt-hb/2
            f.r(xx, y1, w_, hb, 'OCULTO' if tipo == 'R' else 'CONTORNO')
            if tipo == 'R': f.t('reserva', xx+w_/2, yt, 1.6, TA.MIDDLE_CENTER, 'GEFN')
            else:
                f.r(xx+w_/2-1.6, yt+1.5, 3.2, 6, 'FINO'); f.l((xx, yt+9), (xx+w_, yt+9), c='FINO'); f.l((xx, yt-9), (xx+w_, yt-9), c='FINO')
                for p in range(nm): f.ci(xx+mod*(p+0.5), y1+hb-3, 0.9, 'FINO'); f.ci(xx+mod*(p+0.5), y1+3, 0.9, 'FINO')
                a, b = rot.split(' ') if ' ' in rot else (rot, '')
                f.t(a, xx+w_/2, yt-4, 1.5, TA.MIDDLE_CENTER, 'GEFB'); f.t(b, xx+w_/2, yt-6.8, 1.4, TA.MIDDLE_CENTER, 'GEFN')
                if tipo == 'DR': f.r(xx+w_/2-1.5, yt-13.5, 3, 2.4, 'FINO')
            pos[a if tipo != 'R' else 'RES'] = (xx, yt, w_); xx += w_
    for yb, cor, nm in ((y0+60*k, 'NEUTRO', 'N'), (y0+28*k, 'PE', 'PE')):
        bx = x0+20; bl = 200*k
        f.hach([(bx, yb-2), (bx+bl, yb-2), (bx+bl, yb+2), (bx, yb+2)], 'SOLID', c=cor); f.r(bx, yb-2, bl, 4, 'CONTORNO')
        for i in range(10): f.ci(bx+4+i*8, yb, 0.9, 'FINO')
        f.t(nm, bx+bl+3, yb, 2.4, TA.MIDDLE_LEFT, 'GEFB'); pos[nm] = (bx+bl/2, yb)
    f.cota((x0, y0), (x0+cw, y0), (x0, y0-9), '360'); f.cota((x0, y0), (x0, y0+ch), (x0-9, y0), '400', 90)
    g = pos['GERAL']; f.cota((g[0], g[1]-hb/2), (g[0]+mod, g[1]-hb/2), (g[0], g[1]-hb/2-5), '18')
    f.cota((x0+cw, filas[1][0]), (x0+cw, filas[0][0]), (x0+cw+8, filas[1][0]), '140', 90)
    r1, r2 = filas[0][0], filas[1][0]; up, dn = r1+hb/2, r2-hb/2
    marc = [(1, (x0+cw-3, y0+ch-26), (x0+cw+14, y0+ch-16)), (2, (g[0]+mod, up), (g[0]+mod*0.5, up+10)),
            (3, (pos['DPS'][0]+mod*1.5, up), (pos['DPS'][0]+mod*1.5, up+19)), (4, (pos['DR-1'][0]+mod, up), (pos['DR-1'][0]+mod*1.6, up+10)),
            (5, (pos['C1'][0]+mod/2, dn), (pos['C1'][0]+mod/2, dn-9)), (6, (pos['C6'][0]+mod, dn), (pos['C6'][0]+mod, dn-9)),
            (7, (pos['N'][0]+30, pos['N'][1]), (x0+cw+14, pos['N'][1])), (8, (pos['PE'][0]+30, pos['PE'][1]), (x0+cw+14, pos['PE'][1])),
            (9, (x0+cw-16, r1), (x0+cw+14, r1)), (10, (pos['RES'][0]+mod, dn), (pos['RES'][0]+mod, dn-9))]
    for n, al, bp in marc: f.item(n, bp[0], bp[1], al)
    L = [(1, 'Quadro de distribuição de embutir, 24 módulos DIN, porta e tampa', 'un', 1), (2, 'Disjuntor termomagnético 2P 50 A curva C', 'un', 1),
         (3, 'DPS classe II 275 V, 20 kA (F1, F2, N)', 'un', 3), (4, 'Interruptor DR 2P 30 mA (63 A e 40 A)', 'un', 2),
         (5, 'Disjuntor 1P curva C (2 × 10 A, 3 × 16 A)', 'un', 5), (6, 'Disjuntor 2P curva C (40 A e 16 A)', 'un', 2),
         (7, 'Barramento de neutro isolado da caixa', 'un', 1), (8, 'Barramento de proteção PE ligado à caixa', 'un', 1),
         (9, 'Trilho DIN 35 mm', 'm', 0.6), (10, 'Espaço reserva (Tabela 59)', '—', '—')]
    y = f.tabela(CX+2, 274, [9, 128, 14, 17], ['Item', 'Descrição', 'Un.', 'Qtd.'], [list(map(str, x)) for x in L], 5.0, 2.0, 'LISTA DE MATERIAIS')
    f.notas('1. Montagem conforme o diagrama unifilar GEF-01. Dimensões ilustrativas: confirmar no catálogo do fabricante.\n'
            '2. Barramento N isolado da carcaça; barramento PE ligado à carcaça e ao condutor de aterramento.\n'
            '3. Um condutor por borne nos barramentos. Identificar todos os circuitos na porta do quadro.\n'
            '4. Cabos organizados em canaleta ou abraçadeiras, sem emendas dentro do quadro.\n'
            '5. Altura usual: centro do quadro a 1,50 m do piso acabado, em local de fácil acesso. Cotas em milímetros.', y-10)
    return f.salvar()

# ===================================================================== GEF-03
def aterramento():
    f = Folha('GEF-03', 'Aterramento com haste e caixa de inspeção', 'ABNT NBR 5410:2004 Versão Corrigida 2008 — 6.4 (aterramento e equipotencialização)', 'INDICADA')
    f.titulo_vista('CORTE A-A', 32, 280, '1:12,5'); k = 0.08
    gy, cx, xa, xb = 250, 95, 32, 168
    bw, bh, ep = 300*k, 300*k, 50*k; xi, xf_ = cx-bw/2, cx+bw/2
    for x1, x2 in ((xa, xi-ep), (xf_+ep, xb)): f.hach([(x1, gy-9), (x2, gy-9), (x2, gy), (x1, gy)], 'EARTH', 0.45)
    f.l((xa, gy), (xb, gy)); f.l((xa, 20), (xa, gy), c='OCULTO'); f.l((xb, 20), (xb, gy), c='OCULTO')
    f.t('terreno natural', xa+2, gy-13, 1.9, st='GEFN')
    for sx in (-1, 1):
        x1 = cx + sx*bw/2; x2 = x1 + sx*ep; p = [(x1, gy), (x2, gy), (x2, gy-bh-ep), (x1, gy-bh-ep)]
        f.hach(p, 'AR-CONC', 0.035); f.pl(p, 'CONTORNO', True)
    f.hach([(xi, gy-bh), (xf_, gy-bh), (xf_, gy-bh-ep), (xi, gy-bh-ep)], 'GRAVEL', 0.22); f.l((xi-ep, gy-bh-ep), (xf_+ep, gy-bh-ep))
    tp = [(xi-ep-2, gy), (xf_+ep+2, gy), (xf_+ep+2, gy+4), (xi-ep-2, gy+4)]; f.hach(tp, 'ANSI31', 0.35); f.pl(tp, 'CONTORNO', True)
    ht = gy-bh+8; hb = ht-2400*k; hw = 1.6
    p = [(cx-hw/2, hb), (cx+hw/2, hb), (cx+hw/2, ht), (cx-hw/2, ht)]; f.hach(p, 'SOLID', c='HACHURA'); f.pl(p, 'CONTORNO', True)
    f.pl([(cx-hw/2, hb), (cx, hb-3.5), (cx+hw/2, hb)]); f.r(cx-2.8, ht-6, 5.6, 4.5)
    f.l((cx+2.8, ht-3.8), (xf_-1, ht-3.8), (xf_+ep+14, gy-14), (xb, gy-14), c='PE'); f.t('ao BEP / PE do quadro', xb-1, gy-11.5, 1.9, TA.RIGHT, 'GEFN')
    f.cota((cx+hw/2, ht), (cx+hw/2, hb), (cx+24, ht), '2400', 90)
    f.cota((xi, gy+4), (xf_, gy+4), (xi, gy+11), '300'); f.cota((xi-ep-2, gy), (xi-ep-2, gy-bh), (xi-ep-12, gy), '300', 90)
    for n, al, xb_, yb in ((1, (cx, 120), 60, 120), (2, (cx-2.8, ht-3.8), 52, 200), (3, (xi-ep/2, gy-12), 52, 232), (4, (xi-ep, gy+2), 58, 266),
                           (5, (140, gy-14), 140, 228), (6, (cx+6, gy-bh-2), 140, 196), (7, (130, 70), 140, 50)):
        f.item(n, xb_, yb, al)
    f.titulo_vista('PLANTA DA CAIXA', 176, 230, '1:10'); px, py, s10 = 200, 185, 0.1
    o, i_ = 200*s10, 150*s10
    f.hach([(px-o, py-o), (px+o, py-o), (px+o, py+o), (px-o, py+o), (px-o, py-o), (px-i_, py-i_), (px-i_, py+i_), (px+i_, py+i_), (px+i_, py-i_), (px-i_, py-i_)], 'AR-CONC', 0.035)
    f.r(px-o, py-o, 2*o, 2*o); f.r(px-i_, py-i_, 2*i_, 2*i_); f.ci(px, py, 0.8); f.l((px+0.8, py), (px+o+8, py), c='PE')
    f.cota((px-i_, py-o), (px+i_, py-o), (px-i_, py-o-7), '300'); f.l((px-o-6, py+8), (px+o+6, py+8), c='EIXO')
    f.t('A', px-o-8, py+8, 2.8, TA.MIDDLE_RIGHT, 'GEFB'); f.t('A', px+o+8, py+8, 2.8, TA.MIDDLE_LEFT, 'GEFB')
    L = [(1, 'Haste de aterramento aço cobreado 5/8" × 2,40 m', 'un', 1), (2, 'Conector haste-cabo (grampo de bronze) ou solda exotérmica', 'un', 1),
         (3, 'Caixa de inspeção 30 × 30 cm, concreto ou PVC', 'un', 1), (4, 'Tampa de concreto ou ferro fundido', 'un', 1),
         (5, 'Condutor de aterramento, cobre (seção conforme projeto)', 'm', '—'), (6, 'Brita n.º 1, camada drenante de 5 cm', 'm³', 0.01),
         (7, 'Solo natural compactado', '—', '—')]
    y = f.tabela(CX+2, 274, [9, 128, 14, 17], ['Item', 'Descrição', 'Un.', 'Qtd.'], [list(map(str, x)) for x in L], 5.0, 2.0, 'LISTA DE MATERIAIS')
    f.notas('1. Haste cravada na vertical, com o topo acessível dentro da caixa para inspeção e medição.\n'
            '2. Conexão haste-cabo por conector apropriado ou solda exotérmica, protegida contra corrosão.\n'
            '3. Esquema de aterramento (TN-S, TN-C-S ou TT), número de hastes e resistência alvo definidos em projeto.\n'
            '4. Interligar ao barramento de equipotencialização principal (BEP) e ao PE do quadro.\n'
            '5. Medir a resistência de aterramento após a execução e registrar.\n6. Cotas em milímetros.', y-10)
    return f.salvar()

# ===================================================================== GEF-04
def caixa_parede():
    f = Folha('GEF-04', 'Caixa 4×2 embutida e alturas de pontos', 'ABNT NBR 5410:2004 Versão Corrigida 2008 — 6.2.11; alturas de prática usual; NBR 9050, item 4.6.9', 'INDICADA')
    f.titulo_vista('VISTA FRONTAL DA PAREDE', 32, 280, '1:25'); k = 1/25; x0, y0 = 44, 145
    pw, ph = 3000*k, 2800*k; f.r(x0, y0, pw, ph)
    f.hach([(x0-6, y0-6), (x0+pw+6, y0-6), (x0+pw+6, y0), (x0-6, y0)], 'AR-CONC', 0.03); f.l((x0-6, y0), (x0+pw+6, y0)); f.t('Piso acabado', x0+pw+8, y0, 1.9, TA.MIDDLE_LEFT, 'GEFN')
    pts = [(450, 300, 'TUG'), (1400, 1100, 'TUG bancada'), (2250, 1200, 'Interruptor'), (2650, 2200, 'Ar-cond.')]
    for i, (xx, hh, nome) in enumerate(pts):
        bx, by = x0+xx*k, y0+hh*k; f.r(bx-1.7, by-0.85, 3.4, 1.7); f.t(nome, bx, by+2.5, 1.7, TA.BOTTOM_CENTER, 'GEFN')
        f.cota((bx, y0), (bx, by-0.85), (bx-4, y0), str(hh), 90)
    f.l((x0+1150*k, y0+900*k), (x0+1900*k, y0+900*k), c='FINO'); f.t('bancada (900)', x0+1525*k, y0+900*k-2, 1.7, TA.TOP_CENTER, 'GEFN')
    ya = y0+1100*k; f.l((x0+1400*k-11, ya), (x0+1400*k+11, ya), c='EIXO'); f.t('A', x0+1400*k-12, ya, 2.6, TA.MIDDLE_RIGHT, 'GEFB'); f.t('A', x0+1400*k+12, ya, 2.6, TA.MIDDLE_LEFT, 'GEFB')
    f.cota((x0, y0+ph), (x0+pw, y0+ph), (x0, y0+ph+6), '3000'); f.cota((x0+pw, y0), (x0+pw, y0+ph), (x0+pw+8, y0), '2800', 90)
    f.titulo_vista('CORTE A-A — CAIXA EMBUTIDA', 32, 128, '1:2,5'); s = 0.4; cx0, cy0 = 70, 14
    rb, bl, hh = 20*s, 140*s, 240*s
    for x1, x2, pat, esc in ((cx0, cx0+rb, 'AR-SAND', 0.04), (cx0+rb, cx0+rb+bl, 'ANSI31', 0.5), (cx0+rb+bl, cx0+2*rb+bl, 'AR-SAND', 0.04)):
        f.hach([(x1, cy0), (x2, cy0), (x2, cy0+hh), (x1, cy0+hh)], pat, esc)
    for xx, c in ((cx0, 'CONTORNO'), (cx0+rb, 'FINO'), (cx0+rb+bl, 'FINO'), (cx0+2*rb+bl, 'CONTORNO')): f.l((xx, cy0), (xx, cy0+hh), c=c)
    bh_, bd = 101.6*s, 50*s; by0 = cy0+hh/2-bh_/2
    p = [(cx0, by0), (cx0+bd, by0), (cx0+bd, by0+bh_), (cx0, by0+bh_)]
    f.hach(p, 'SOLID', c='TEXTO'); m = [(cx0+0.0, by0+1.2), (cx0+bd-1.2, by0+1.2), (cx0+bd-1.2, by0+bh_-1.2), (cx0, by0+bh_-1.2)]
    hh_ = f.m.add_hatch(dxfattribs={'layer': 'FINO'}); hh_.set_solid_fill(color=7, rgb=(255, 255, 255)); hh_.paths.add_polyline_path(m, is_closed=True)
    f.r(cx0-2.5, by0-4, 2.5, bh_+8)
    for dx in (-4, 4): f.l((cx0+bd/2+dx, by0), (cx0+bd/2+dx, cy0), c='CONTORNO')
    for yy in range(int(cy0)+2, int(by0)-1, 3): f.l((cx0+bd/2-4, yy), (cx0+bd/2+4, yy), c='FINO')
    f.cota((cx0, by0+bh_), (cx0, by0), (cx0-12, by0), '101,6 (4")', 90); f.cota((cx0, by0+bh_), (cx0+bd, by0+bh_), (cx0, by0+bh_+7), '50')
    f.cota((cx0, cy0+hh), (cx0+2*rb+bl, cy0+hh), (cx0, cy0+hh+7), '180')
    for n, al, xb, yb in ((1, (cx0+bd-1, by0+bh_*0.7), 150, 100), (2, (cx0+bd/2, cy0+12), 150, 40), (3, (cx0+rb+bl-8, cy0+hh-14), 150, 115),
                          (4, (cx0+2*rb+bl-3, cy0+hh*0.35), 150, 60), (5, (cx0-1.2, by0+bh_+2), 40, 95)):
        f.item(n, xb, yb, al)
    L = [(1, 'Caixa de luz 4×2" (101,6 × 50,8 mm), PVC antichama', 'un', 4), (2, 'Eletroduto flexível corrugado 3/4" (25 mm)', 'm', '—'),
         (3, 'Alvenaria de bloco cerâmico de 14 cm', '—', '—'), (4, 'Revestimento: chapisco e reboco de 20 mm', '—', '—'),
         (5, 'Módulo e espelho 4×2 (tomada 2P+T ou interruptor)', 'un', 4)]
    y = f.tabela(CX+2, 274, [9, 128, 14, 17], ['Item', 'Descrição', 'Un.', 'Qtd.'], [list(map(str, x)) for x in L], 5.0, 2.0, 'LISTA DE MATERIAIS')
    f.notas('1. Alturas do piso acabado ao centro da caixa. A NBR 5410 não fixa essas alturas: valores de prática usual de projeto.\n'
            '2. Em ambientes acessíveis, usar a faixa de alcance da ABNT NBR 9050 (item 4.6.9) para comandos e tomadas.\n'
            '3. Caixa fixada com argamassa e faceada com o reboco acabado, para o módulo assentar no espelho.\n'
            '4. Eletroduto com no máximo 40% da seção ocupada para 3 ou mais condutores (6.2.11.1.6), sem emendas no interior.\n'
            '5. Cotas em milímetros.', y-10)
    return f.salvar()

# ===================================================================== GEF-05
def paralelo():
    f = Folha('GEF-05', 'Interruptor paralelo: planta e multifilar', 'ABNT NBR 5410:2004 Versão Corrigida 2008 — 6.1.5.3 (identificação dos condutores)', 'INDICADA')
    f.titulo_vista('PLANTA — CORREDOR', 32, 280, '1:50'); k = 0.02; x0, y0 = 40, 175
    cw, ch, ep = 6000*k, 1500*k, 150*k
    f.hach([(x0-ep, y0-ep), (x0+cw+ep, y0-ep), (x0+cw+ep, y0+ch+ep), (x0-ep, y0+ch+ep), (x0-ep, y0-ep), (x0, y0), (x0, y0+ch), (x0+cw, y0+ch), (x0+cw, y0), (x0, y0)], 'ANSI31', 0.5)
    f.r(x0-ep, y0-ep, cw+2*ep, ch+2*ep); f.r(x0, y0, cw, ch)
    for xd in (x0, x0+cw):  # portas nas extremidades
        f.hach([(xd-ep-0.2, y0+6), (xd+0.2, y0+6), (xd+0.2, y0+6+16), (xd-ep-0.2, y0+6+16)], 'SOLID', c='TEXTO')
    lx, ly = x0+cw/2, y0+ch/2
    f.ci(lx, ly, 3.4); f.l((lx-2.4, ly-2.4), (lx+2.4, ly+2.4)); f.l((lx-2.4, ly+2.4), (lx+2.4, ly-2.4)); f.t('a', lx+5, ly+3, 2.2, st='GEFB')
    s1, s2 = (x0+4, y0+28), (x0+cw-4, y0+28)
    for (sx, sy), lado in ((s1, 1), (s2, -1)):
        f.ci(sx, sy, 1.6); f.l((sx, sy+1.6), (sx+2*lado, sy+5)); f.t('S3W a', sx+3*lado, sy-4, 1.9, TA.LEFT if lado > 0 else TA.RIGHT, 'GEFN')
    f.l(s1, (s1[0], ly), (lx-3.4, ly), c='CONTORNO'); f.l((lx+3.4, ly), (s2[0], ly), s2, c='CONTORNO')
    def marcas(x, y, tipos):
        for i, tp in enumerate(tipos):
            xx = x + i*2.2; f.l((xx-1, y-2), (xx+1, y+2), c='FINO')
            if tp == 'N': f.ci(xx+1, y+2.6, 0.6, 'FINO')
            if tp == 'R': f.l((xx+1, y+2), (xx+2.2, y+2), c='FINO')
            if tp == 'PE': f.l((xx+0.2, y+2.6), (xx+1.8, y+1.4), c='FINO')
    marcas(x0+22, ly, ['F', 'R', 'R', 'PE']); marcas(x0+cw-34, ly, ['N', 'R', 'R', 'PE'])
    f.t('# 1,5 mm²', x0+22, ly-5, 1.9, st='GEFN'); f.t('# 1,5 mm²', x0+cw-34, ly-5, 1.9, st='GEFN')
    f.l((x0+6, y0-ep-4), (x0+6, y0-ep-16), c='CONTORNO'); f.t('do QD-1 — circuito C1 (10 A)', x0+9, y0-ep-14, 2.0, st='GEFN')
    f.cota((x0, y0+ch+ep), (x0+cw, y0+ch+ep), (x0, y0+ch+ep+8), '6000'); f.cota((x0+cw+ep, y0), (x0+cw+ep, y0+ch), (x0+cw+ep+10, y0), '1500', 90)
    f.t('CONVENÇÃO DOS CONDUTORES', x0, y0-48, 2.6, st='GEFB')
    for i, (tp, nome) in enumerate((('F', 'Fase'), ('N', 'Neutro'), ('R', 'Retorno'), ('PE', 'Proteção (PE)'))):
        marcas(x0+4+i*34, y0-56, [tp]); f.t(nome, x0+9+i*34, y0-56, 2.0, TA.MIDDLE_LEFT, 'GEFN')
    f.titulo_vista('DIAGRAMA MULTIFILAR', 32, 108); yF, yN, yP = 96, 90, 84
    for yy, c, nm in ((yF, 'FASE', 'F'), (yN, 'NEUTRO', 'N'), (yP, 'PE', 'PE')): f.l((40, yy), (220, yy), c=c); f.t(nm, 36, yy, 2.2, TA.MIDDLE_RIGHT, 'GEFB')
    def chave(x, lado, rot):
        f.ci(x, 60, 1.3); f.ci(x+10*lado, 68, 1.0); f.ci(x+10*lado, 52, 1.0); f.l((x, 60), (x+9*lado, 67)); f.t(rot, x, 44, 2.1, TA.MIDDLE_CENTER, 'GEFN')
    chave(70, 1, 'S3W 1'); chave(170, -1, 'S3W 2'); f.l((70, yF), (70, 61.3), c='FASE')
    f.l((80, 68), (160, 68), c='RETORNO'); f.l((80, 52), (160, 52), c='RETORNO'); f.t('2 retornos', 120, 71, 2.0, TA.BOTTOM_CENTER, 'GEFN')
    f.l((170, 60), (200, 60), (200, 66), c='RETORNO'); f.ci(200, 70, 4); f.l((197.2, 67.2), (202.8, 72.8)); f.l((197.2, 72.8), (202.8, 67.2))
    f.l((200, 74), (200, yN), c='NEUTRO'); f.l((206, 70), (210, 70), (210, yP), c='PE'); f.t('Luminária "a"', 207, 62, 2.0, st='GEFN')
    legenda_cond(f, CX+2, 120)
    L = [(1, 'Interruptor paralelo (three-way) 10 A, módulo 4×2', 'un', 2), (2, 'Luminária com receptáculo e terminal de PE', 'un', 1),
         (3, 'Caixa 4×2" na parede (interruptores)', 'un', 2), (4, 'Caixa octogonal 4×4" na laje (ponto de luz)', 'un', 1),
         (5, 'Eletroduto flexível corrugado 3/4" (25 mm)', 'm', 14), (6, 'Cabo flexível 1,5 mm² 750 V (fase, neutro, retornos, PE)', 'm', 50)]
    y = f.tabela(CX+2, 274, [9, 128, 14, 17], ['Item', 'Descrição', 'Un.', 'Qtd.'], [list(map(str, x)) for x in L], 5.0, 2.0, 'LISTA DE MATERIAIS')
    f.notas('1. O interruptor interrompe sempre a FASE; o neutro vai direto à luminária.\n'
            '2. Entre os dois interruptores passam somente os 2 retornos (e o PE, quando a caixa for metálica ou houver tomada).\n'
            '3. Identificar condutores por cor: neutro azul-claro, PE verde-amarelo (6.1.5.3). Retornos em cor distinta.\n'
            '4. Com 3 ou mais pontos de comando, inserir interruptor intermediário (four-way) entre os paralelos.\n'
            '5. Quantidades para o corredor do desenho; cotas em milímetros.', y-10)
    return f.salvar()

LISTA = [
    (unifilar, 'Quadros e proteção', 'Quadro residencial: diagrama unifilar', 'Unifilar com DPS, 2 DR e 7 circuitos, quadro de cargas e legenda de símbolos IEC.'),
    (montagem_qd, 'Quadros e proteção', 'Montagem do quadro de distribuição', 'Vista frontal com trilhos DIN, barramentos N e PE, cotas, itens e lista de materiais.'),
    (aterramento, 'Aterramento', 'Aterramento com haste e caixa de inspeção', 'Corte com hachuras de solo, concreto e brita, cotas, planta da caixa e materiais.'),
    (caixa_parede, 'Infraestrutura', 'Caixa 4×2 embutida e alturas de pontos', 'Vista da parede com alturas cotadas e corte da caixa em alvenaria e reboco.'),
    (paralelo, 'Iluminação', 'Interruptor paralelo: planta e multifilar', 'Planta do corredor com convenção de condutores e diagrama multifilar.'),
]
if __name__ == '__main__':
    import glob, os
    for a in glob.glob('detalhe-GEF-*'): os.remove(a)
    meta = []
    for i, (fn, grupo, titulo, desc) in enumerate(LISTA, 1):
        meta.append({'cod': f'GEF-{i:02d}', 'grupo': grupo, 'titulo': titulo, 'desc': desc, 'arq': fn()})
    json.dump(meta, open('detalhes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(meta), 'detalhes gerados')
