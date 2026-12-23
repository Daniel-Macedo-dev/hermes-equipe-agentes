# Matriz de cobertura: <UNIDADE>

<!-- Adaptado das passadas de cobertura do `analyze` do GitHub Spec Kit (MIT): requisito sem tarefa, tarefa sem requisito. Aqui a "tarefa" é o CARTÃO do Kanban, e o teste é nomeado antes. Para entregas da faixa grande, a conferência mecânica `conferir_cobertura_dd.py` da `design-doc` complementa esta tabela. -->

**Spec:** <link e versão>  ·  **Data:** AAAA-MM-DD  ·  **Preenchida por:** <líder>

**Duas fases:**
1. **Antes dos cartões:** preencha todas as colunas, exceto `t_id`. A coluna "Cartão planejado" usa o papel do contrato (`impl`, `doc`, `junção`) e o id de aceite que o cartão vai ter (I-, D-, J-).
2. **Depois de criados:** preencha `t_id`. Se criar cartão que a matriz não previa, ele entra aqui antes de ser liberado.

| RF / RN | Critério de pronto (resumo) | Teste que prova (nome ou comando; falha primeiro) | Degrau da escada | Cartão planejado (papel) | Aceite (id) | `t_id` |
|---|---|---|---|---|---|---|
| <UN>:RF-01 | | | lint · unitário · integração · navegador · revisão | impl | I-1 | |

**Degraus (da `design-doc`):** 1 lint e análise estática · 2 unitário · 3 integração · 4 navegador (se há interface) · 5 revisão independente de outra família.

## Conferência (marque ao fim)

- [ ] Todo RF/RN tem **pelo menos um teste** nomeado (RF sem teste: falha).
- [ ] Todo RF/RN tem **pelo menos um cartão** (RF sem cartão: falha).
- [ ] Todo cartão tem **pelo menos um RF** (cartão sem RF é escopo novo: ou vira RF, ou sai).
- [ ] Todo teste aponta um RF (teste sem RF: remova ou justifique).
- [ ] Cada **Aceite** (I-, D-, J-) do contrato do cartão aparece nesta tabela com o RF que ele prova.
- [ ] RF que só um cartão de outra unidade cobre: está citado com a chave dele (`OUTRA-12`), e a dependência consta em "Dependências" do cartão.
- [ ] Duas fatias que mexem no mesmo arquivo: está escrito em "known conflicts" dos dois cartões. Só vira ordem (`parents`) nos casos da `kanban-leader-cycle`, seção 1, item 3.
- [ ] IDs com o prefixo da unidade, estáveis; nada foi renumerado (itens retirados ficam como `(retirado)`).

## Lacunas encontradas

| Lacuna | Tipo (sem teste / sem cartão / cartão sem RF / teste sem RF) | Ação |
|---|---|---|
