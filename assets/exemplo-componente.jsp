<%@ page language="java" contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isELIgnored="true" %>
<%@ taglib prefix="snk" uri="/WEB-INF/tld/sankhyaUtil.tld" %>
<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<snk:load/>
<style>
  /* Raiz ocupa a área toda e rola por dentro: overflow hidden no body evita a barra externa. */
  html, body { height: 100%; overflow: hidden; }
  body { font: 14px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
  .raiz-componente { height: 100vh; display: flex; flex-direction: column; }
  .grade { flex: 1; overflow: auto; }
</style>
<!-- sankhya-bi-molduraoff-css:inicio v1.2.0 -->
<style>
/* sankhya-bi-molduraoff @versao 1.2.0
 * Barra de rolagem fina, sem setas, no tom do Design System, com trilho sólido:
 * sem moldura os gadgets encostam e o trilho transparente some no vizinho.
 * No Chrome 121+ scrollbar-color faz o navegador ignorar ::-webkit-scrollbar,
 * por isso scrollbar-color só entra no navegador sem ::-webkit-scrollbar (Firefox).
 */
html, body { margin: 0; }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track, ::-webkit-scrollbar-corner { background: #F1F3F5; }
::-webkit-scrollbar-thumb { background: #C9CCD1; border: 2px solid transparent; border-radius: 99px; background-clip: padding-box; }
::-webkit-scrollbar-thumb:hover { background-color: #8F96A3; }
@supports not selector(::-webkit-scrollbar) { * { scrollbar-width: thin; scrollbar-color: #C9CCD1 #F1F3F5; } }
</style>
<!-- sankhya-bi-molduraoff-css:fim -->
</head>
<body>
<div class="raiz-componente">
  <h1>Título do componente</h1>
  <div class="grade" id="grade">Carregando...</div>
</div>
<script>
  executeQuery("SELECT CODEMP, NOMEFANTASIA FROM TSIEMP ORDER BY CODEMP", [],
    function (value) {
      var linhas = JSON.parse(value);
      document.getElementById('grade').textContent = linhas.length + ' empresas';
    },
    function (erro) { document.getElementById('grade').textContent = 'Erro: ' + erro; });
</script>
<!-- sankhya-bi-molduraoff:inicio v1.2.0 -->
<script>
/* sankhya-bi-molduraoff @versao 1.2.0
 * Remove a moldura que o Sankhya desenha em volta de um componente HTML5 de BI:
 * barra de título com ícones, botão de configuração GWT, barra vertical de 20px,
 * deslocamento de 27px no topo, folgas/bordas da janela do gadget e o aviso
 * "Você está em uma tela personalizada" quando aberto por lançador.
 * Precisa rodar DENTRO do iframe do componente (html5component.mge).
 * Dashboard com vários gadgets: limpa todas as janelas (.DashWindow), com ou sem o bloco,
 * e dá a todas a mesma barra de rolagem.
 * ES5 de propósito: roda em qualquer navegador que abre o Sankhya, sem transpilar.
 */
(function () {
  // Fora de iframe (prévia local do arquivo) não há moldura para remover.
  if (window === window.parent) return;
  try {
    var pd = parent.document;
    var cada = function (raiz, seletor, fn) { Array.prototype.forEach.call(raiz.querySelectorAll(seletor), fn); };
    if (!pd.getElementById('molduraoff-estilo')) {
      var estiloPai = pd.createElement('style');
      estiloPai.id = 'molduraoff-estilo';
      // Vale para o Dashboard.html5 inteiro: todas as janelas perdem barra de título e botão de config.
      estiloPai.textContent =
        '.VCompactBar, .gwt-Button.chartConfigButton { display: none !important; } ' +
        'table:has(.DashWindow-TopBar-Title) { display: none !important; }';
      pd.head.appendChild(estiloPai);
    }

    // Folgas e bordas da janela do gadget: zera nos ancestrais do iframe até a raiz do Dashboard.html5.
    var semFolgas = function (iframe) {
      for (var n = iframe; n && n !== pd.documentElement; n = n.parentElement) {
        ['margin', 'padding', 'border', 'box-shadow'].forEach(function (p) { n.style.setProperty(p, '0', 'important'); });
        if (n.classList.contains('dashWindow-size')) {
          n.style.setProperty('width', '100%', 'important');
          n.style.setProperty('height', '100%', 'important');
        }
      }
    };

    // Esconde a camada do aviso e devolve a altura dela às camadas irmãs (GWT posiciona por top/bottom inline em px).
    var semAviso = function (d) {
      Array.prototype.forEach.call(d.querySelectorAll('.Info-panelTelaPersonalizada'), function (info) {
        var envolve = info.closest('div[style*="position: absolute"]');
        var camada = envolve && envolve.parentElement;
        if (!camada || camada === d.body) return;
        var alt = parseFloat(camada.style.height) || camada.offsetHeight;
        camada.style.setProperty('display', 'none', 'important');
        Array.prototype.forEach.call(camada.parentElement.children, function (irmao) {
          ['top', 'bottom'].forEach(function (p) {
            if (parseFloat(irmao.style[p]) === alt) irmao.style.setProperty(p, '0px', 'important');
          });
        });
      });
    };

    // Sem moldura os gadgets encostam uns nos outros: todos recebem a mesma barra fina de trilho sólido
    // (as mesmas regras de molduraoff.css) e body sem margem, senão a margem padrão de 8px corta o rodapé.
    var estiloGadget =
      'html, body { margin: 0; } ' +
      '::-webkit-scrollbar { width: 10px; height: 10px; } ' +
      '::-webkit-scrollbar-track, ::-webkit-scrollbar-corner { background: #F1F3F5; } ' +
      '::-webkit-scrollbar-thumb { background: #C9CCD1; border: 2px solid transparent; border-radius: 99px; background-clip: padding-box; } ' +
      '::-webkit-scrollbar-thumb:hover { background-color: #8F96A3; } ' +
      '@supports not selector(::-webkit-scrollbar) { * { scrollbar-width: thin; scrollbar-color: #C9CCD1 #F1F3F5; } }';
    var padronizarGadget = function (iframe) {
      try {
        var d = iframe.contentDocument;
        if (!d || !d.head || d.getElementById('molduraoff-gadget')) return;
        var estilo = d.createElement('style');
        estilo.id = 'molduraoff-gadget';
        estilo.textContent = estiloGadget;
        d.head.appendChild(estilo);
      } catch (e) { /* gadget de outra origem: fica com a barra dele */ }
    };
    // Gadget que ainda carrega troca de documento no load e perde o estilo: reaplica nesse momento.
    var vigiarGadget = function (iframe) {
      padronizarGadget(iframe);
      if (iframe.molduraoffVigiado) return;
      iframe.molduraoffVigiado = true;
      iframe.addEventListener('load', function () { padronizarGadget(iframe); });
    };

    var esconderMoldura = function () {
      // Wrapper de cada janela fica deslocado 27px (altura da barra): puxa ao topo.
      cada(pd, '.DashWindow-Container', function (c) {
        if (c.parentElement) c.parentElement.style.setProperty('top', '0px', 'important');
      });
      // Wrapper da barra vertical (20px) continua ocupando espaço mesmo com a barra escondida.
      cada(pd, '.VCompactBar', function (vb) {
        if (vb.parentElement) vb.parentElement.style.setProperty('display', 'none', 'important');
      });
      semFolgas(window.frameElement);
      cada(pd, '.DashWindow iframe', semFolgas);
      cada(pd, '.DashWindow iframe', vigiarGadget);
      // Lançador (tela do menu configurada como dashboard): o aviso fica num documento acima do Dashboard.html5.
      for (var w = parent; ; w = w.parent) {
        try { semAviso(w.document); } catch (e) { /* outra origem */ }
        if (w === top) break;
      }
      // Fallback do :has(): esconde a tabela da barra e a tabela externa que só a envolve.
      cada(pd, '.DashWindow-TopBar-Title', function (t) {
        var tb = t.closest('table');
        if (!tb) return;
        tb.style.setProperty('display', 'none', 'important');
        var ext = tb.parentElement && tb.parentElement.closest('table');
        if (ext && !ext.querySelector('iframe')) ext.style.setProperty('display', 'none', 'important');
      });
    };

    // O Sankhya mede a área do gadget ao abrir, com a moldura ainda visível: repete e dispara resize para forçar o relayout.
    var reajustar = function () {
      esconderMoldura();
      try { parent.dispatchEvent(new Event('resize')); } catch (e) { /* GWT sem listener */ }
    };
    reajustar(); setTimeout(reajustar, 400); setTimeout(reajustar, 1500);

    // Barra ou aviso desenhados depois de 1,5 s, ou recolocados num relayout do GWT: reaplica quando o DOM ou o tamanho mudar.
    var agendado = null;
    var agendar = function () { clearTimeout(agendado); agendado = setTimeout(esconderMoldura, 100); };
    for (var wo = parent; ; wo = wo.parent) {
      try {
        new MutationObserver(agendar).observe(wo.document.body, { childList: true, subtree: true });
        wo.addEventListener('resize', agendar);
      } catch (e) { /* outra origem */ }
      if (wo === top) break;
    }
  } catch (e) { /* outra origem: sem acesso ao pai, a moldura fica */ }
})();
</script>
<!-- sankhya-bi-molduraoff:fim -->
</body>
</html>
