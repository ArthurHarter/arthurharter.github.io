/* Guia Elétrica Fácil — vitrine Mercado Livre (dados em produtos-ml.js).
   Uso: <div class="ml-box" data-ml="fio-6,disjuntor-40,chuveiro"></div> em qualquer página,
        ML.mostrar(elemento, ["disjuntor-32","fio-6"]) nas calculadoras,
        <div id="ml-vitrine"></div> na página de ofertas. */
(function(){
  var D = window.PRODUTOS_ML; if(!D) return;
  var CAT = {fio:'Fios e cabos', disjuntor:'Disjuntores', dr:'DR e DPS', chuveiro:'Chuveiros',
    ar:'Ar-condicionado', tomada:'Tomadas', quadro:'Quadros', ferramenta:'Ferramentas'};
  var esc = function(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};

  function escolher(tags, max){
    // 1º: um item por etiqueta (fio, disjuntor, aparelho); 2º: completa com as mesmas etiquetas;
    // etiqueta genérica (sem medida, ex. "quadro") usa os itens marcados como top da categoria.
    var out = [], usar = function(p){ if(out.length < max && out.indexOf(p) < 0){ out.push(p); return 1 } },
        bate = function(p, t){ return t.indexOf('-') < 0 ? p.cat === t && p.top : p.tags.indexOf(t) >= 0 };
    tags.forEach(function(t){ D.itens.some(function(p){ return bate(p, t) && usar(p) }) });
    tags.forEach(function(t){ D.itens.forEach(function(p){ if(bate(p, t)) usar(p) }) });
    return out;
  }

  function card(p, origem){
    return '<a class="ml-card" href="' + esc(p.link) + '" target="_blank" rel="sponsored noopener" data-ml-id="' + esc(p.id) + '" data-ml-origem="' + esc(origem) + '">' +
      (p.img ? '<img src="' + esc(p.img) + '" alt="" loading="lazy" width="96" height="96">' : '<span class="ml-ico">' + esc(CAT[p.cat] || '').charAt(0) + '</span>') +
      '<span class="ml-txt"><span class="ml-cat">' + esc(CAT[p.cat] || p.cat) + '</span><strong>' + esc(p.nome) + '</strong>' +
      (p.nota ? '<small>' + esc(p.nota) + '</small>' : '') + '<em>Ver preço →</em></span></a>';
  }

  function mostrar(el, tags, titulo){
    var itens = escolher(tags, 3); if(!itens.length){ el.hidden = true; return }
    el.hidden = false;
    el.innerHTML = '<div class="ml-head"><span>' + esc(titulo || 'Material para esta instalação') + '</span><small>Links de afiliado · lista revisada em ' + esc(D.revisado) + '</small></div>' +
      '<div class="ml-grid">' + itens.map(function(p){ return card(p, location.pathname) }).join('') + '</div>' +
      '<a class="ml-mais" href="/ofertas.html#' + esc(itens[0].cat) + '">Ver todos os materiais selecionados →</a>';
  }

  function vitrine(el){
    var cats = Object.keys(CAT).filter(function(c){ return D.itens.some(function(p){ return p.cat === c }) });
    el.innerHTML = '<div class="ml-filtros" role="tablist"><button data-c="" class="on">Todos</button>' +
      cats.map(function(c){ return '<button data-c="' + c + '">' + CAT[c] + '</button>' }).join('') +
      '</div><input class="ml-busca" type="search" placeholder="Buscar: 6 mm², 40 A, 7500 W…" aria-label="Buscar produto"><div class="ml-grid ml-todos"></div>';
    var grid = el.querySelector('.ml-todos'), busca = el.querySelector('.ml-busca'), cat = (location.hash || '#').slice(1);
    function render(){
      var q = busca.value.toLowerCase().replace(/\s/g, '');
      var lista = D.itens.filter(function(p){ return (!cat || p.cat === cat) && (!q || (p.nome + p.tags.join('')).toLowerCase().replace(/\s/g, '').indexOf(q) >= 0) });
      grid.innerHTML = lista.length ? lista.map(function(p){ return card(p, '/ofertas.html') }).join('') : '<p>Nada encontrado. Tente outra medida.</p>';
      el.querySelectorAll('.ml-filtros button').forEach(function(b){ b.classList.toggle('on', b.dataset.c === cat) });
    }
    el.querySelector('.ml-filtros').addEventListener('click', function(e){
      if(!e.target.dataset || e.target.dataset.c === undefined) return;
      cat = e.target.dataset.c; history.replaceState(null, '', cat ? '#' + cat : location.pathname); render();
    });
    busca.addEventListener('input', render); render();
  }

  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[data-ml-id]');
    if(a && window.gtag) gtag('event', 'clique_afiliado', {item_id: a.dataset.mlId, origem: a.dataset.mlOrigem, transport_type: 'beacon'});
  });

  window.ML = {mostrar: mostrar};
  document.querySelectorAll('.ml-box[data-ml]').forEach(function(el){ mostrar(el, el.dataset.ml.split(','), el.dataset.titulo) });
  var v = document.getElementById('ml-vitrine'); if(v) vitrine(v);
})();
