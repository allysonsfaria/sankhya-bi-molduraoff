---
name: sankhya-bi-molduraoff
description: Remove por completo a moldura que o Sankhya OM desenha em volta de componentes HTML5 de BI (JSP com snk:load ou HTML) — barra cinza de título com ícones de lápis/info/atualizar/expandir, botão de configuração GWT (chartConfigButton), faixa vertical de 20px (VCompactBar), faixa em branco de 27px no topo, última coluna cortada até maximizar, bordas/folgas do gadget e o aviso "Você está em uma tela personalizada. Saiba mais" do lançador — e troca a barra de rolagem por uma fina. Use SEMPRE que o usuário pedir para tirar/esconder/ocultar moldura, barra de título, cabeçalho cinza, ícones, borda ou aviso de tela personalizada de um dashboard ou gadget Sankhya, quando reclamar que o componente abre cortado, com faixa branca ou só fica certo ao maximizar, ou quando gerar/entregar QUALQUER componente HTML5 de BI do Sankhya (o bloco deve sair junto em todo componente novo), mesmo sem citar a palavra "moldura".
---

# sankhya-bi-molduraoff

Remove a moldura do Sankhya em volta de um componente HTML5 de BI e deixa o componente ocupando a área inteira já ao abrir, sem precisar maximizar.

## Quando aplicar

- Componente HTML5 novo (JSP com `<snk:load/>` ou HTML puro) gerado para o Construtor de Componentes de BI: o bloco sai junto, sempre. Quem entrega sem ele entrega a moldura completa.
- Componente existente com qualquer destes sintomas:
  - barra cinza no topo com o título e os ícones de lápis, informação, atualizar e expandir;
  - botão de configuração GWT sobreposto ao componente;
  - faixa vertical de 20px na lateral direita (checkbox "Esconder ao atualizar", "Atualizar", «);
  - faixa em branco no topo e última coluna cortada, que só corrigem ao maximizar ou redimensionar;
  - rodapé "Você está em uma tela personalizada. Saiba mais" cobrindo o fim do componente aberto por lançador (tela do menu configurada como dashboard);
  - barra de rolagem padrão com setas destoando do Design System.
- Componente com snippet antigo e parcial (só escondia `.chartConfigButton` ou o texto do título): trocar pelo bloco completo.

Não se aplica a telas do Construtor de Telas, relatórios Jasper nem telas `sankhya-js`/Design System fora de dashboard: lá não existe essa moldura.

## Por que esconder só a barra não basta

O componente roda em três níveis: documento do topo (Desktop, Construtor ou lançador) → iframe `Dashboard.html5` (`parent.document`) → iframe `html5component.mge` (o JSP). O `Dashboard.html5` posiciona a área do gadget 27px abaixo da barra e reserva 20px para a barra vertical. Pior: o Sankhya **mede a área ao abrir**, com a moldura ainda visível, e grava `width`/`height` em px. Esconder por CSS depois disso deixa o componente numa área menor que a visível. Por isso o bloco também puxa a área ao topo, esconde o wrapper da barra vertical, zera folgas da cadeia do iframe e dispara `resize` no pai para o GWT remedir. Detalhes do DOM em `references/anatomia-moldura.md`.

## Como aplicar

### Opção A: script (preferida para arquivo existente)

```bash
python scripts/aplicar_molduraoff.py caminho/do/componente.jsp            # insere ou atualiza
python scripts/aplicar_molduraoff.py --conferir caminho/*.jsp             # só relata (sai 1 se faltar)
python scripts/aplicar_molduraoff.py --sem-css caminho/do/componente.jsp  # sem a barra de rolagem fina
```

O script:
- insere o JS antes do último `</body>` (ou no fim do arquivo) e o CSS antes de `</head>` (ou junto do JS);
- usa marcadores `<!-- sankhya-bi-molduraoff:inicio vX -->` / `<!-- sankhya-bi-molduraoff:fim -->`, então reaplicar atualiza a versão sem duplicar;
- preserva codificação (JSP do Sankhya costuma ser ISO-8859-1) e quebra de linha;
- avisa as linhas de snippet antigo fora dos marcadores (`chartConfigButton`, `DashWindow-TopBar-Title`, `VCompactBar`, `Info-panelTelaPersonalizada`). Remova esse trecho à mão: os limites dele variam e apagar automático pode levar código do componente junto.

Rode o script a partir da pasta da skill ou passe o caminho completo dele. Ele lê `assets/molduraoff.js` e `assets/molduraoff.css`, que são a fonte única do bloco.

### Opção B: inline (componente novo sendo escrito agora)

Copie o conteúdo de `assets/molduraoff.js` dentro de um `<script>` no fim do `<body>`, depois do conteúdo e do `<snk:load/>`, e `assets/molduraoff.css` num `<style>` no `<head>`. Use os mesmos marcadores do script para que `--conferir` reconheça. Exemplo completo em `assets/exemplo-componente.jsp`.

Regras do bloco:
- Inline, não `<script src>`: o componente é um arquivo só no Construtor; arquivo externo exige ZIP e caminho servido.
- Mantenha ES5 (`var`, `function`): o bloco não passa por build.
- Não troque os tempos (0, 400 ms, 1,5 s) nem remova o `MutationObserver`: os tempos cobrem o caso comum e o observer pega barra ou aviso desenhados depois, ou recolocados num relayout do GWT.
- Não use seletores ofuscados do GWT (ex.: `GLVY3WBPVC`): mudam a cada build do Sankhya. O bloco só usa classes semânticas.

### Barra de rolagem e scroll externo

O CSS deixa a barra fina, sem setas e com trilho sólido (`#F1F3F5`): sem moldura os gadgets encostam e um trilho transparente some dentro do vizinho. `scrollbar-color` só entra via `@supports not selector(::-webkit-scrollbar)`, porque no Chrome 121+ ele faz o navegador ignorar `::-webkit-scrollbar`.

Escolha o overflow do `body` pelo layout do componente:
- raiz com `height: 100vh` e grade rolando por dentro → acrescente `html, body { overflow: hidden; }` para não aparecer uma segunda barra externa;
- conteúdo que cresce e rola a página inteira → deixe `body { overflow-y: auto; }`.

## Como validar

1. **Simulador local (sem Sankhya):** na pasta da skill, `python -m http.server 8765` e abra `http://127.0.0.1:8765/tests/simulador/index.html` (gadget único com lançador) e `multi.html` (vários gadgets no mesmo dashboard). Em poucos segundos o canto superior direito mostra `PASSOU` ou `FALHOU: <checagens>`. Serve para validar mudança no bloco, não substitui o teste no Sankhya.
2. **No Sankhya, prévia do Construtor de Componentes de BI:** ao abrir, sem barra de título, ícones, botão de configuração, faixa lateral ou faixa branca no topo; última coluna visível sem maximizar.
3. **Aberto por lançador** (tela do menu configurada como dashboard): sem o rodapé "Você está em uma tela personalizada" e componente indo até o fim da tela.
4. **Redimensione e maximize:** a moldura não volta.
5. **Dashboard com vários gadgets:** basta um gadget com o bloco para todas as janelas do dashboard ficarem sem barra, botão de configuração e faixa no topo, inclusive gadgets sem o bloco e gráficos nativos.

Se algo falhar, siga `references/diagnostico.md` (sintoma → causa → ajuste, com snippets de console).

## Limitações conhecidas

- **Origem cruzada:** se o iframe do componente vier de outra origem, `parent.document` lança exceção, o `catch` engole e a moldura fica. Não há contorno pelo lado do componente.
- **Seletores dependem da versão do Sankhya:** `.DashWindow-Container`, `.DashWindow-TopBar-Title`, `.VCompactBar`, `.chartConfigButton`, `.dashWindow-size`, `.Info-panelTelaPersonalizada`. Mudou a versão e a moldura voltou: revalide com o diagnóstico.
- **Vários gadgets no mesmo dashboard (validado em 17/12/2026, v1.2.0):** todos dividem o mesmo `Dashboard.html5`, uma `.DashWindow` por gadget. O bloco limpa **todas** as janelas, de propósito: um dashboard sem moldura não deve mostrar barra em nenhum gadget. Não há como manter a moldura só num vizinho. Desde a v1.2.0 o bloco também injeta em cada gadget do dashboard as regras de `molduraoff.css` (`<style id="molduraoff-gadget">`): todos ficam com a mesma barra e com `body` sem margem. Sem isso, um gadget sem o bloco mostra a barra padrão do navegador e, com raiz em `100vh`, perde 16px no rodapé por causa da margem padrão de 8px. Gadget de outra origem fica como está.
- **Zerar margin/padding/border dos ancestrais** é amplo dentro da cadeia do gadget: pode deslocar algo que dependa de padding em outra versão.
- **`:has()`** exige navegador com suporte; o JS com `closest('table')` cobre quando não há.
- **Devolução de altura do aviso** assume que a camada irmã tem `top`/`bottom` inline igual à altura da camada do aviso.
- **Marca de customizado no menu:** o bloco só esconde o aviso no DOM. Para tirar a marca do item de menu na origem (`TRDCON.ADICIONAL`/`CONTROLE`), com backup e reversão, veja `references/menu-personalizado-trdcon.md`. Só a pedido do usuário: é alteração direta em tabela de sistema.
- **Sem opção nativa conhecida:** se o Construtor ganhar opção de gadget sem moldura, ela é preferível a mexer no DOM do pai.

## Armadilha vizinha: executeQuery corta em ~1000 linhas

Ao revisar ou gerar componente HTML5 de BI, confira também o teto silencioso do `executeQuery` (~1000 linhas) e do `JX.consultar`/`DbExplorerSP` (5000 linhas): totais e listas saem parciais sem erro. Paginação pronta e checklist em `references/limite-executequery.md`. Aponte ao usuário se a consulta do componente pode passar desse volume.

## Arquivos da skill

| Arquivo | Quando ler/usar |
|---|---|
| `assets/molduraoff.js` | Fonte do bloco JS. Copiar inline ou aplicar pelo script. |
| `assets/molduraoff.css` | Barra de rolagem fina e `margin: 0`. |
| `assets/exemplo-componente.jsp` | Componente JSP mínimo já com o bloco, para começar um novo. |
| `scripts/aplicar_molduraoff.py` | Inserir, atualizar ou conferir o bloco em arquivos existentes. |
| `scripts/test_aplicar_molduraoff.py` | Testes do script (`python -m unittest scripts/test_aplicar_molduraoff.py`). |
| `references/anatomia-moldura.md` | Estrutura do DOM do Sankhya e por que cada passo existe. Ler antes de alterar o bloco. |
| `references/diagnostico.md` | Moldura voltou ou layout errado: sintomas, causas e snippets de console. |
| `references/menu-personalizado-trdcon.md` | Usuário pede para tirar a marca de customizado/personalizada do item de menu pelo banco. |
| `references/limite-executequery.md` | Teto de linhas do `executeQuery`/`JX.consultar` e paginação. |
| `tests/simulador/` | Réplica mínima da moldura para validar o bloco num navegador. |
