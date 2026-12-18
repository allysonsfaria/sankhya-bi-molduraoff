# Tirar a marca de "personalizada" do item de menu (TRDCON)

O bloco da skill esconde o aviso "Você está em uma tela personalizada" pelo DOM, sem tocar no banco. A alternativa abaixo atua na origem: o item de menu deixa de ser marcado como adicional/customizado no controle de acesso (`TRDCON`). Validado em Sankhya OM (Oracle): após o UPDATE e novo login, o item deixa de aparecer como customizado. Use só quando o usuário pedir para tirar a marca de customizado do menu, não como passo padrão.

**Isto é alteração direta em tabela de sistema.** Não há tela nativa que faça isso. Faça primeiro em base de teste/homologação, com backup, e só leve para produção com autorização expressa de quem responde pela base.

## Como o Sankhya marca o item

Observado numa base Sankhya OM (Oracle):

| Origem do item | `TIPOCONTROLE` | `ADICIONAL` | `CONTROLE` |
|---|---|---|---|
| Menu nativo | `MN` | nulo | `'0'` ou nulo |
| Menu adicional/personalizado (ex.: `MENU_ADICIONAL_<hash>`, tela de Add-on) | `MN` | `'S'` | `'1'` |

`CONTROLE` é `VARCHAR2(17)` e também guarda outros códigos (`'X'`, `'Z'`) em itens de Add-on do tipo `DS`/`FB`. Mexa só na linha `MN` do item de menu que o usuário apontou.

## Passo a passo

Nos exemplos, troque `minha-tela` pelo nome da tela ou do Add-on e `<NUCONTROLE>` pelo número encontrado no passo 1 e `AAAAMMDD` pela data do dia.

1. **Localizar o item** pelo nome da tela ou do Add-on:

   ```sql
   SELECT NUCONTROLE, NOME, DESCRCONTROLE, TIPOCONTROLE, CONTROLE, ADICIONAL, DOMAIN
     FROM TRDCON
    WHERE UPPER(NOME) LIKE UPPER('%minha-tela%')
       OR UPPER(DESCRCONTROLE) LIKE UPPER('%minha-tela%');
   ```

   Escolha a linha com `TIPOCONTROLE = 'MN'` do item certo e anote o `NUCONTROLE`. Se vier mais de uma candidata, confirme com o usuário qual é antes de seguir.

2. **Backup da linha** (tabela de backup com data no nome, para poder voltar):

   ```sql
   CREATE TABLE AD_BKP_TRDCON_AAAAMMDD AS
   SELECT * FROM TRDCON WHERE NUCONTROLE = <NUCONTROLE>;
   ```

   Sem permissão de `CREATE TABLE`: guarde o resultado do `SELECT` do passo 1 (export ou print) antes de alterar.

3. **Alterar só essa linha** e conferir que foi uma:

   ```sql
   UPDATE TRDCON
      SET CONTROLE = NULL, ADICIONAL = 'N'
    WHERE NUCONTROLE = <NUCONTROLE>
      AND TIPOCONTROLE = 'MN';
   -- Deve retornar "1 linha atualizada". Diferente de 1: ROLLBACK e revise o filtro.
   COMMIT;
   ```

4. **Validar:** sair e entrar de novo no Sankhya (menu e permissões ficam em cache da sessão; em alguns ambientes só atualiza após reiniciar o WildFly). Abrir o item pelo menu e conferir que a marca/aviso de personalizada sumiu e que o acesso dos usuários continua igual (Controle de Acesso do usuário/grupo).

## Reverter

```sql
UPDATE TRDCON T
   SET (CONTROLE, ADICIONAL) = (SELECT B.CONTROLE, B.ADICIONAL
                                  FROM AD_BKP_TRDCON_AAAAMMDD B
                                 WHERE B.NUCONTROLE = T.NUCONTROLE)
 WHERE T.NUCONTROLE = <NUCONTROLE>;
COMMIT;
```

Depois de conferir que ficou tudo certo por alguns dias, apague a tabela de backup (`DROP TABLE AD_BKP_TRDCON_AAAAMMDD`).

## Cuidados

- **Redeploy do Add-on ou atualização do Sankhya pode regravar a linha** e a marca volta. Registre a alteração no handoff/documentação do projeto para refazer após deploy.
- **Nunca** rode o `UPDATE` sem `WHERE NUCONTROLE = ...`: altera todos os menus da base.
- Não troque `NUCONTROLE`, `NOME` nem `DOMAIN`: o Add-on localiza o item por eles.
- Efeito em permissões não está documentado pela Sankhya. Valide com um usuário comum (não SUP) que o item continua acessível só para quem deve.
- Se o objetivo é só tirar o rodapé do componente de BI, o bloco da skill (`semAviso`) resolve sem mexer no banco. Prefira ele.
