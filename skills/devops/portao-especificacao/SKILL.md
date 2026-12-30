---
name: portao-especificacao
description: Use when a leader plans cards. Gates the spec first.
version: 0.1.0
author: Hermes workshop (unidade U-SPEC). Método adaptado do GitHub Spec Kit (MIT) e do Google Elephant-Goldfish Model (Apache-2.0)
license: MIT
metadata:
  hermes:
    tags: [especificacao, lider, kanban, requisitos, revisao]
    related_skills: [design-doc, grill-me, kanban-leader-cycle]
---

# Portão de especificação: spec aprovada antes dos cartões

O líder escreve **o que** a entrega faz e **como se sabe que acabou**, tira as dúvidas, e um leitor sem contexto prova que entendeu a mesma coisa. Só então cria cartões. Evita o retrabalho de descobrir o requisito no meio da execução.

**Não é um segundo sistema de tarefas.** O plano fica no MANDATO e nas frentes do PENDENCIAS.md do projeto, a fila no Kanban, o desenho (o **como**) na `design-doc`. Esta skill não cria tarefa, cartão, `tasks.md` nem pasta `.specify`, e não instala nada.

Os templates ficam em `templates/`, ao lado deste arquivo. O cliente carrega só este `SKILL.md`: **abra cada template com leitura de arquivo** quando chegar ao passo.

## Quando roda

No ciclo do líder (`kanban-leader-cycle`), **antes** de criar o grafo de cartões de uma entrega nova (uma frente nova do PENDENCIAS.md). Não roda em wake de cartão existente, em integração, nem em correção pontual.

O portão pode levar vários turnos (perguntas, subagente). O turno de criação do grafo só começa depois dele.

## Dimensione (cerimônia proporcional ao tamanho)

Conte os sinais:
- **S1, arquivos:** mexe em mais de 3 arquivos ou em mais de um módulo/camada.
- **S2, contrato novo:** muda dado salvo, API, evento, formato, texto fixo de interface ou contrato de outro projeto.
- **S3, ambiguidade:** há um "o que acontece quando…?" sem resposta nas fontes; ou um adjetivo sem número ("rápido", "simples", "seguro"); ou o pedido veio em uma frase.

| Sinais | Faixa | O que fazer |
|---|---|---|
| 0 | Pequena | **Dispensado.** Uma linha no corpo do cartão: `Portão dispensado: 0 sinais`. |
| 1 ou 2 | Média | **Portão enxuto:** passos 1 a 6, spec de até ~1 página, no máximo 3 perguntas. |
| 3, ou risco crítico, ou 3+ critérios da `design-doc` | Grande | **Portão completo**, sobre o design doc (seção "Com design doc"). |

Em dúvida entre duas faixas, suba uma. Registre a faixa e os sinais no cabeçalho da spec.

## Passos

1. **Especificar.** Abra `templates/spec.md`.
   - Levante os fatos antes, só com leitura (código, cofre, board, docs) e cite `arquivo:linha`.
   - **Testes que fixam o escopo** (S1,: `screen.test.tsx` REQ-01 proibia literal pt-BR em `src/home/**`, a spec não viu e o executor parou). Para cada arquivo ou pasta do Escopo, `git grep -l -w -F <nome>` nos arquivos de teste e no `AGENTS.md`. Teste que fixa texto, contrato ou estrutura do que o cartão muda entra na spec como restrição, ou amplia o Escopo, antes do cartão. O `preparar_oc.py` repete a busca e põe a lista no contexto do executor (`.oc/contexto_cartao.md`); a decisão de escopo continua sendo do líder, aqui.
   - Preencha: o que faz (comportamento que se vê, sem tecnologia), critério de pronto (`<UN>:RF-01…`, sempre com o prefixo da unidade, cada um com verbo, objeto e medida), fora de escopo, premissas, bordas.
   - **O que dois cartões precisam escrever igual fica na spec, com nome exato:** campos e tipos de cada arquivo trocado entre eles, chaves de cada aviso ou relatório, regras da API (primeira página, filtro inclusivo ou não, ordem, novas tentativas, falha final), unidade de contagem e de rejeição, e o que acontece com arquivo desconhecido ou ilegível. Descrito só em prosa, cada cartão inventa o seu e a diferença só aparece no teste de ponta a ponta.
   - **Caso de erro plantado ou fixture:** confira com um teste mínimo que o defeito é detectável nos dados reais do formato (exemplo: um arquivo Windows-1252 só com ASCII também é UTF-8 válido, e o aviso de codificação nunca sairia).
   - Dúvida que muda o escopo vira `[PERGUNTA]`. Detalhe sem importância vira **premissa** escrita, não pergunta.
   - Pronto quando: nenhum RF tem adjetivo sem número, e a spec não diz como programar.
2. **Esclarecer.** Abra `templates/perguntas-clarify.md`.
   - Antes de perguntar, procure a resposta nas fontes (nota de rumo, plano, design doc). Se achar, registre com a fonte e não pergunte.
   - Fila de **até 5 perguntas** (3 na faixa média), ordenadas por impacto × incerteza. O que passar disso vira premissa ou pendência com dono.
   - Cada pergunta é uma frase completa que termina em `?`, com a recomendação em primeiro lugar.
   - **Quem responde** (regras de `grill-me`, passo 5): o que só o responsável decide (gasto, contas e dados pessoais, publicação ou push, operação real, mudança de rumo ou de decisão dele) vai a ele numa mensagem curta. O resto o líder resolve com o consultor, registra com o motivo e deixa à vista para o responsável vetar.
   - As respostas entram na spec em "Esclarecimentos", e os RF são **corrigidos no lugar**, sem deixar texto contraditório.
   - Pronto quando: zero `[PERGUNTA]`.
3. **Checklist de qualidade dos requisitos.** Abra `templates/checklist-requisitos.md`.
   - Ele testa o **texto** da spec (completo, claro, mensurável, consistente, bordas), não o código.
   - **Quem escreveu não marca.** As marcas vêm do revisor sem contexto, no passo 5.
4. **Matriz de cobertura.** Abra `templates/matriz-cobertura.md`.
   - Cada RF liga a um teste (nome ou comando, com o degrau da escada da `design-doc`) e a um cartão planejado (papel I-, D- ou J-).
   - Falha quando: RF sem teste; RF sem cartão; cartão ou teste sem RF.
   - IDs com o prefixo da unidade, estáveis, **nunca renumerados**; item retirado fica como `(retirado)`.
   - Os `t_id` dos cartões entram depois de criados.
   - **Seis passadas do `analyze` do Spec Kit** sobre spec e matriz (texto em `references/speckit/analyze.md`): duplicação, ambiguidade, subespecificação, alinhamento com as regras do projeto (`AGENTS.md` e skills dele), lacunas de cobertura e inconsistência de termos. Cada achado leva gravidade, de crítico a baixo. Achado crítico ou alto bloqueia o `APROVADA`.
   - **Sem órfãos no Kanban:** todo cartão cita pelo menos um RF, e todo RF tem cartão. Depois de criar os cartões, confira de novo (`kanban_list` contra a matriz).
5. **Explique de volta.** Abra `templates/prompt-explique-de-volta.md`.
   - Lance **um subagente novo** (`delegate_task`, uma tarefa por chamada, só leitura). Ele recebe **apenas** o caminho da spec e os arquivos que ela cita. **Não resuma a entrega no prompt e não passe a conversa.**
   - **Outra família de modelo no portão completo:** o subagente herda o modelo do líder. No portão completo, o explique de volta é feito por outra família, com o mesmo prompt e só o caminho da spec. Assim o leitor sem contexto também é de outra família. Use a rota R-B (Antigravity primeiro, `agy -p` somente leitura; `codex exec -m gpt-6.3-astra -s read-only --skip-git-repo-check` só em corte crítico ou se o agy falhar; parecer gravado ao lado da spec) ou a lane de revisão (`kanban_request_review` para `revisor-<p>`). Não crie cartão `ready` assinado pelo revisor: na lane de implementação, o app-server do Codex morre no `initialize` no Windows, porque recebe `writable_roots` com barras invertidas (veja `docs/coordenador.md`, armadilhas de perfis novos). No portão enxuto, o subagente basta.
   - Ele devolve: (a) a entrega explicada com as palavras dele; (b) o teste que escreveria para cada RF; (c) tudo que teve de adivinhar, com gravidade Blocker, Major ou Nit; (d) as marcas do checklist, cada uma com justificativa.
   - **Na mesma leitura, os próximos cartões:** se os corpos já existem, dê também os caminhos deles e peça, por cartão, "pronto" ou "pronto depois destas mudanças", com a linha exata e o texto substituto, mais a conferência de que cartões paralelos não escrevem o mesmo arquivo. O leitor acha nos corpos o que a spec sozinha não mostra (valor padrão, formato de id, aceite que só o CI prova). Confira cada substituição contra os outros cartões antes de aplicar: ele não conhece os que ainda não leu. Na 2ª rodada, proíba no prompt a leitura do relatório da 1ª.
   - Compare (a) com o que você pretende. **Divergência é ambiguidade da spec**: corrija a spec. Nunca explique a intenção ao revisor.
   - Máximo de **2 rodadas**, cada uma com subagente novo. Blocker que sobrar depois da segunda vai ao consultor; se for reservado ao responsável, ele decide.
   - **Passa** quando o leitor sem contexto entende e escreve os testes sem escolher nada de comportamento nem de desenho (regra de zero decisão do Elephant-Goldfish).
   - **Portão completo (3 sinais ou risco crítico): painel do Elephant-Goldfish.** Depois do explique de volta sem Blocker, rode os revisores originais de `references/egm-revisores/`.
     - São 7 subagentes novos em paralelo, todos com `Mode: REVIEW`, o caminho da spec e os arquivos citados: `comprehension`, `design_critic`, `structural`, `style`, `implementation_readiness`, `codebase_details` e `zoom_out`.
     - Mande ao subagente o texto integral do `.md` dele, sem resumir.
     - Depois, um subagente `synthesizer` recebe só os 7 relatórios e devolve a lista única de achados por gravidade.
     - Blocker ou Major vira correção da spec, ou uma decisão registrada com o motivo.
     - Portão enxuto (1 ou 2 sinais): basta o explique de volta; o painel é opcional.
6. **Aprovar e criar os cartões.** Estado `APROVADA` quando: zero `[PERGUNTA]`; checklist marcado, ou com exceção justificada; matriz sem lacuna; explique de volta sem Blocker.
   - Grave a spec no local de desenhos do projeto e cite o caminho no cartão e no cofre. Nunca no checkout sem pedido.
   - Siga `kanban-leader-cycle`, seção 1. O corpo de cada cartão cita `SPEC <link> v<n>` e os RF que cobre, e o **Aceite** (ids I-, D-, J-) sai da matriz.
   - **Card fields:** no `## Acceptance probes` rows and no `## Proof controls`. The Aceite is checked by build + the project's test suite once on the final commit, one review pass (diff + render at the project's screen sizes) and green CI.
   - **Para o revisor do cartão:** se um cartão `done` tem diff que não toca os arquivos prometidos no cartão ou na matriz, ele está "concluído sem código" e volta. A ideia vem da extensão `verify-tasks` do Spec Kit.
   - Spec que muda depois de `APROVADA` sobe de versão, registra a mudança em "Medida" e reavalia os cartões afetados (o aceite vinculado cai, como em `projetos/<p>.toml`).

## Com design doc (faixa grande)

Não copie a `design-doc`: use-a.
- A spec é o §2 (proposta), o §3 (definição de pronto) e o §8 (pendências) do design doc. Os passos 1 a 3 desta skill já existem lá, no passo 2 da `design-doc` ("feche o que o grill acharia de graça": até 5 perguntas, checklist, `conferir_cobertura_dd.py`). Rode-os por lá.
- Fatiamento, escada de testes e publicação continuam no §9 e no passo 4 da `design-doc`. O grill é o da `grill-me`, pelo consultor.
- **O que esta skill soma:** o explique de volta (passo 5), a matriz ligada aos **cartões** com o Aceite deles (passo 4) e a medida (abaixo).

## Medir (para o piloto)

A spec traz a tabela "Medida". Registre cada pendência que surgir **depois** dos cartões criados e que a spec devia ter respondido:
- worker que bloqueia por requisito faltante ou ambíguo;
- `changes_requested` cuja causa é requisito, não defeito de código;
- mudança de versão da spec;
- pergunta nova ao responsável.

Para cada uma, anote o cartão, o tipo (requisito faltante, ambíguo, decisão do responsável, contraexemplo técnico), se o clarify já tinha a pergunta e o custo (rodadas ou cartão extra). Contraexemplo técnico não conta contra o portão: é caso do grill e da revisão.

No recibo da unidade, escreva uma linha: `Pendências pós-cartão: N (faltante a, ambíguo b, responsável c, técnico d)`.

## Spec com tela (qualquer RF visual)

"Sem defeito" (sem texto cortado, sobreposição ou contraste ruim) é piso, não aceite. Aprovar só por isso deixa a UI fraca, mesmo com todo o material disponível. A spec de tela traz:
- **Direção escrita no repositório** (`docs/design/DESIGN.md`, pela skill `design-md`). Nota de direção fora do repo não chega ao executor.
- **Exploração antes do código:** 3 direções (regra de variações da `claude-design`), pontuadas pelo `omh-visual-qa` (referência `award-judging-model.md`). A escolha e o motivo vão no DESIGN.md. O responsável escolhe só se pedir.
- **Laço visual separado da cota de correção funcional:** até 3 iterações de captura → `omh-visual-qa` → os piores defeitos → prompt. Captura antes e depois, com a mesma fixture e os tamanhos do projeto. Números e datas no locale do produto.
- **Aceite visual é da gerência** (`nucleo/revisao_integracao.md`, item 7; no Project C o avaliador está em piloto no Fable 5.2 high desde):
  - **Quem dá a nota:** um ajudante Opus do líder que não fez a tela, numa sessão nova e só de leitura. Ele recebe as capturas da tela inteira, a referência ao lado (com o vídeo, se ela tem movimento) e a rubrica. Não recebe código, spec nem a nota do worker.
  - **O revisor do cartão:** confere só código e testes, e a nota dele não aprova tela. Ele mede contra a nossa spec e contra fotos paradas, e por isso dá nota alta a tela fraca.
  - **Mínimo:** escrito na spec; o piso comum é 8/10, e o projeto pode pedir mais. Abaixo do mínimo, a tela não integra, mesmo com a revisão de código aprovada.
  - **Sem acordo em 3 voltas:** leve a galeria ao responsável, que tem a palavra final.
  - A nota do próprio worker não aprova.
- **Skills de tela do cartão `[impl]`, pela stack** (elas chegam ao OpenCode pelo `--tela` e pelos extratos dos pins, não por uma ordem no prompt: `nucleo/contrato_cartao.md`, step 3c): web: `claude-design`, `make-interfaces-feel-better`, `omh-visual-qa`; JavaFX: `ui-ux-pro-max-local-javafx`, `projeto-e-focused-tdd` (ou a de TDD do projeto), `make-interfaces-feel-better`, `omh-visual-qa`. Use as `replica-*` quando houver referência visual.
- **Referência visual:** quem monta pode ver capturas da referência. O que nunca se copia: código, logo, texto, imagem e cor de marca.
- **Correção não é salto visual.** Um cartão de formato (locale, cor pelo sinal, rótulos) deixa a tela quase igual e, se for apresentado como "o visual", decepciona. Quando o pedido é melhorar o visual, a spec redesenha **telas inteiras**: hierarquia, grid, espaçamento, cartões, gráficos com os estados vazio, erro e carregando, e a tipografia e a paleta do DESIGN.md. As capturas de antes e depois também mostram a tela inteira: recortes de cada ponto alterado escondem que nada mudou no conjunto.
- **Movimento da referência:** capturas estáticas não registram animação, e a abertura animada aparece como quadros escuros, que são descartados. Se a referência tem movimento, grave-a em vídeo ou em sequência de quadros (abertura, rolagem, hover, troca de seção). Descreva cada animação em sala limpa: o que se move, a duração, a curva e o gatilho. Um teto de movimento na spec (por exemplo, só opacidade e poucos px) precisa de motivo escrito, porque corta exatamente isso. Respeite sempre `prefers-reduced-motion`; com ele ligado, tudo fica estático. Galeria em vídeo ou GIF.
- **Galeria que o responsável acha:** gere um `GALERIA.html` na pasta de evidências, com os pares antes e depois lado a lado e a escala de cada um. Mande a ele o **caminho absoluto** e abra o arquivo no navegador dele (`powershell Start-Process '<caminho>'`). Uma nota "capturas postadas" sem caminho deixa o responsável sem saber onde olhar.

## Armadilhas

- **Spec que vira design doc.** Se aparece estrutura de classes, SQL ou nome de método, passou do ponto: isso é o "como".
- **Perguntar ao responsável o que o líder resolve.** Cada pergunta a mais trava a unidade sem ele precisar.
- **Explicar ao revisor.** Se o subagente só entendeu depois da sua explicação, a spec está ambígua.
- **Checklist marcado por quem escreveu**, e rodada nova com o mesmo subagente.
- **Spec que cresce a cada reprovação.** Na 2ª reprovação, antes da 3ª versão, olhe de onde vêm os achados que sobraram. Se pertencem a outro contrato (por exemplo, a segurança de uma rota sensível dentro da spec de uma tela), tire essa parte para uma spec própria ligada ao contrato dela, sem renumerar os IDs, e aprove a spec menor. Assim os cartões de implementação começam em paralelo, em vez de a spec ganhar anexos a cada rodada.
- **Cerimônia fora de tamanho.** Pequena é dispensada. Faixa média com 5 perguntas e 3 rodadas é sinal de que era grande.
- **Spec derivada de uma spec já aprovada** (specs de tela sobre uma BASE que passou no portão completo, por exemplo): portão enxuto, com 1 explique de volta. Major o líder corrige direto na spec e registra; rodada nova só se houver Blocker. Repetir o portão completo em cada derivada empilha rodadas de papel, e as telas ficam horas esperando, sem código.
- **Dependentes da spec viram cartões já.** Assim que a spec aprova, crie os cartões que dependem de um cartão em andamento, ligados a ele (`parents`). Eles entram sozinhos na fila quando o pai fecha, sem esperar a próxima wake do líder. Ajuste que sobrar para o arquivo comum (CSS, tokens) vira um cartão pequeno em paralelo com as primeiras telas, não mais uma etapa antes delas.
- **Tamanho e corte de cada cartão** (um comportamento, formas fechadas, eventos incomuns nomeados): só a regra "Size" de `kanban-leader-cycle/references/card-creation.md`.
- **Spec importada de ferramenta.** Nada de `specify init`, `/speckit-*`, `.specify/`, `specs/` ou `tasks.md`.

## Verificação

- O cabeçalho da spec tem faixa, sinais, estado e versão.
- Zero `[PERGUNTA]`; toda pergunta tem resposta com fonte ou decisão do responsável citada.
- Matriz sem lacuna; cada cartão criado cita `SPEC` e RF.
- O resultado do explique de volta (rodada, Blocker, Major, Nit) está registrado na spec.
- A tabela "Medida" existe, mesmo vazia.

Origem e licenças: `references/origem.md`.
