# Como auditamos e como saber se o time está melhorando

Mudar regra, modelo ou ferramenta sem contar o efeito é palpite. Este é o método: poucos números, tirados do board e do Git, uma mudança por vez.

> English: [melhoria.en.md](melhoria.en.md).

## Como auditamos, em resumo

- **Cada tarefa é um cartão** no Kanban, com o aceite escrito. Ficam gravados as execuções, o veredito e o commit.
- **Quem revisa não é quem escreveu:** outro perfil, em sessão nova, confere a evidência no commit exato. Só achado sério devolve ([o caminho de um cartão](#como-um-cartão-é-auditado-da-evidência-ao-veredito)).
- **Mudança de risco** ganha uma [segunda olhada](#segunda-olhada-por-outra-família-de-modelo) de outra família de modelo.
- **Contamos [cinco números](#os-cinco-números)**, tirados do board e do Git, e [comparamos](#como-comparar) cartões de tamanho parecido.
- **Mudamos uma coisa por vez**, com o número esperado e um jeito de desfazer. O que não ajuda sai.
- **A leitura** é pedida pelo responsável; o coordenador conta no board e no Git e confere com as notas.
- **Onde estamos** (dois projetos, 23 a 27/12/2026): 80 de 122 cartões aprovados na primeira revisão; até 300 linhas, 67 de 79; acima disso, 13 de 43 ([detalhes](#leitura-mais-nova-por-tamanho-do-cartão-27122026)). Não dá para dizer que estamos acima da média.

## Os cinco números

| Número | Como contar | Para que serve |
|---|---|---|
| **Aprovado na primeira revisão** | cartões aprovados sem nenhum `changes_requested` ÷ cartões que receberam veredito | o executor entende o cartão e testa o que entrega |
| **Devoluções por cartão** | total de `changes_requested` ÷ cartões que receberam veredito | tamanho do retrabalho (um cartão devolvido 4 vezes pesa mais que 4 devolvidos uma vez, e a taxa de aprovação não mostra isso) |
| **Horas de agente por cartão** | soma da duração das execuções de executor e revisor de cada cartão concluído, sem as cortadas por limite do plano; mediana e média. Não entram as horas de líder e coordenador, nem o tempo em que o cartão fica estacionado | tempo gasto. Se a média sobe e a mediana não, há poucos cartões muito caros |
| **Correções depois do merge** | dos PRs mesclados no período, quantos foram corrigidos depois por algo que eles mesmos introduziram | o que a revisão deixou passar |
| **Parte do trabalho que é conserto** | PRs de correção ÷ PRs mesclados | quanto do esforço vira produto novo |

Onde estão os dados:

```bash
hermes kanban --board <projeto> list --json      # os cartões
hermes kanban --board <projeto> show <id>        # eventos: pedidos de mudança e aprovação
hermes kanban --board <projeto> runs <id> --json # cada execução: perfil, resultado e duração
gh pr list --state merged --limit 500 --json number,title,mergedAt,files   # confira que a lista não bateu no limite
```

"Este PR corrige algo que aquele introduziu" é uma leitura, feita por uma pessoa ou por um agente sobre o diff. Anote quem leu e com quanta confiança, e dê dois números: o seguro e o com os casos duvidosos. PRs recém-mesclados ainda não tiveram tempo de mostrar defeito.

**Custo, se quiser acompanhar.** Tokens de executor, revisor, líder, do programa que escreve o código e das chamadas de apoio (como o resumo de contexto) × preço público de cada modelo ÷ cartões revisados e concluídos no período. O coordenador entra à parte. Numa assinatura isso não é dinheiro pago: serve para comparar períodos. A nossa primeira conta saiu baixa porque deixou de fora as chamadas de resumo e usava preços antigos.

## Como um cartão é auditado, da evidência ao veredito

![Caminho de um cartão: cartão, execução com testes, revisão em sessão nova, segunda olhada nos de risco e merge, com o que fica gravado em cada passo](caminho-do-cartao.png)

1. **O executor entrega com prova.** Roda os testes no commit final e, para cada linha de aceite que descreve um comportamento, nomeia o teste que a prova. Onde teste não mostra, aponta a captura de tela ou `arquivo:linha`.
2. **Outra sessão revisa.** Perfil diferente de quem escreveu, só leitura, no commit exato. O resumo do executor é uma afirmação a conferir, não uma prova. O revisor lê o diff, compara cada linha do aceite com a evidência e, em tela, olha a tela. Ele não repete a suíte inteira; onde há CI, ele precisa passar antes do merge.
3. **Sai um veredito só.** O que devolve o cartão está em [o modelo da equipe, seção 4](modelo-da-equipe.md#4-revisão-e-integração-r1--r2). Sugestão não devolve; falta só de comprovante, com o produto certo na checagem do revisor, também não.
4. **Cada achado é reproduzível:** o caso (entrada ou estado, observado e esperado), onde, a menor correção e como verificar. O relatório termina dizendo o que não foi verificado.
5. **Devolvido, volta o mesmo cartão.** A nova rodada confere o achado e o que mudou desde o último veredito.

**Para auditar a auditoria**, pegue um cartão aprovado e confira três coisas: quem deu o veredito não é quem escreveu; o veredito cita o mesmo commit que entrou; a evidência citada existe.

## Segunda olhada por outra família de modelo

É outra opinião sobre o mesmo commit, exigida nas mudanças de risco. Quando ela entra e o que acontece sem cota está no [modelo da equipe, seção 4](modelo-da-equipe.md#4-revisão-e-integração-r1--r2).

Na auditoria ela também mede o revisor: anote o commit, a família e quantos achados sérios apareceram. Em quatro mudanças nossas já mescladas (dezembro/2026), foram 5, 4, 2 e 0. É pouco para virar taxa. Em 23/12, às 10h12, 29 PRs mesclados desde o dia anterior ainda esperavam essa olhada, então não dizemos que os defeitos diminuíram.

## Como comparar

![Ciclo de uma mudança: medir, escolher uma, anotar antes, rodar, ler no número prometido e decidir se fica ou desfaz](ciclo-de-mudanca.png)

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
- **Não existe média de mercado justa** para "aprovado na primeira revisão": cada time conta de um jeito, com cartões de outro tamanho. Os dois números externos mais próximos que achamos ficam perto de 70% e 73% (dezembro/2026), medidos de outro jeito; o nosso é comum. Compare o time com ele mesmo.

## Exemplo (um projeto, três períodos seguidos)

A: 18/12 a 22/12/2026 06h36. B: 22/12 06h36 a 18h30. C: os primeiros 50 cartões a partir de 22/12 18h30.

| Período | Cartões com veredito | Aprovados na primeira | Devoluções por cartão | Horas de agente por cartão (mediana / média) |
|---|---|---|---|---|
| A | 46 | 59% | 0,65 | 0,78 / 0,92 |
| B | 27 | 30% | 1,37 | 1,55 / 2,22 |
| C | 50 | 76% | 0,32 | 0,68 / 0,80 |

O período C é melhor que A nos três números. Parte do ganho, porém, veio de cartões menores, e a definição do que devolve um cartão mudou no meio: a tabela sozinha não prova qual mudança fez o quê. Por isso cada mudança tem a própria contagem. Algumas ficaram (uma definição única do que devolve o cartão; o executor nomear o teste que prova cada linha de aceite). Outras saíram por não dar ganho: mandar o agente reler o cartão e avisar que a busca nos testes ponta a ponta não era para rodá-los localmente (22/12), e escrever os resultados esperados antes do código (23/12: seguido em 3 de 5 vezes, o mínimo combinado era 4). Antes disso, em 18/11, tirar checagens de processo deu o ganho mais claro até hoje, visto em dois projetos.

## Leitura mais nova, por tamanho do cartão (27/12/2026)

Dois projetos, cartões mesclados de 23/12 04h42 a 27/12 16h00, com veredito e pelo menos uma linha de produto. Linhas de produto = linhas somadas e removidas de código e CSS, sem testes nem documentos. Minutos de agente = todas as execuções de executor e revisor do cartão.

| Tamanho | Cartões | Aprovados na primeira | Devoluções por cartão | Minutos de agente por cartão (mediana / média) | Minutos de agente por 100 linhas |
|---|---|---|---|---|---|
| até 300 linhas | 79 | 67 (85%) | 0,20 | 34 / 46 | 43 |
| mais de 300 linhas | 43 | 13 (30%) | 0,86 | 85 / 111 | 10 |

- **O cartão pequeno passa mais e termina antes, mas cada linha custa mais**, porque todo cartão paga um preço fixo (ler, preparar, testar, revisar). Isto **não mostra** ganho no tempo total.
- **Parte da diferença é trabalho mais fácil:** muitos cartões pequenos são correções, e a maioria dos grandes é de telas.
- **O tamanho é medido depois:** um cartão devolvido cresce ao ser corrigido.
- **Comparação em andamento:** páginas parecidas, mas não as mesmas, cortadas de um jeito e de outro. Outras mudanças entraram no meio, então o que sair será um indício, não uma prova. Ainda não há resultado.

## Leitura anterior, por tamanho do cartão (23/12/2026)

Linhas de produto = linhas somadas e removidas no PR mesclado, só de código do produto (sem testes e documentos). Horas = mediana por cartão concluído.

| Tamanho | 18/12 a 22/12 06h36 | 23/12 04h42 a 15h20 |
|---|---|---|
| até 300 linhas | 16 de 21 na primeira (76%) · 0,33 devoluções · 0,68 h | 35 de 40 (87,5%) · 0,12 · 0,49 h |
| mais de 300 linhas | 3 de 14 (21%) · 1,43 · 1,45 h | 3 de 12 (25%) · 0,83 · 1,17 h |

- **O cartão comum melhorou; o grande, pouco.** Os grandes voltam menos vezes, mas continuam passando pouco de primeira. Dez dos doze eram reconstrução de tela inteira: 2 de 10 passaram de primeira, contra 36 dos outros 42 cartões.
- **Parte do ganho geral é tamanho:** acima de 300 linhas eram 14 de 35 cartões; depois, 12 de 52.
- **Depois do merge** (um leitor só, confiança moderada a baixa): de 215 PRs de 01 a 23/12, 26 (12%) consertavam algo trazido por outro PR do período; 41 (19%) contando os duvidosos.
- Vale o que está em [Cuidados na leitura](#cuidados-na-leitura): é um projeto só, e várias mudanças caíram nas mesmas datas, apesar da regra de uma por vez.

## Lista para copiar

O método acima em forma de lista.

```text
ANTES DE LIGAR UMA MUDANÇA
[ ] O que muda (uma coisa só)
[ ] Número esperado
[ ] Quantos cartões ou PRs serão lidos
[ ] Limite que faz voltar atrás
[ ] Como desfazer (arquivo de backup, commit)

EM CADA CARTÃO
[ ] Aceite em linhas verificáveis
[ ] Teste ou captura nomeado para cada linha
[ ] Commit e resultado dos testes no pedido de revisão
[ ] Revisor diferente de quem escreveu, sessão nova, mesmo commit
[ ] Devolução só por achado sério, com caso, local e verificação
[ ] Mudança de risco: outra família de modelo, ou anotada para depois

NA LEITURA
[ ] Ler no número prometido
[ ] Agrupar pelo início da primeira execução de quem escreve
[ ] Comparar por tamanho
[ ] A regra de devolução é a mesma nos dois períodos? Se não, escrever
[ ] A lista de PRs veio inteira?
[ ] Decisão escrita: fica, volta ou continua em aberto
```

Modelo de tabela:

| Período | Mudança em teste | Tamanho | Cartões com veredito | Aprovados na primeira | Devoluções por cartão | Horas (mediana / média) | Custo por cartão | Corrigidos após o merge (certos / com duvidosos) |
|---|---|---|---|---|---|---|---|---|
| __ a __ | antes | até 300 linhas | | | | | | |
| __ a __ | antes | mais de 300 | | | | | | |
| __ a __ | depois | até 300 linhas | | | | | | |
| __ a __ | depois | mais de 300 | | | | | | |
