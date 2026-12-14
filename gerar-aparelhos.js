/* Gera as páginas de fio e disjuntor por aparelho, "fio X mm² quantos amperes" e tomada 10 A x 20 A, a partir de nbr5410.js.
   Uso, na raiz do projeto:  node gerar-aparelhos.js
   Depois rode:              python3 atualizar-site.py <páginas geradas>  */
const fs = require('fs');
const N = require('./nbr5410.js');
const BASE = 'https://guiaeletricafacil.com.br/';
const MODELO = 'diferenca-tug-tue.html';

const APARELHOS = [
  { slug: 'chuveiro-6800w', nome: 'chuveiro de 6800 W', curto: 'Chuveiro 6800 W', p: 6800, v: [220], tipo: 'chuveiro' },
  { slug: 'chuveiro-7500w', nome: 'chuveiro de 7500 W', curto: 'Chuveiro 7500 W', p: 7500, v: [220], tipo: 'chuveiro' },
  { slug: 'chuveiro-7800w', nome: 'chuveiro de 7800 W', curto: 'Chuveiro 7800 W', p: 7800, v: [220], tipo: 'chuveiro' },
  { slug: 'ar-condicionado-9000-btu', nome: 'ar-condicionado de 9000 BTUs', curto: 'Ar-condicionado 9000 BTUs', p: 1000, v: [220, 127], tipo: 'ar', faixa: '850 a 1.000 W' },
  { slug: 'ar-condicionado-18000-btu', nome: 'ar-condicionado de 18000 BTUs', curto: 'Ar-condicionado 18000 BTUs', p: 1800, v: [220], tipo: 'ar', faixa: '1.600 a 1.900 W' },
  { slug: 'ar-condicionado-24000-btu', nome: 'ar-condicionado de 24000 BTUs', curto: 'Ar-condicionado 24000 BTUs', p: 2400, v: [220], tipo: 'ar', faixa: '2.200 a 2.600 W' },
  { slug: 'cooktop-inducao', nome: 'cooktop de indução de 4 bocas', curto: 'Cooktop de indução', p: 7200, v: [220], tipo: 'cooktop', faixa: '6.500 a 7.400 W' },
  { slug: 'forno-eletrico-embutir', nome: 'forno elétrico de embutir', curto: 'Forno elétrico de embutir', p: 3300, v: [220, 127], tipo: 'forno', faixa: '1.800 a 3.600 W' },
  { slug: 'micro-ondas', nome: 'micro-ondas', curto: 'Micro-ondas', p: 1400, v: [127, 220], tipo: 'microondas', faixa: '1.200 a 1.600 W (consumo, não a potência de cozimento)' },
  { slug: 'lava-loucas', nome: 'lava-louças', curto: 'Lava-louças', p: 1800, v: [127, 220], tipo: 'lavaloucas', faixa: '1.200 a 2.000 W' },
  { slug: 'air-fryer', nome: 'air fryer', curto: 'Air fryer', p: 1500, v: [127, 220], tipo: 'airfryer', faixa: '1.200 a 1.800 W' },
  { slug: 'geladeira', nome: 'geladeira', curto: 'Geladeira', p: 250, v: [127, 220], tipo: 'geladeira', faixa: '100 a 400 W em funcionamento (frost free e duplex no topo da faixa)' },
  { slug: 'maquina-de-lavar', nome: 'máquina de lavar roupas', curto: 'Máquina de lavar', p: 1500, v: [127, 220], tipo: 'lavanderia', faixa: '500 W (sem aquecimento) a 2.000 W (com aquecimento de água)' },
  { slug: 'secadora-de-roupas', nome: 'secadora de roupas', curto: 'Secadora de roupas', p: 2500, v: [220, 127], tipo: 'lavanderia', faixa: '1.500 a 3.000 W' },
  { slug: 'ferro-de-passar', nome: 'ferro de passar', curto: 'Ferro de passar', p: 1200, v: [127, 220], tipo: 'portatil', faixa: '1.000 a 2.400 W (ferros a vapor de base cerâmica no topo)' },
  { slug: 'aquecedor-eletrico', nome: 'aquecedor elétrico de ambiente', curto: 'Aquecedor elétrico', p: 2000, v: [127, 220], tipo: 'portatil', faixa: '1.500 a 2.400 W' },
];

const CUIDADOS = {
  chuveiro: [
    ['Circuito exclusivo', 'O chuveiro tem corrente acima de 10 A e precisa de circuito só para ele (NBR 5410, item 9.5.3.1).'],
    ['DR de 30 mA obrigatório', 'Circuitos de banheiro exigem DR (item 5.1.3.2.2). Se o DR desarma ao ligar o chuveiro, troque por um modelo com resistência blindada; não retire o DR.'],
    ['Disjuntor bipolar em 220 V entre fases', 'Quando o 220 V vem de duas fases, o disjuntor deve desligar as duas.'],
    ['Conexão sem emenda de fita', 'Use conector apropriado para a corrente. Emenda mal feita é a causa mais comum de fio derretido no chuveiro.'],
  ],
  ar: [
    ['Use a etiqueta, não os BTUs', 'BTU mede capacidade de refrigeração. Para o fio vale a corrente nominal ou máxima da etiqueta da unidade externa.'],
    ['Disjuntor do manual, curva C', 'O compressor tem corrente de partida alta. Use o valor do manual, desde que não passe da capacidade do fio.'],
    ['Circuito próprio e terra', 'Os fabricantes pedem circuito próprio; a NBR 5410 o exige quando a corrente nominal passa de 10 A (item 9.5.3.1). Sempre com condutor de proteção.'],
  ],
  cooktop: [
    ['Ligação direta ou tomada adequada', 'Com mais de 30 A, o cooktop costuma ser ligado direto, sem plugue. Siga o manual.'],
    ['Circuito exclusivo', 'Corrente muito acima de 10 A: circuito só para o cooktop, com terra.'],
    ['DR de 30 mA', 'A cozinha exige DR nos seus circuitos (item 5.1.3.2.2). Prefira DR tipo A por causa da eletrônica de potência.'],
  ],
  forno: [
    ['Confira a potência na etiqueta', 'Fornos de embutir variam muito. Fornos com função micro-ondas ou grill somam potências.'],
    ['Circuito exclusivo acima de 10 A', 'Em 127 V quase todo forno passa de 10 A e precisa de circuito próprio.'],
    ['DR de 30 mA', 'Obrigatório nos circuitos da cozinha (item 5.1.3.2.2).'],
  ],
  microondas: [
    ['A potência da caixa é a de cozimento', 'Um micro-ondas "de 900 W" consome cerca de 1.400 W da rede. Use o consumo da etiqueta traseira.'],
    ['Tomada de 20 A em 127 V', 'Acima de 10 A o aparelho vem com plugue de 20 A (pino mais grosso), que só entra em tomada de 20 A.'],
    ['DR de 30 mA', 'Obrigatório nos circuitos de tomadas da cozinha.'],
  ],
  lavaloucas: [
    ['Ponto de água e tomada separados', 'A tomada deve ficar fora do alcance de respingos e vazamentos, normalmente no armário ao lado.'],
    ['Circuito próprio quando passa de 10 A', 'Em 127 V a corrente costuma passar de 10 A: circuito independente.'],
    ['DR de 30 mA', 'Obrigatório nos circuitos da cozinha.'],
  ],
  airfryer: [
    ['Plugue de 20 A', 'Acima de 1.270 W em 127 V a corrente passa de 10 A e o aparelho vem com plugue de 20 A. Não use adaptador para tomada de 10 A.'],
    ['Não divida com outro aparelho forte', 'Air fryer e micro-ondas no mesmo circuito de 127 V somam mais de 20 A e derrubam o disjuntor.'],
    ['Nada de benjamim ou extensão fina', 'Extensões comuns aguentam 10 A. A air fryer vai direto na tomada de 20 A.'],
  ],
};

Object.assign(CUIDADOS, {
  geladeira: [
    ['Tomada de uso geral serve', 'Com corrente de 1 a 3 A, a geladeira pode ficar num circuito de tomadas comum, de 2,5 mm². Não precisa de circuito exclusivo.'],
    ['Partida do compressor', 'Na partida o compressor puxa várias vezes a corrente normal por instantes. Prefira disjuntor curva C no circuito e evite benjamim.'],
    ['Sem extensão comprida', 'Extensão fina e longa derruba a tensão na partida do compressor. Ligue direto na tomada.'],
  ],
  lavanderia: [
    ['Circuito exclusivo da área de serviço', 'As tomadas da área de serviço ficam em circuitos só desses locais (NBR 5410, 9.5.3.2), e com DR de 30 mA (5.1.3.2.2).'],
    ['Plugue de 20 A', 'Acima de 10 A o aparelho vem com plugue de 20 A, que só entra em tomada de 20 A. Não use adaptador.'],
    ['Aterramento obrigatório', 'Máquina e secadora ficam em local úmido e têm carcaça metálica: o fio terra é indispensável.'],
  ],
  portatil: [
    ['Confira o plugue', 'Acima de 1.270 W em 127 V (ou 2.200 W em 220 V) o aparelho passa de 10 A e vem com plugue de 20 A.'],
    ['Nada de extensão comum', 'Extensões e benjamins comuns aguentam 10 A. Aquecedor e ferro ligados neles aquecem os contatos.'],
    ['Não divida com outro aparelho forte', 'Aquecedor e ferro no mesmo circuito de 127 V somam mais de 25 A e derrubam o disjuntor.'],
  ],
});
const FAQ = {
  chuveiro: p => [
    [`Posso ligar chuveiro de ${p} W em 127 V?`, 'Chuveiros dessa potência são fabricados para 220 V. Em 127 V a corrente passaria de 50 A, com fio e disjuntor muito maiores.'],
    ['Por que o fio esquenta mesmo com o disjuntor certo?', 'Quase sempre é mau contato na emenda ou no borne do chuveiro. Troque a conexão; não aumente o disjuntor.'],
  ],
  ar: () => [
    ['Inverter muda o fio?', 'Não. O Inverter consome menos em média, mas o fio é dimensionado pela corrente máxima da etiqueta.'],
    ['Posso ligar na tomada da parede?', 'Só se for uma tomada de uso específico, em circuito exclusivo e com capacidade para a corrente do aparelho.'],
  ],
  cooktop: () => [
    ['Cooktop de indução precisa de 220 V?', 'Os modelos de 4 bocas são quase todos 220 V. Em 127 V a corrente passaria de 55 A.'],
    ['Posso usar o fio do antigo fogão?', 'Só se a seção atender a corrente do cooktop. Fogão a gás usa só uma tomada simples, com fio de 2,5 mm².'],
  ],
  forno: () => [['Forno e cooktop podem dividir o circuito?', 'Não. Cada um passa de 10 A e precisa de circuito próprio.']],
  microondas: () => [['Micro-ondas precisa de circuito exclusivo?', 'Em 127 V, sim, porque passa de 10 A. Em 220 V pode ficar num circuito de tomadas da cozinha, se a soma das cargas couber.']],
  lavaloucas: () => [['Lava-louças pode ficar na tomada da pia?', 'Pode, se o circuito for dimensionado para ela e a tomada for de 20 A quando a corrente passar de 10 A.']],
  geladeira: () => [['Geladeira precisa de tomada de 20 A?', 'Não. A corrente fica bem abaixo de 10 A; a tomada de 10 A atende. Use a de 20 A só se o plugue da geladeira for de 20 A.'], ['Posso desligar a geladeira no disjuntor?', 'Pode, mas espere alguns minutos antes de religar para o compressor equalizar a pressão.']],
  lavanderia: () => [['Máquina de lavar e secadora podem ficar no mesmo circuito?', 'Em 127 V a soma costuma passar de 25 A: use circuitos separados. Em 220 V, confira a soma das correntes com a capacidade do fio.']],
  portatil: () => [['Por que o aquecedor derrete a tomada?', 'Uso contínuo perto da corrente máxima aquece os contatos. Use tomada de 20 A em bom estado, sem benjamim, e não deixe o aparelho ligado em extensão.']],
  airfryer: () => [['Por que a air fryer desarma o disjuntor?', 'Ela soma corrente com outros aparelhos do mesmo circuito. Ligue em tomada de circuito com folga ou crie um circuito para a bancada.']],
};

const br = (n, d = 1) => n.toFixed(d).replace('.', ',').replace(/,0+$/, '');
const mil = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const lmax = (ib, s, v) => Math.floor(0.04 * v * s / (2 * N.resistividade('cobre', 70) * ib));

function calcular(a, v) {
  const ib = N.corrente(a.p, v);
  const min10 = r => { if (r && r.cabo && r.in < 10 && r.cabo.iz >= 10) r.in = 10; return r; };
  const base = min10(N.dimensionar(ib, { tipo: 'forca' }));
  const agrup = [2, 3].map(c => min10(N.dimensionar(ib, { tipo: 'forca', circuitos: c })));
  const rec = base && base.cabo && base.cabo.iz - base.in < 1 ? agrup[0] : base; // sem folga → recomenda o caso de 2 circuitos
  return { v, ib, base, agrup, rec };
}

function corpo(a) {
  const r = a.v.map(v => calcular(a, v));
  const ar = a.tipo === 'ar';
  const principal = r[0];
  const resumo = r.map(x => `Em <strong>${x.v} V</strong> (${br(x.ib)} A): fio de <strong>${br(x.rec.cabo.secao)} mm²</strong> e disjuntor ${ar ? `indicado no manual, curva C (até <strong>${br(x.rec.cabo.iz, 0)} A</strong> com esse fio)` : `de <strong>${x.rec.in} A</strong>`}${x.rec !== x.base ? ` (o mínimo pela norma, ${br(x.base.cabo.secao)} mm² e ${x.base.in} A, fica sem folga)` : ''}${x.ib > 10 ? ', em circuito exclusivo' : ''}.`).join(' ');
  const faixa = a.faixa ? ` Potência elétrica típica: ${a.faixa}; usamos ${mil(a.p)} W.` : '';
  const linhas = r.map(x => `          <tr><td class="highlight" data-label="Tensão">${x.v} V</td><td data-label="Corrente">${br(x.ib)} A</td><td data-label="Fio mínimo">${br(x.base.cabo.secao)} mm²</td><td data-label="Disjuntor">${x.base.in} A</td><td data-label="Conferência">${br(x.ib)} ≤ ${x.base.in} ≤ ${br(x.base.cabo.iz)} A</td></tr>`).join('\n');
  const agrupL = r.map(x => `          <tr><td class="highlight" data-label="Tensão">${x.v} V</td><td data-label="Sozinho">${br(x.base.cabo.secao)} mm²</td><td data-label="2 circuitos">${br(x.agrup[0].cabo.secao)} mm²</td><td data-label="3 circuitos">${br(x.agrup[1].cabo.secao)} mm²</td></tr>`).join('\n');
  const distL = r.map(x => {
    const s = x.base.cabo.secao, i = N.TABELA36_B1.findIndex(l => l[0] === s), s2 = N.TABELA36_B1[i + 1][0];
    return `          <tr><td class="highlight" data-label="Tensão">${x.v} V</td><td data-label="Fio">${br(s)} mm²: até ${lmax(x.ib, s, x.v)} m</td><td data-label="Fio maior">${br(s2)} mm²: até ${lmax(x.ib, s2, x.v)} m</td></tr>`;
  }).join('\n');
  const notaAr = ar ? `\n      <div class="info-box"><h4>Disjuntor do ar-condicionado</h4><p>O cálculo direto dá ${principal.base.in} A, mas o compressor tem corrente de partida alta. Use o disjuntor indicado no manual (curva C). Com fio de ${br(principal.base.cabo.secao)} mm², qualquer disjuntor até ${br(principal.base.cabo.iz, 0)} A continua protegendo o fio. Se o manual pedir mais que isso, suba o fio.</p></div>` : '';
  const folga = principal.base.cabo.iz - principal.base.in < 1 && !ar ? `\n      <div class="warn-box"><h4>Sem folga</h4><p>Em ${principal.v} V o disjuntor de ${principal.base.in} A fica igual à capacidade do fio de ${br(principal.base.cabo.secao)} mm². Se o circuito passar junto com outros, em local quente ou for longo, use ${br(principal.agrup[0].cabo.secao)} mm².</p></div>` : '';
  const cuid = CUIDADOS[a.tipo].map(c => `        <div class="step"><h4>${c[0]}</h4><p>${c[1]}</p></div>`).join('\n');
  return `  <section>
    <div class="section-inner">
      <div class="answer">
        <h2>Resposta rápida</h2>
        <p>${resumo} Acima de 10 A a NBR 5410 pede circuito independente (item 9.5.3.1); sempre com fio terra.${faixa} Confira a corrente na etiqueta do seu aparelho.</p>
      </div>
    </div>
  </section>
  <section>
    <div class="section-inner">
      <h2>Fio e disjuntor para ${a.nome}</h2>
      <p class="section-note">Cobre, isolação PVC, eletroduto embutido em alvenaria (B1), 30 °C, circuito sozinho no eletroduto. ${N.EDICAO}, Tabelas 36 e 47.</p>
      <table class="full-table">
        <thead><tr><th>Tensão</th><th>Corrente</th><th>Fio mínimo</th><th>Disjuntor mínimo</th><th>Ib ≤ In ≤ Iz</th></tr></thead>
        <tbody>
${linhas}
        </tbody>
      </table>${notaAr}${folga}
      <h2 style="margin-top:40px">Se passar junto com outros circuitos</h2>
      <p class="section-note">Cabos agrupados no mesmo eletroduto conduzem menos corrente (Tabela 42: 0,80 para 2 circuitos, 0,70 para 3). Fio mínimo em cada caso:</p>
      <table class="full-table">
        <thead><tr><th>Tensão</th><th>Sozinho</th><th>2 circuitos</th><th>3 circuitos</th></tr></thead>
        <tbody>
${agrupL}
        </tbody>
      </table>
      <h2 style="margin-top:40px">Distância máxima do quadro</h2>
      <p class="section-note">Até onde a queda de tensão fica em 4% (item 6.2.7), com o cobre a 70 °C. Distância só de ida.</p>
      <table class="full-table">
        <thead><tr><th>Tensão</th><th>Fio mínimo</th><th>Um número acima</th></tr></thead>
        <tbody>
${distL}
        </tbody>
      </table>
    </div>
  </section>
  <section style="background:var(--surface)">
    <div class="section-inner">
      <h2>Calcule pela etiqueta</h2>
      <p class="section-note">Já vem com ${mil(a.p)} W em ${principal.v} V. Troque pela potência elétrica da etiqueta.</p>
      <div class="calc-mini" style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end">
        <label style="display:flex;flex-direction:column;gap:6px;font-size:13px">Potência (W)<input id="ap" type="number" min="0" value="${a.p}" style="padding:10px;border-radius:6px;border:1px solid var(--border);background:var(--dark);color:var(--text);width:140px"></label>
        <label style="display:flex;flex-direction:column;gap:6px;font-size:13px">Tensão<select id="av" style="padding:10px;border-radius:6px;border:1px solid var(--border);background:var(--dark);color:var(--text)"><option value="127"${principal.v === 127 ? ' selected' : ''}>127 V</option><option value="220"${principal.v === 220 ? ' selected' : ''}>220 V</option></select></label>
        <label style="display:flex;flex-direction:column;gap:6px;font-size:13px">Circuitos no eletroduto<select id="ac" style="padding:10px;border-radius:6px;border:1px solid var(--border);background:var(--dark);color:var(--text)"><option>1</option><option>2</option><option>3</option></select></label>
      </div>
      <p id="ao" style="margin-top:16px;line-height:1.8" aria-live="polite"></p>
      <p style="font-size:13px;color:var(--muted)">Mais opções na <a href="/calculadora-disjuntor.html" style="color:var(--yellow)">calculadora de disjuntor</a> e na <a href="/calculadora-bitola-cabo.html" style="color:var(--yellow)">calculadora de bitola</a>.</p>
    </div>
  </section>
  <section>
    <div class="section-inner">
      <h2>Cuidados na instalação</h2>
${a.tipo === 'chuveiro' ? '<!--dx:ligacao-chuveiro--><!--/dx:ligacao-chuveiro-->\n' : ''}      <div class="steps">
${cuid}
      </div>
    </div>
  </section>
`;
}

const SCRIPT = `<script src="/nbr5410.js?v=1"></script>
<script>
(function(){
  var f=function(n){return String(Math.round(n*10)/10).replace('.',',');};
  function calc(){
    var p=parseFloat(document.getElementById('ap').value), v=parseFloat(document.getElementById('av').value), c=parseInt(document.getElementById('ac').value,10), o=document.getElementById('ao');
    if(!(p>0)){o.textContent='Informe a potência em watts.';return;}
    var ib=NBR5410.corrente(p,v), r=NBR5410.dimensionar(ib,{tipo:'forca',circuitos:c});
    if(!r||!r.cabo){o.textContent='Corrente acima do alcance desta ferramenta. Procure um profissional habilitado.';return;}
    o.innerHTML='Corrente: <strong>'+f(ib)+' A</strong> · Disjuntor mínimo: <strong>'+r.in+' A</strong> · Fio: <strong>'+f(r.cabo.secao)+' mm²</strong> (Iz '+f(r.cabo.iz)+' A)';
  }
  ['ap','av','ac'].forEach(function(id){document.getElementById(id).addEventListener('input',calc);});
  calc();
})();
</script>
`;

function montar({ slug, titulo, desc, crumb, h1, sub, corpoHtml, ld, script = '' }) {
  const m = fs.readFileSync(MODELO, 'utf8');
  let head = m.slice(0, m.indexOf('</head>'));
  const oldT = head.match(/<title>([^<]*)<\/title>/)[1];
  const oldD = head.match(/<meta name="description" content="([^"]*)"/)[1];
  head = head.split(oldT).join(titulo).split(oldD).join(desc).split(BASE + 'diferenca-tug-tue.html').join(BASE + slug)
    .replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>\n?/g, '');
  head += ld.map(x => `<script type="application/ld+json">${JSON.stringify(x)}</script>\n`).join('');
  const meio = m.slice(m.indexOf('</head>'), m.indexOf('<main id="conteudo">'));
  const fim = m.slice(m.indexOf('</main>')).replace('</body>', script + '</body>');
  const main = `<main id="conteudo">
  <div class="page-hero">
    <p class="breadcrumb"><a href="/index.html">Início</a> → ${crumb}</p>
    <h1>${h1}</h1>
    <p class="page-sub">${sub}</p>
    <p style="font-size:13px;color:#888;margin-top:14px">Última revisão: <time datetime="2026-11-17">17 de novembro de 2026</time> · <a href="/sobre.html#metodologia" style="color:var(--yellow)">Como elaboramos este conteúdo</a></p>
  </div>
${corpoHtml}<!-- editorial-stamp --><aside></aside>`;
  fs.writeFileSync(slug, head + meio + main + fim);
}

const migalha = (itens) => ({ '@context': 'https://schema.org', '@type': 'BreadcrumbList',
  itemListElement: [['Início', BASE]].concat(itens).map(([name, item], i) => ({ '@type': 'ListItem', position: i + 1, name, item })) });

function tituloCurto(a, x) {
  if (a.tipo === 'ar') return `${a.curto}: Corrente, Fio e Disjuntor`;
  const resp = `${br(x.rec.cabo.secao)} mm² e ${x.rec.in} A`;
  const base = `Fio e Disjuntor para ${a.curto}: ${resp}`;
  const comV = `${base} (${x.v} V)`;
  return comV.length <= 60 ? comV : base;
}

function pagina(a) {
  const slug = `fio-e-disjuntor-${a.slug}.html`;
  const r = a.v.map(v => calcular(a, v));
  const faq = FAQ[a.tipo](mil(a.p));
  const faqHtml = `  <section>\n    <div class="section-inner">\n      <h2>Perguntas frequentes</h2>\n${faq.map(([q, t]) => `      <div class="info-box" style="margin-top:12px"><h4>${q}</h4><p>${t}</p></div>`).join('\n')}\n      <p class="section-note" style="margin-top:24px">Outros aparelhos: <a href="/fio-e-disjuntor-por-aparelho.html" style="color:var(--yellow)">tabela de fio e disjuntor por aparelho</a>.</p>\n    </div>\n  </section>\n`;
  montar({
    slug,
    titulo: tituloCurto(a, r[0]),
    desc: a.tipo === 'ar'
      ? `Quantos amperes puxa: ` + r.map(x => `cerca de ${br(x.ib)} A em ${x.v} V`).join(' e ') + `. Fio de ${br(r[0].base.cabo.secao)} mm² e disjuntor do manual, curva C, em circuito próprio. Calculadora pela etiqueta.`
      : `${a.curto} — ` + r.map(x => `${x.v} V: ${br(x.ib)} A, fio ${br(x.rec.cabo.secao)} mm², disjuntor ${x.rec.in} A`).join(' · ') + '. Tabela, calculadora e cuidados.',
    crumb: `<a href="/fio-e-disjuntor-por-aparelho.html">Por aparelho</a> → ${a.curto}`,
    h1: `Qual fio e disjuntor para <em>${a.nome}</em>?`,
    sub: 'Resposta direta pela NBR 5410, com o efeito do agrupamento de circuitos e a distância máxima até o quadro.',
    corpoHtml: corpo(a) + faqHtml,
    ld: [migalha([['Fio e disjuntor por aparelho', BASE + 'fio-e-disjuntor-por-aparelho.html'], [a.curto, BASE + slug]]),
      { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq.map(([q, t]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: t } })) }],
    script: SCRIPT,
  });
  return { slug, a, r };
}

// Página índice com todos os aparelhos (os existentes e os gerados)
function indice(geradas) {
  const extras = [
    ['fio-e-disjuntor-chuveiro-5500w.html', 'Chuveiro 5500 W', 5500, 220],
    ['fio-e-disjuntor-ar-condicionado-12000-btu.html', 'Ar-condicionado 12000 BTUs', 1200, 220, 'ar'],
    ['torneira-eletrica.html', 'Torneira elétrica 5500 W', 5500, 220],
    ['carregador-veiculo-eletrico.html', 'Carregador de carro elétrico 7,4 kW', 7400, 220],
  ];
  const itens = extras.concat(geradas.map(g => [g.slug, g.a.curto, g.a.p, g.a.v[0], g.a.tipo]))
    .map(([href, nome, p, v, tipo]) => { const ib = N.corrente(p, v), d = N.dimensionar(ib, { tipo: 'forca' }); return { href, nome, p, v, ib, d, tipo }; })
    .sort((x, y) => x.ib - y.ib);
  const rows = itens.map(i => `          <tr><td class="highlight" data-label="Aparelho"><a href="/${i.href}" style="color:var(--yellow)">${i.nome}</a></td><td data-label="Tensão">${i.v} V</td><td data-label="Corrente">${br(i.ib)} A</td><td data-label="Fio">${br(i.d.cabo.secao)} mm²</td><td data-label="Disjuntor">${i.tipo === 'ar' ? 'do manual, curva C (até ' + br(i.d.cabo.iz, 0) + ' A)' : i.d.in + ' A'}</td></tr>`).join('\n');
  return `  <section>
    <div class="section-inner">
      <div class="answer"><h2>Como ler a tabela</h2><p>Valores mínimos para o aparelho sozinho no circuito, com cobre, PVC, eletroduto embutido e 30 °C (${N.EDICAO}). Aparelhos acima de 10 A precisam de circuito exclusivo. Clique no aparelho para ver 127 V, agrupamento, distância máxima e cuidados.</p></div>
      <table class="full-table" style="margin-top:28px">
        <thead><tr><th>Aparelho</th><th>Tensão</th><th>Corrente</th><th>Fio mínimo</th><th>Disjuntor mínimo</th></tr></thead>
        <tbody>
${rows}
        </tbody>
      </table>
      <p class="section-note" style="margin-top:16px">Potências típicas. A corrente certa está na etiqueta do aparelho. Para outro valor, use a <a href="/calculadora-disjuntor.html" style="color:var(--yellow)">calculadora de disjuntor</a>.</p>
    </div>
  </section>
`;
}

// ---------------------------------------------------------------- Fio X mm² aguenta quantos amperes
const FIOS = [
  { s: 1.5, slug: '1-5mm', usos: ['Circuitos de iluminação (é a seção mínima para iluminação, Tabela 47)', 'Não é permitido em tomadas: para força o mínimo é 2,5 mm²'] },
  { s: 4, slug: '4mm', usos: ['Chuveiro de até 5500 W em 220 V', 'Torneira elétrica de 4500 a 5500 W em 220 V', 'Forno elétrico em 127 V', 'Circuitos de 20 A agrupados no mesmo eletroduto'] },
  { s: 6, slug: '6mm', usos: ['Chuveiro de 6800 a 7800 W em 220 V', 'Cooktop de indução de 4 bocas', 'Carregador de carro elétrico de 7,4 kW', 'Ar-condicionado grande ou central em 220 V'] },
  { s: 10, slug: '10mm', usos: ['Chuveiro de 5500 W em 127 V', 'Carregador de carro elétrico com folga ou circuito longo', 'Alimentador de quadro de apartamento pequeno'] },
  { s: 16, slug: '16mm', usos: ['Alimentador do quadro de uma casa (depende da demanda e da distribuidora)', 'Circuitos de 50 a 63 A'] },
];
const tipoFio = s => s === 1.5 ? 'iluminacao' : 'forca';
function paginaFio(F) {
  const linha = N.TABELA36_B1.find(l => l[0] === F.s), iz2 = linha[1], iz3 = linha[2];
  const epr = N.TABELA37_B1.find(l => l[0] === F.s)[1]; // cabo de EPR/XLPE (90 °C), p. ex. 0,6/1 kV
  const maxDisj = iz => N.DISJUNTORES.filter(d => d <= iz).pop();
  const dmax = maxDisj(iz2), S = br(F.s);
  const conds = [['Sozinho no eletroduto, 30 °C', 30, 1], ['2 circuitos juntos', 30, 2], ['3 circuitos juntos', 30, 3], ['Local a 40 °C (forro, telhado)', 40, 1], ['3 circuitos juntos a 40 °C', 40, 3]];
  const linhaEpr = `          <tr><td class="highlight" data-label="Situação">Cabo de EPR ou XLPE (90 °C), sozinho, 30 °C</td><td data-label="Aguenta">${br(epr)} A</td><td data-label="Disjuntor máximo">${maxDisj(epr)} A</td></tr>`;
  const linhasCond = conds.map(([n, t, c]) => { const iz = iz2 * N.FATOR_TEMPERATURA_PVC[t] * N.FATOR_AGRUPAMENTO[c], d = maxDisj(iz);
    return `          <tr><td class="highlight" data-label="Situação">${n}</td><td data-label="Aguenta">${br(Math.floor(iz * 10) / 10)} A</td><td data-label="Disjuntor máximo">${d ? d + ' A' : '—'}</td></tr>`; }).join('\n');
  const pot = [127, 220].map(v => `          <tr><td class="highlight" data-label="Tensão">${v} V</td><td data-label="Disjuntor">${dmax} A</td><td data-label="Potência máxima">${mil(dmax * v)} W</td><td data-label="Distância máx.">${lmax(dmax, F.s, v)} m</td></tr>`).join('\n');
  const slug = `fio-${F.slug}-quantos-amperes.html`;
  const faq = [
    [`Fio de ${S} mm² aguenta quantos watts?`, `Com disjuntor de ${dmax} A: até ${mil(dmax * 127)} W em 127 V e ${mil(dmax * 220)} W em 220 V, com o fio sozinho no eletroduto. Agrupado ou em local quente, menos.`],
    [`Qual disjuntor usar com fio de ${S} mm²?`, `No máximo ${dmax} A na condição de referência (Iz = ${br(iz2)} A). Com outros circuitos no mesmo eletroduto o limite cai; veja a tabela acima.`],
    [`Cabo de ${S} mm² 1 kV aguenta mais amperes?`, `Depende da isolação, não da tensão do cabo. Um cabo 0,6/1 kV com isolação de PVC (70 °C) segue a mesma tabela: ${br(iz2)} A. Com isolação de EPR ou XLPE (90 °C), aguenta ${br(epr)} A (Tabela 37), desde que bornes e disjuntor também suportem 90 °C. Confira a isolação no catálogo do cabo.`],
    ['Flexível e rígido aguentam a mesma corrente?', 'Sim. Na Tabela 36 a capacidade depende da seção, do material, da isolação e do método de instalação, não do tipo de encordoamento.'],
  ];
  const corpoHtml = `  <section>
    <div class="section-inner">
      <div class="answer">
        <h2>Resposta rápida</h2>
        <p>O fio ou cabo de <strong>${S} mm²</strong> com isolação de PVC aguenta <strong>${br(iz2)} A</strong> com 2 condutores carregados (circuito monofásico ou bifásico) e <strong>${br(iz3)} A</strong> com 3 (trifásico), em eletroduto embutido a 30 °C. O disjuntor máximo é de <strong>${dmax} A</strong>, o que dá até ${mil(dmax * 127)} W em 127 V e ${mil(dmax * 220)} W em 220 V.${F.s === 1.5 ? ' Só pode ser usado em iluminação.' : ''} Cabo de EPR ou XLPE (90 °C): <strong>${br(epr)} A</strong>.</p>
      </div>
    </div>
  </section>
  <section>
    <div class="section-inner">
      <h2>Quanto o fio de ${S} mm² aguenta em cada situação</h2>
      <p class="section-note">Cobre, isolação PVC, 2 condutores carregados. ${N.EDICAO}, Tabelas 36, 40 e 42.</p>
      <table class="full-table">
        <thead><tr><th>Situação</th><th>Aguenta</th><th>Disjuntor máximo</th></tr></thead>
        <tbody>
${linhasCond}
${linhaEpr}
        </tbody>
      </table>
      <h2 style="margin-top:40px">Em 220 V o cabo de ${S} mm² aguenta mais amperes?</h2>
      <p class="section-note" style="font-size:15px;line-height:1.7">Não. O limite é o aquecimento do cobre, então a corrente é a mesma em 127 V e em 220 V: ${br(iz2)} A com isolação de PVC. O que muda é a potência: com disjuntor de ${dmax} A, ${mil(dmax * 127)} W em 127 V e ${mil(dmax * 220)} W em 220 V.</p>
      <h2 style="margin-top:40px">Potência e distância máxima</h2>
      <p class="section-note">Com o disjuntor máximo, fio sozinho no eletroduto. Distância só de ida para queda de tensão de 4% (item 6.2.7), cobre a 70 °C.</p>
      <table class="full-table">
        <thead><tr><th>Tensão</th><th>Disjuntor</th><th>Potência máxima</th><th>Distância máxima</th></tr></thead>
        <tbody>
${pot}
        </tbody>
      </table>
    </div>
  </section>
  <section style="background:var(--surface)">
    <div class="section-inner">
      <h2>Onde o fio de ${S} mm² é usado</h2>
      <div class="steps">
${F.usos.map(u => `        <div class="step"><p>${u}</p></div>`).join('\n')}
      </div>
      <p class="section-note" style="margin-top:20px">Outras bitolas: ${FIOS.filter(x => x !== F).map(x => `<a href="/fio-${x.slug}-quantos-amperes.html" style="color:var(--yellow)">${br(x.s)} mm²</a>`).concat('<a href="/fio-2-5mm-quantos-amperes.html" style="color:var(--yellow)">2,5 mm²</a>').join(' · ')} · <a href="/bitola-de-fios.html" style="color:var(--yellow)">tabela completa</a> · <a href="/calculadora-bitola-cabo.html" style="color:var(--yellow)">calculadora de bitola</a></p>
    </div>
  </section>
  <section>
    <div class="section-inner">
      <!--dx:cabo--><!--/dx:cabo-->
      <h2>Perguntas frequentes</h2>
${faq.map(([q, t]) => `      <div class="info-box" style="margin-top:12px"><h4>${q}</h4><p>${t}</p></div>`).join('\n')}
    </div>
  </section>
`;
  montar({
    slug, titulo: `Fio ou Cabo de ${S} mm² Aguenta Quantos Amperes? (Tabela)`,
    desc: `Fio ou cabo de ${S} mm²: ${br(iz2)} A com PVC e ${br(epr)} A com EPR/XLPE (cabo 1 kV de 90 °C). Com 3 circuitos juntos cai para ${br(Math.floor(iz2 * 0.7 * 10) / 10)} A. Veja watts em 127 V e 220 V.`,
    crumb: `<a href="/bitola-de-fios.html">Bitola de fios</a> → ${S} mm²`,
    h1: `Fio ou cabo de ${S} mm² aguenta <em>quantos amperes?</em>`,
    sub: 'Capacidade pela NBR 5410, com agrupamento, temperatura, potência em 127 V e 220 V e distância máxima.',
    corpoHtml,
    ld: [migalha([['Bitola de fios', BASE + 'bitola-de-fios.html'], [`Fio ${S} mm²`, BASE + slug]]),
      { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq.map(([q, t]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: t } })) }],
  });
  return slug;
}

// ---------------------------------------------------------------- Tomada 10 A ou 20 A
function paginaTomada() {
  const faq = [
    ['Posso ligar plugue de 10 A em tomada de 20 A?', 'Pode. A tomada de 20 A aceita os dois plugues. O contrário não: o pino de 20 A é mais grosso e não entra na tomada de 10 A, de propósito.'],
    ['Posso usar adaptador para ligar plugue de 20 A em tomada de 10 A?', 'Não. O adaptador derrota a proteção do padrão: a tomada de 10 A passa a conduzir mais corrente do que suporta e aquece.'],
    ['Basta trocar a tomada de 10 A por uma de 20 A?', 'Só se o circuito for de 2,5 mm² ou mais e a soma dos aparelhos ligados nele couber no disjuntor. Trocar só a tomada não aumenta a capacidade do fio.'],
  ];
  const lin = [[10, '4,0 mm'], [20, '4,8 mm']].map(([a, p]) => `          <tr><td class="highlight" data-label="Tomada">${a} A</td><td data-label="Pino">${p}</td><td data-label="127 V">até ${mil(a * 127)} W</td><td data-label="220 V">até ${mil(a * 220)} W</td></tr>`).join('\n');
  const exemplos = [['Air fryer de 1.500 W', 1500], ['Micro-ondas (consumo de 1.400 W)', 1400], ['Ferro de passar de 1.200 W', 1200], ['Secador de cabelo de 2.000 W', 2000], ['Geladeira de 250 W', 250], ['Notebook (65 W)', 65]]
    .map(([n, p]) => `          <tr><td class="highlight" data-label="Aparelho">${n}</td><td data-label="127 V">${p / 127 > 10 ? '20 A' : '10 A'} (${br(p / 127)} A)</td><td data-label="220 V">${p / 220 > 10 ? '20 A' : '10 A'} (${br(p / 220)} A)</td></tr>`).join('\n');
  montar({
    slug: 'tomada-10a-ou-20a.html',
    titulo: 'Tomada 10 A ou 20 A: Quantos Watts Cada Uma Aguenta',
    desc: 'Tomada de 10 A aguenta até 1.270 W em 127 V e 2.200 W em 220 V; a de 20 A, até 2.540 W e 4.400 W. Como saber qual usar e por que não usar adaptador.',
    crumb: 'Tomada 10 A ou 20 A',
    h1: 'Tomada de <em>10 A ou 20 A</em>?',
    sub: 'Quantos watts cada tomada aguenta, como reconhecer pelo pino e quais aparelhos precisam da de 20 A.',
    corpoHtml: `  <section>
    <div class="section-inner">
      <div class="answer"><h2>Resposta rápida</h2><p>A tomada de <strong>10 A</strong> aguenta até <strong>1.270 W em 127 V</strong> e <strong>2.200 W em 220 V</strong>. A de <strong>20 A</strong> aguenta o dobro: 2.540 W e 4.400 W. Aparelho com plugue de pino grosso (4,8 mm) é de 20 A e só entra em tomada de 20 A.</p></div>
      <table class="full-table" style="margin-top:28px">
        <thead><tr><th>Tomada</th><th>Diâmetro do pino</th><th>127 V</th><th>220 V</th></tr></thead>
        <tbody>
${lin}
        </tbody>
      </table>
      <p class="section-note" style="margin-top:12px">Padrão brasileiro de plugues e tomadas (ABNT NBR 14136). Acima de 20 A não existe plugue: o aparelho é ligado direto, como chuveiro e cooktop.</p>
    </div>
  </section>
  <section style="background:var(--surface)">
    <div class="section-inner">
      <h2>Qual tomada cada aparelho precisa</h2>
      <table class="full-table">
        <thead><tr><th>Aparelho</th><th>Em 127 V</th><th>Em 220 V</th></tr></thead>
        <tbody>
${exemplos}
        </tbody>
      </table>
      <div class="info-box"><h4>A tomada não manda sozinha</h4><p>A tomada de 20 A precisa estar num circuito com fio de pelo menos 2,5 mm² e disjuntor de até 20 A. Para não deixar a proteção acima do que a tomada suporta, use tomadas de 20 A em circuitos com disjuntor de 16 A ou 20 A. Veja <a href="/fio-e-disjuntor-por-aparelho.html" style="color:var(--yellow)">fio e disjuntor por aparelho</a>.</p></div>
    </div>
  </section>
  <section>
    <div class="section-inner">
      <h2>Perguntas frequentes</h2>
${faq.map(([q, t]) => `      <div class="info-box" style="margin-top:12px"><h4>${q}</h4><p>${t}</p></div>`).join('\n')}
    </div>
  </section>
`,
    ld: [migalha([['Tomada 10 A ou 20 A', BASE + 'tomada-10a-ou-20a.html']]),
      { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq.map(([q, t]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: t } })) }],
  });
  return 'tomada-10a-ou-20a.html';
}

const geradas = APARELHOS.map(pagina);
const fios = FIOS.map(paginaFio);
const tomada = paginaTomada();
montar({
  slug: 'fio-e-disjuntor-por-aparelho.html',
  titulo: 'Fio e Disjuntor por Aparelho: Tabela Completa — Guia Elétrica Fácil',
  desc: 'Fio e disjuntor de chuveiro, ar-condicionado, cooktop, forno, micro-ondas, air fryer, máquina de lavar, geladeira e mais, em ordem de corrente.',
  crumb: 'Fio e disjuntor por aparelho',
  h1: 'Fio e disjuntor <em>por aparelho</em>',
  sub: 'Corrente, fio mínimo e disjuntor dos aparelhos mais comuns da casa, em ordem de corrente.',
  corpoHtml: indice(geradas),
  ld: [migalha([['Fio e disjuntor por aparelho', BASE + 'fio-e-disjuntor-por-aparelho.html']])],
});
console.log(['fio-e-disjuntor-por-aparelho.html', tomada].concat(fios, geradas.map(g => g.slug)).join(' '));
