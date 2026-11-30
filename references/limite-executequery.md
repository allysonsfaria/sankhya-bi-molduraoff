# executeQuery corta o resultado em ~1000 linhas sem erro (dashboards HTML5 Sankhya)

**Resumo:** o `executeQuery` do `<snk:load/>` devolve no máximo ~1000 linhas por chamada e descarta o resto sem erro. O `JX.consultar` (`DbExplorerSP`) tem o mesmo problema com teto de 5000. Dashboards que somam ou listam notas e metas mostram números parciais e nada na tela indica o corte.

**Impacto:** totais, cards e listas errados sem nenhuma mensagem. O erro aparece mais no fim da ordenação (código de empresa ou vendedor alto, datas recentes).

## Como identificar se o dashboard é afetado

- [ ] Usa `executeQuery` do `<snk:load/>` ou `JX.consultar`.
- [ ] A query não tem filtro de período, ou o período é grande, ou o volume cresce a cada mês.
- [ ] Teste no banco: `SELECT COUNT(*)` com a mesma query do dashboard. Se der ≥ ~1000, o dashboard está no limite.
- [ ] Sintoma: quem está no fim da ordenação some ou aparece com valor parcial. Mudar o filtro de data não muda o valor dessa pessoa, enquanto os outros mudam.

Se o `COUNT` passar de 1000 e algum item marcado bater, o dashboard precisa de correção.

## Caso real (anonimizado)

Consulta com 1040 pedidos ordenados por `CODEMP, CODVEND, AD_DHCONFIRMACAO, NUNOTA`. Uma vendedora estava nas posições 931–1040, fora do que o `executeQuery` devolvia. A tela mostrava o mês anterior parcial (26 de 35 vendas, cerca de 80% do valor) e o mês atual vazio, sem nenhum erro.

## Correção: paginação no cliente

Busca páginas de 500 linhas até chegar uma incompleta. Cada página usa `ROW_NUMBER()` sobre uma chave de ordenação única.

```javascript
// O executeQuery do dashboard devolve no máximo ~1000 linhas e descarta o
// resto sem erro, por isso consultas que crescem vêm em páginas até chegar
// uma incompleta. ordem: colunas do SELECT que formam chave única, prefixadas por Q.
var TAMANHO_PAGINA = 500;
function consultarPaginado(sql, ordem, aoConcluir, aoFalhar){
  var linhas = [];
  function buscarPagina(inicio){
    executeQuery(
      "SELECT * FROM (SELECT Q.*, ROW_NUMBER() OVER (ORDER BY " + ordem + ") AS RN_PAGINA FROM (" + sql + ") Q) " +
      "WHERE RN_PAGINA > " + inicio + " AND RN_PAGINA <= " + (inicio + TAMANHO_PAGINA) + " ORDER BY RN_PAGINA",
      [],
      function(value){
        var pagina = JSON.parse(value);
        linhas = linhas.concat(pagina);
        if(pagina.length === TAMANHO_PAGINA) buscarPagina(inicio + TAMANHO_PAGINA);
        else aoConcluir(linhas);
      },
      aoFalhar
    );
  }
  buscarPagina(0);
}
// uso:
consultarPaginado("SELECT C.NUNOTA, C.VLRNOTA FROM TGFCAB /*CC TGFCAB CC*/ C WHERE ...", "Q.NUNOTA",
  function(rows){ /* rows = todas as linhas */ }, mostrarErro);
```

Regras:

- `ordem` precisa ser chave única (ex.: `Q.NUNOTA`; para metas agregadas, `Q.CODVEND, Q.MESREF`). Chave repetida faz linhas repetirem ou sumirem entre páginas.
- `ordem` só pode usar colunas que existem no SELECT, com alias `Q`.
- A coluna `RN_PAGINA` vem nas linhas.
- Comentários `/*CC TABELA CC*/` (Central de Certificações) continuam funcionando dentro da subquery.
- Pagine só consultas que crescem. Dimensões pequenas (empresas, vendedores) não precisam. Consultas que já agregam com `SUM` e devolvem poucas linhas não são afetadas.
- Filtrar o período no SQL reduz o volume, mas não elimina o teto.

Uso de `executeQuery` com SQL concatenado: passe `[]` como parâmetros e não use placeholders `:PARAM` no SQL. Assim funciona em dashboards em produção. Já houve relato de `b.replace is not a function` com SQL dinâmico; a causa exata não foi isolada. Valores vindos de filtro do usuário entram concatenados: valide (número, data) antes de montar o SQL.

## Armadilha extra: ORDER BY pelo alias de data formatada

Em Oracle, `ORDER BY` com alias ordena pelo texto do alias. Com `TO_CHAR(DHCONF,'DD/MM/YYYY HH24:MI') AS DHCONF`, a lista sai por dia do mês.

```sql
-- ERRADO
SELECT TO_CHAR(DHCONF,'DD/MM/YYYY HH24:MI') AS DHCONF, ...
ORDER BY DHCONF

-- CORRETO
SELECT TO_CHAR(DHCONF,'DD/MM/YYYY HH24:MI') AS DHCONF,
       TO_CHAR(DHCONF,'YYYYMMDDHH24MISS') AS ORDEMCONF, ...
ORDER BY ORDEMCONF
```

## Teto do DbExplorerSP (5000 linhas)

`JX.consultar` usa `DbExplorerSP`, que trunca em 5000 linhas por chamada, sem erro. Pedir 5001 linhas para detectar o corte não funciona, porque o servidor corta em 5000. Use a mesma paginação trocando a chamada de `executeQuery(...)` por `JX.consultar(sqlPaginado).then(function(pagina){ ... })` (o retorno já é array, sem `JSON.parse`), ou filtre o período no SQL.

## Como validar após corrigir

1. Escolha um período e compare o total da tela com `SUM`/`COUNT` no banco para o mesmo período.
2. Confira o item do fim da ordenação (último código de empresa ou vendedor). Ele precisa aparecer com o valor correto.
3. Confirme que a última página saiu incompleta (menos de 500 linhas) e que o total de linhas bate com o `COUNT` do banco.
4. Teste com um período que cresça (mês atual) e outro antigo.
