"""Coloca a caixa de produtos (ofertas.js + produtos-ml.js) nas páginas. Rodar de novo é seguro.
   Para mudar o que aparece numa página, edite PAGINAS; os produtos ficam em produtos-ml.js."""
import re, pathlib

PAGINAS = {
    'fio-1-5mm-quantos-amperes.html': 'fio-1.5,disjuntor-10',
    'fio-2-5mm-quantos-amperes.html': 'fio-2.5,disjuntor-20,disjuntor-16',
    'fio-4mm-quantos-amperes.html': 'fio-4,disjuntor-32',
    'fio-6mm-quantos-amperes.html': 'fio-6,disjuntor-40',
    'fio-10mm-quantos-amperes.html': 'fio-10,disjuntor-50',
    'fio-16mm-quantos-amperes.html': 'disjuntor-63,quadro',
    'fio-e-disjuntor-chuveiro-5500w.html': 'chuveiro-5500,fio-4,disjuntor-32',
    'fio-e-disjuntor-chuveiro-6800w.html': 'chuveiro-6800,fio-6,disjuntor-32',
    'fio-e-disjuntor-chuveiro-7500w.html': 'chuveiro-7500,fio-6,disjuntor-40',
    'fio-e-disjuntor-chuveiro-7800w.html': 'chuveiro-7800,fio-6,disjuntor-40',
    'fio-e-disjuntor-cooktop-inducao.html': 'fio-6,disjuntor-40,quadro',
    'fio-e-disjuntor-ar-condicionado-9000-btu.html': 'ar-9000,fio-2.5,disjuntor-16',
    'fio-e-disjuntor-ar-condicionado-12000-btu.html': 'ar-12000,fio-2.5,disjuntor-20',
    'fio-e-disjuntor-ar-condicionado-18000-btu.html': 'ar-18000,fio-2.5,disjuntor-20',
    'fio-e-disjuntor-ar-condicionado-24000-btu.html': 'fio-2.5,disjuntor-25,ferramenta',
    'fio-e-disjuntor-geladeira.html': 'fio-2.5,disjuntor-10,ferramenta',
    'fio-e-disjuntor-ferro-de-passar.html': 'fio-2.5,disjuntor-10,ferramenta',
    'fio-e-disjuntor-por-aparelho.html': 'fio-2.5,fio-6,disjuntor-20',
    'chuveiro-eletrico.html': 'chuveiro-7500,chuveiro-5500,fio-6',
    'torneira-eletrica.html': 'fio-4,disjuntor-32,ferramenta',
    'disjuntores.html': 'disjuntor-20,disjuntor-40,dps',
    'quadro-de-distribuicao-residencial.html': 'quadro,dps,disjuntor-20',
    'dividir-circuitos-residencial.html': 'quadro,fio-2.5,disjuntor-20',
    'dimensionar-circuito-residencial.html': 'fio-2.5,disjuntor-20,ferramenta',
    'projeto-eletrico-casa.html': 'quadro,fio-2.5,disjuntor-20',
    'bitola-de-fios.html': 'fio-2.5,fio-4,fio-6',
    'diferenca-tug-tue.html': 'fio-2.5,fio-4,disjuntor-20',
    'tomada-10a-ou-20a.html': 'fio-2.5,disjuntor-20,ferramenta',
    'tomadas-padrao.html': 'fio-2.5,disjuntor-20,ferramenta',
    'ar-condicionado.html': 'ar-12000,ar-9000,ar-18000',
    'dr-diferencial-residual.html': 'dps,quadro,disjuntor-40',
}
for a in ('air-fryer', 'micro-ondas', 'lava-loucas', 'maquina-de-lavar', 'forno-eletrico-embutir',
          'secadora-de-roupas', 'aquecedor-eletrico'):
    PAGINAS[f'fio-e-disjuntor-{a}.html'] = 'fio-2.5,disjuntor-16,ferramenta'
CALC = ('calculadora-disjuntor.html', 'calculadora-bitola-cabo.html')

SCRIPTS = '<script src="/produtos-ml.js" defer></script><script src="/ofertas.js?v=3" defer></script>'
IMG = 'https://http2.mlstatic.com'

def preparar(h):
    if 'ofertas.js' not in h:
        h = h.replace('</head>', SCRIPTS + '\n</head>', 1)
    if IMG not in h:
        h = re.sub(r"(img-src [^;]*)", r"\1 " + IMG, h, count=1)
    return h

for f, tags in PAGINAS.items():
    p = pathlib.Path(f); h = preparar(p.read_text(encoding='utf-8'))
    h = re.sub(r'<!--ml-->.*?<!--/ml-->', '', h, flags=re.S)
    caixa = f'<!--ml--><div class="ml-box" data-ml="{tags}" hidden></div><!--/ml-->'
    # logo depois da primeira seção (resposta rápida ou tabela): a média de leitura é curta
    i = h.index('</section>', h.index('<main')) + len('</section>')
    p.write_text(h[:i] + caixa + h[i:], encoding='utf-8')

for f in CALC + ('ofertas.html',):
    p = pathlib.Path(f); p.write_text(preparar(p.read_text(encoding='utf-8')), encoding='utf-8')
print(len(PAGINAS), 'páginas com caixa de produtos')
