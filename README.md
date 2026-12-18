# sankhya-bi-molduraoff — Agent Skill

Remove a moldura que o **Sankhya OM** desenha em volta de componentes HTML5 de BI (JSP com `<snk:load/>` ou HTML puro) e faz o componente ocupar a área inteira **já ao abrir**, sem precisar maximizar.

Funciona no **Claude Code**, **OpenAI Codex**, **Antigravity (AGY)**, **Cursor**, **Windsurf** e em qualquer IA compatível com a especificação de Agent Skills.

## O que some

| Antes | Depois |
|---|---|
| Barra cinza no topo com título e ícones (lápis, info, atualizar, expandir) | Sem barra |
| Botão de configuração GWT sobre o componente | Sem botão |
| Faixa vertical de 20px à direita | Área livre |
| Faixa em branco no topo e última coluna cortada até maximizar | Layout certo ao abrir |
| Bordas e folgas da janela do gadget | Componente encostado nas bordas |
| Rodapé "Você está em uma tela personalizada. Saiba mais" (lançador) | Sem rodapé, componente até o fim da tela |
| Barra de rolagem padrão com setas | Barra fina no tom do Design System |

## Por que esconder a barra com CSS não resolve

O Sankhya **mede a área do gadget no momento em que abre**, com a moldura ainda visível, e grava largura e altura em px. Esconder a barra depois disso deixa o componente numa área menor que a visível: faixa em branco e tabela cortada, até alguém maximizar. O bloco desta skill esconde a moldura, puxa a área ao topo, libera a faixa lateral, zera folgas e dispara `resize` para o Sankhya remedir. Um `MutationObserver` reaplica se a moldura ou o aviso forem redesenhados depois.

## Como usar (conversando com a IA)

| Situação | O que dizer |
|---|---|
| Componente novo | *"Crie um componente HTML5 de BI que mostra as vendas do mês por vendedor."* (o bloco sai junto) |
| Componente existente com moldura | *"Tira a moldura do dashboard `estoque.jsp`, ele abre com a barra cinza e cortando a última coluna."* |
| Aviso do lançador | *"Abri o dashboard pelo menu e aparece 'Você está em uma tela personalizada' no rodapé. Como tiro?"* |
| Conferir vários arquivos | *"Confere se todos os JSPs de `Dashboards/` estão com a moldura removida."* |

## Uso direto, sem IA

```bash
# Insere ou atualiza o bloco (idempotente; preserva ISO-8859-1/UTF-8 e CRLF)
python scripts/aplicar_molduraoff.py caminho/componente.jsp

# Só confere (sai com código 1 se faltar, estiver desatualizado ou houver snippet antigo)
python scripts/aplicar_molduraoff.py --conferir Dashboards/*.jsp

# Sem a barra de rolagem fina
python scripts/aplicar_molduraoff.py --sem-css caminho/componente.jsp
```

Ou copie `assets/molduraoff.js` num `<script>` no fim do `<body>` e `assets/molduraoff.css` num `<style>` no `<head>`. Exemplo pronto: `assets/exemplo-componente.jsp`.

## Instalação

```powershell
# Windows (PowerShell), a partir da pasta onde clonou
git clone https://github.com/allysonsfaria/sankhya-bi-molduraoff.git
Copy-Item .\sankhya-bi-molduraoff "$HOME\.claude\skills\sankhya-bi-molduraoff" -Recurse -Force          # Claude Code
Copy-Item .\sankhya-bi-molduraoff "$HOME\.codex\skills\sankhya-bi-molduraoff" -Recurse -Force           # Codex
Copy-Item .\sankhya-bi-molduraoff "$HOME\.gemini\config\skills\sankhya-bi-molduraoff" -Recurse -Force   # Antigravity
```

```bash
# Linux / macOS
git clone https://github.com/allysonsfaria/sankhya-bi-molduraoff.git ~/.claude/skills/sankhya-bi-molduraoff
```

## Testes

```bash
python -m unittest scripts/test_aplicar_molduraoff.py   # script de aplicação (8 testes)
python -m http.server 8765                              # depois abra http://127.0.0.1:8765/tests/simulador/index.html e multi.html
```

O simulador replica a estrutura da moldura (Dashboard.html5, lançador com aviso, aviso tardio e, no `multi.html`, vários gadgets no mesmo dashboard) e mostra `PASSOU` ou as checagens que falharam. Ele valida mudanças no bloco; o teste final é sempre no Sankhya.

`evals/` traz casos no formato do `claude plugin eval` para medir a skill com e sem ela.

## Estrutura

```
SKILL.md                         instruções da skill
assets/molduraoff.js             bloco JS (fonte única)
assets/molduraoff.css            barra de rolagem fina
assets/exemplo-componente.jsp    componente mínimo já com o bloco
scripts/aplicar_molduraoff.py    insere/atualiza/confere o bloco
references/anatomia-moldura.md   DOM do Sankhya e por que cada passo existe
references/diagnostico.md        sintoma → causa → ajuste, com snippets de console
references/menu-personalizado-trdcon.md  tirar a marca de customizado do menu pelo banco (backup e reversão)
references/limite-executequery.md  armadilha vizinha: executeQuery corta em ~1000 linhas
tests/simulador/                 réplica da moldura para teste no navegador
evals/                           casos de avaliação da skill
```

## Limitações

- Testado em Sankhya OM (Oracle, WildFly), na prévia do Construtor de Componentes de BI e aberto por lançador. Também validado num dashboard com vários gadgets: um gadget com o bloco limpa todas as janelas do dashboard.
- Depende de o iframe do componente ter a mesma origem do `Dashboard.html5` (padrão `/mge`).
- Os seletores (`.DashWindow-Container`, `.DashWindow-TopBar-Title`, `.VCompactBar`, `.chartConfigButton`, `.dashWindow-size`, `.Info-panelTelaPersonalizada`) podem mudar entre versões do Sankhya. Veja `references/diagnostico.md`.
