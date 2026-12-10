# Spec <UNIDADE>: <nome curto da entrega>

<!-- Copie este arquivo para o local de desenhos do projeto (ou crie como documento no tracker). Apague os comentários e as seções que não se aplicam; não deixe "N/A". A spec diz O QUE e COMO SE SABE QUE ACABOU. O "como construir" fica no design doc ou no cartão. -->

- **Unidade / issue:** <chave no tracker, ex.: PROJ-31 u5>
- **Líder:** <perfil>  ·  **Data:** AAAA-MM-DD  ·  **Versão:** v1
- **Faixa do portão:** pequena | média | grande  ·  **Sinais:** S1 <sim/não> · S2 <sim/não> · S3 <sim/não>
- **Estado:** rascunho | esclarecida | revisada | APROVADA | dispensada
- **Design doc relacionado:** <link, ou "não precisa">
- **Fontes lidas:** <arquivo:linha, URL ou comando; uma por linha>

## 1. O que a entrega faz

Em 3 a 8 linhas, do ponto de vista de quem usa ou de quem consome. Comportamento que se vê, sem tecnologia nem nome de classe. Cite o comportamento de hoje com `arquivo:linha` quando a entrega muda algo que já existe.

## 2. Critério de pronto

Cada RF tem verbo, objeto e medida. Nenhum adjetivo sem número ("rápido", "simples", "seguro"). Cada RF será provado por um teste (ver matriz).

- **<UN>:RF-01:** O sistema <faz X> quando <condição>, em <limite medido>.
- **<UN>:RF-02:** …
- **<UN>:RN-01** (não funcional): …

Cenários (opcional, quando ajudam): **Dado** <estado>, **quando** <ação>, **então** <resultado visível>.

## 3. Fora de escopo

O que alguém poderia esperar e **não** será feito aqui, com o motivo ou a unidade que o assume.

- …

## 4. Casos de borda e falhas

- O que acontece quando <limite, vazio, erro, repetição, ação em andamento>? → <resposta, ou RF que a cobre>

## 5. Premissas

Escolhas pequenas que o líder assumiu sem perguntar. O responsável pode vetar.

- <premissa> (motivo: <fonte ou razão>)

## 6. Esclarecimentos

Perguntas do passo 2, com a resposta e quem a deu. Cole aqui o bloco de `perguntas-clarify.md`. Uma linha por resposta, e o RF afetado já corrigido no lugar.

### Sessão AAAA-MM-DD
- Q1: <pergunta>? → R: <resposta> (por: o responsável | líder + consultor; fonte: <citação ou arquivo:linha>) → afeta <UN>:RF-xx

## 7. Pendências

Só o que ficou aberto de propósito. Cada uma tem dono e prazo.

| Pergunta | Recomendação | Dono | Prazo |
|---|---|---|---|

## 8. Anexos do portão

Cole aqui, como seções, os blocos preenchidos de:
- `checklist-requisitos.md` (marcado pelo revisor sem contexto);
- `matriz-cobertura.md`;
- o resultado do explique de volta: rodada, subagente, Blocker/Major/Nit e o que mudou na spec.

## 9. Medida (pendências depois dos cartões)

Preencha durante a execução. Contraexemplo técnico não conta contra o portão.

| # | Data | Cartão | Tipo (faltante / ambíguo / decisão do responsável / técnico) | O clarify já tinha a pergunta? | Custo (rodadas ou cartão extra) | Mudou a spec? (versão) |
|---|---|---|---|---|---|---|

**Recibo da unidade:** `Pendências pós-cartão: N (faltante a, ambíguo b, responsável c, técnico d)`

## Histórico de versões

| Versão | Data | Mudança | Motivo |
|---|---|---|---|
| v1 | AAAA-MM-DD | primeira versão | |
