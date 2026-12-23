# Como saber se o time está melhorando

Mudar regra, modelo ou ferramenta sem contar o efeito é palpite. Este é o método: poucos números, tirados do board e do Git, uma mudança por vez.

## Os cinco números

| Número | Como contar | Para que serve |
|---|---|---|
| **Aprovado na primeira revisão** | cartões aprovados sem nenhum `changes_requested` ÷ cartões que receberam veredito | o executor entende o cartão e testa o que entrega |
| **Devoluções por cartão** | total de `changes_requested` ÷ cartões que receberam veredito | tamanho do retrabalho (um cartão devolvido 4 vezes pesa mais que 4 devolvidos uma vez, e a taxa de aprovação não mostra isso) |
| **Horas de agente por cartão** | soma da duração de todas as execuções (executor e revisor) de cada cartão concluído; mediana e média | tempo gasto. Se a média sobe e a mediana não, há poucos cartões muito caros |
| **Correções depois do merge** | dos PRs mesclados no período, quantos foram corrigidos depois por algo que eles mesmos introduziram | o que a revisão deixou passar |
| **Parte do trabalho que é conserto** | PRs de correção ÷ PRs mesclados | quanto do esforço vira produto novo |

Onde estão os dados:

```bash
hermes kanban --board <projeto> list --json      # os cartões
hermes kanban --board <projeto> show <id>        # eventos: pedidos de mudança e aprovação
hermes kanban --board <projeto> runs <id> --json # cada execução: perfil, resultado e duração
gh pr list --state merged --limit 500 --json number,title,mergedAt
```

"Este PR corrige algo que aquele introduziu" é uma leitura, feita por uma pessoa ou por um agente sobre o diff. Anote quem leu e com quanta confiança, e dê dois números: o seguro e o com os casos duvidosos. PRs recém-mesclados ainda não tiveram tempo de mostrar defeito.

## Como comparar

1. **Agrupe os cartões pelo início da primeira execução de quem escreve o código.** Assim cada cartão pertence às regras com que nasceu.
2. **Uma mudança por vez.** Com duas juntas, não dá para saber qual funcionou. Comece pelas remoções: tirar uma checagem que não acha nada é o ganho mais barato.
3. **Antes de ligar, anote** (nas notas do projeto): o que muda, o número que se espera, **quantos cartões ou PRs serão lidos** e o limite que faz voltar atrás.
4. **Toda mudança tem um desfazer** escrito: o arquivo de backup, o commit a reverter.
5. **Leia no número prometido.** Não recomece a contagem a cada mudança nova nem pare cedo porque o começo foi bom.
6. **Qualidade e tempo juntos.** Mudança que compra velocidade com mais defeito volta.
7. **Antes de remover uma checagem, procure uma opção nativa** que mantenha o que ela acha e descarte o resto. Exemplo: rodar só os testes ligados aos arquivos mudados (`vitest --changed`) e deixar a suíte inteira no CI.

## Cuidados na leitura

- Grupos pequenos (20 a 50 cartões) variam muito sozinhos: diferença de poucos pontos não diz nada.
- Cartões menores melhoram todos os números. Compare cartões de tamanho e tipo parecidos.
- Se a definição do que devolve um cartão mudou, a taxa de aprovação sobe sem o código melhorar.
- Depois de trocar de modelo, confira nas sessões novas qual janela de contexto elas receberam. Uma janela menor faz a sessão se resumir no meio do trabalho e reler o que já tinha lido.
- **Não existe média de mercado justa** para "aprovado na primeira revisão": cada time conta de um jeito, com cartões de outro tamanho. Compare o time com ele mesmo.

## Exemplo (um projeto, três períodos seguidos)

| Período | Cartões com veredito | Aprovados na primeira | Devoluções por cartão | Horas de agente por cartão (mediana / média) |
|---|---|---|---|---|
| A | 46 | 59% | 0,65 | 0,78 / 0,92 |
| B | 27 | 30% | 1,33 | 1,51 / 1,58 |
| C | 50 | 76% | 0,32 | 0,68 / 0,80 |

O período C é melhor que A nos três números. Parte do ganho, porém, veio de cartões menores, e a definição do que devolve um cartão mudou no meio: a tabela sozinha não prova qual mudança fez o quê. Por isso cada mudança tem a própria contagem. Algumas ficaram (uma definição única do que devolve o cartão; o executor nomear o teste que prova cada linha de aceite); outras saíram por não dar ganho, como mandar o agente reler o cartão.
