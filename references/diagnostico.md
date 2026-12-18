# Diagnóstico: moldura voltou ou layout errado

Rode os snippets no console do DevTools com o **contexto do iframe do componente** selecionado (menu de contexto do console, item `html5component.mge`). Assim `parent` é o `Dashboard.html5`, igual ao que o bloco vê.

## 0. O bloco está rodando?

```javascript
!!parent.document.getElementById('molduraoff-estilo')   // true = o bloco rodou e injetou o <style>
```

`false`:
- bloco ausente ou fora do `<body>` → `python scripts/aplicar_molduraoff.py --conferir arquivo.jsp`;
- erro de JS antes do bloco interrompeu o script → veja erros no console;
- origem cruzada: `parent.document` lança `SecurityError` → sem contorno pelo componente.

## 1. Seletores existem nesta versão?

```javascript
var pd = parent.document;
['.DashWindow-Container', '.DashWindow-TopBar-Title', '.VCompactBar', '.gwt-Button.chartConfigButton', '.dashWindow-size']
  .map(function (s) { return s + ': ' + pd.querySelectorAll(s).length; }).join('\n');
```

Algum com `0` e a moldura ainda visível: a versão do Sankhya renomeou a classe. Inspecione o elemento visível (botão direito → Inspecionar), ache a classe semântica nova (nunca a ofuscada, tipo `GLVY3WBPVC`) e atualize `assets/molduraoff.js` e o `@versao`.

## Tabela de sintomas

| Sintoma | Causa provável | Ajuste |
|---|---|---|
| Faixa cinza com ícones, sem texto | Snippet antigo escondia só o texto do título | Trocar pelo bloco completo; `--conferir` aponta as linhas antigas |
| Faixa branca de ~27px no topo | Área do gadget ainda com `top: 27px` | Conferir `.DashWindow-Container` (passo 1); ver se outro `top` inline veio depois do bloco |
| Faixa de ~20px à direita | Wrapper de `.VCompactBar` visível | Passo 1 para `.VCompactBar` |
| Última coluna cortada; certo ao maximizar | Sankhya mediu a área com moldura e o `resize` não fez o GWT remedir | Testar `top.dispatchEvent(new Event('resize'))` no console; se resolver, trocar o alvo do evento no bloco. Último recurso: ajustar o `width` inline da `.raiz` |
| Rodapé "tela personalizada" ainda aparece | Seletor do aviso mudou ou a camada não tem `position: absolute` serializado com espaço | Snippet do aviso abaixo |
| Rodapé some mas sobra faixa vazia | Irmã da camada usa altura diferente da camada (margem, borda) | Snippet do aviso abaixo; comparar `top`/`bottom` das irmãs com a altura |
| Moldura volta depois de alguns segundos | Relayout do GWT após as repetições e fora do que o `MutationObserver` vê (só atributo mudou) | Acrescentar `attributes: true, attributeFilter: ['style']` ao observer, com cuidado para não entrar em laço |
| Gadgets vizinhos perderam a moldura | Esperado desde a v1.1.0: o bloco limpa todas as janelas do `Dashboard.html5` | Nenhum. Para manter a moldura de algum gadget, não use o bloco nesse dashboard |
| Algum gadget do dashboard ainda tem faixa no topo | Bloco anterior à v1.1.0 (só ajustava o primeiro `.DashWindow-Container`) | Atualize com `scripts/aplicar_molduraoff.py` |
| Barra de um gadget diferente da do vizinho, ou rodapé de gadget sem o bloco cortado | Bloco anterior à v1.2.0 (não padronizava os vizinhos) | Atualize com `scripts/aplicar_molduraoff.py` |
| Gadget vizinho perdeu a barra de rolagem própria | Desde a v1.2.0 o bloco injeta `::-webkit-scrollbar` genérico em todos os gadgets e, com a mesma especificidade, vence a regra genérica do vizinho | No vizinho, declare a barra no elemento que rola (ex.: `.grade::-webkit-scrollbar`): seletor com classe é mais específico e continua valendo (validado no Sankhya em 17/12/2026, v1.2.0) |
| Duas barras de rolagem | Raiz em `100vh` e `body` com overflow | `html, body { overflow: hidden; }` |
| Barra de rolagem com setas no Chrome | `scrollbar-color` aplicado fora do `@supports` | Manter `scrollbar-color` só dentro de `@supports not selector(::-webkit-scrollbar)` |

## Snippet do aviso de tela personalizada

```javascript
for (var w = parent; ; w = w.parent) {
  try {
    var infos = w.document.querySelectorAll('.Info-panelTelaPersonalizada');
    Array.prototype.forEach.call(infos, function (info) {
      var envolve = info.closest('div[style*="position: absolute"]');
      var camada = envolve && envolve.parentElement;
      console.log(w.location.pathname, { envolve: envolve, camada: camada,
        altura: camada && (camada.style.height || camada.offsetHeight),
        irmas: camada && Array.prototype.map.call(camada.parentElement.children, function (i) { return [i.style.top, i.style.bottom]; }) });
    });
  } catch (e) { console.log('outra origem'); }
  if (w === top) break;
}
```

- `envolve: null` → o atributo `style` não tem `position: absolute` com espaço; ajuste o seletor (ex.: `div[style*="position:absolute"], div[style*="position: absolute"]`).
- `altura` diferente do `top`/`bottom` das irmãs → a comparação exata falha; compare com tolerância ou use a altura de `offsetHeight`.

## Depois de corrigir o bloco

1. Suba o `@versao` em `assets/molduraoff.js` (e no CSS, se mudou).
2. `python -m unittest scripts/test_aplicar_molduraoff.py`.
3. Valide no simulador (`tests/simulador/index.html`) e no Sankhya real.
4. Reaplique nos componentes: `python scripts/aplicar_molduraoff.py <arquivos>` troca a versão antiga entre os marcadores.
