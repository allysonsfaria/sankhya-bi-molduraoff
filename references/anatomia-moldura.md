# Anatomia da moldura do Sankhya

Leia antes de alterar `assets/molduraoff.js`. Cada passo do bloco corresponde a um efeito descrito aqui.

## Níveis de documento

```
documento do topo (viewStack, Desktop, Construtor de Componentes de BI ou lançador)
 └ iframe Dashboard.html5          ← parent.document, visto de dentro do componente
    └ iframe html5component.mge    ← o JSP/HTML do componente (onde o bloco roda)
```

`Dashboard.html5` e `html5component.mge` são servidos pela mesma origem (`/mge`), por isso o componente consegue ler e alterar `parent.document`. Se alguma versão servir o iframe de outra origem, o acesso lança exceção e nada do bloco funciona.

## Dentro do Dashboard.html5 (resumo)

```
.DashWindow
 ├ div (top:0; height:27px)          ← barra de título: <table class="DashWindow-TopBar"> com .DashWindow-TopBar-Title e ícones
 ├ div (inset: 27px 0 0)             ← área do gadget: .DashWindow-Container → .m-LevelContainer → iframe do componente
 └ .GLVY3WBPVC > .VCompactBar (20px) ← barra vertical (checkbox "Esconder ao atualizar", "Atualizar", «)
.gwt-Button.chartConfigButton         ← botão de configuração sobreposto ao iframe
```

Dashboard com vários gadgets (conferido em Sankhya OM 4.36b244): o mesmo `Dashboard.html5` tem uma `.DashWindow` por gadget, cada uma com sua barra de título, `.DashWindow-Container` e `.chartConfigButton` (dentro de `.raiz`). A `.VCompactBar` é uma só, dentro de `.dyna-gadget`, fora das janelas:

```
.dyna-gadget
 ├ .DashWindow (gadget 1)
 ├ .DashWindow (gadget 2) …
 └ .GLVY3WBPVC > .VCompactBar
```

`GLVY3WBPVC` é nome ofuscado pelo GWT e muda entre builds. O bloco nunca o usa; chega ao wrapper por `.VCompactBar` → `parentElement`.

## Por que cada passo existe

| Passo do bloco | Efeito que corrige |
|---|---|
| `<style>` no pai com `.VCompactBar`, `.chartConfigButton`, `table:has(.DashWindow-TopBar-Title)` | Esconde barra vertical, botão de config e a tabela da barra de título. Esconder só o texto do título deixa a faixa cinza com os ícones. |
| `top: 0` no pai de **cada** `.DashWindow-Container` | A área continua deslocada 27px mesmo sem a barra: sobra faixa em branco no topo. |
| `display: none` no pai de cada `.VCompactBar` | O wrapper da barra vertical ocupa os 20px mesmo com a barra filha escondida. |
| Zerar `margin`, `padding`, `border`, `box-shadow` de cada iframe das janelas (e de `window.frameElement`) até a raiz; `.dashWindow-size` em 100% | Folgas e bordas das janelas. Com vários gadgets, todas as janelas são limpas; pegar só o primeiro elemento do documento deixava a faixa de 27px nas outras. |
| `closest('table')` e tabela externa sem iframe | Fallback para navegador sem `:has()`. |
| `parent.dispatchEvent(new Event('resize'))` | O Sankhya mede a área ao abrir (com moldura) e grava `width`/`height` inline em px na `.raiz`; só remede num `resize`. Sem isso, última coluna cortada até maximizar. |
| Repetir em 0, 400 ms e 1,5 s | A barra pode ser desenhada depois do iframe carregar. Tempos empíricos. |
| `MutationObserver` + `resize` em cada janela até `top` (debounce de 100 ms) | Barra ou aviso desenhados depois de 1,5 s, ou recolocados num relayout do GWT. |
| `semAviso` em cada documento de `parent` até `top` | Aviso do lançador (abaixo). |

## Aviso "Você está em uma tela personalizada"

Só aparece quando o componente é aberto por lançador (tela do menu configurada como dashboard). Não aparece no Construtor. Fica num documento acima do `Dashboard.html5` (até `top`), dentro de uma camada de layout GWT posicionada por `top`/`bottom`/`height` inline em px:

```html
<div style="width: 100%; height: 100%; position: absolute; inset: 0px;"><div><div class="Info-panelTelaPersonalizada" style="margin: 6px;">…<span id="avisoTelaPersonalizada">Você está em uma tela personalizada.</span>…<a class="gwt-Anchor" href="#">Saiba mais</a></div></div></div>
```

Esconder só o `.Info-panelTelaPersonalizada` deixa a camada ocupando a altura no rodapé. Por isso `semAviso`:

1. sobe do aviso até o `div[style*="position: absolute"]` que o envolve;
2. pega o pai dele (a camada), lê a altura (`style.height` ou `offsetHeight`) e esconde a camada;
3. nas camadas irmãs, troca para `0px` o `top` ou `bottom` inline igual a essa altura, devolvendo o espaço ao dashboard.

O seletor `div[style*="position: absolute"]` casa com o atributo `style` como o GWT o serializa (`position: absolute;`, com espaço). Se uma versão gravar sem espaço, o aviso deixa de ser achado: veja `diagnostico.md`.
