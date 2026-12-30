# O modelo da equipe, como funciona hoje

Complementa a [visão geral](visao-geral.png) e o [diagrama detalhado](arquitetura.png). **Como o time trabalha em paralelo (vários cartões, revisão logo após cada um):** [seção Paralelismo](#paralelismo-como-o-time-trabalha-ao-mesmo-tempo). As regras completas, no texto original (inglês/português), estão em
[`team/nucleo/`](../team/nucleo/): `papeis.md`, `contrato_cartao.md` (+ `_detalhe`), `revisao_integracao.md`, `estados.md`, `retomada.md`, `glossario.md`.

## 1. Papéis

| Papel | Perfil Hermes | Faz | Não faz |
|---|---|---|---|
| **Responsável** (humano, você) | n/a | Decide dinheiro, contas, publicação/push na branch principal, operação real, prioridade entre projetos e a reversão das próprias decisões. | Não é mensageiro entre agentes. |
| **Coordenador** | `coordinator` (o nosso se chama `workshop`) | Núcleo compartilhado (`team/`), criação de perfis e boards, gateway, prioridades transversais, cofre da infra. Com um objetivo autorizado pelo responsável (TR10), é o ponto único de contato do responsável. | Não escreve checkout de produto, não despacha cartão à mão. |
| **Líder de projeto** | `lider-<p>` | Planeja, corta cartões, integra o SHA revisado (no fluxo de PR, só as exceções), grava o cofre. Único escritor do checkout. | Não lê home, memória ou board de outro projeto. Não deixa trabalho longo no próprio turno. |
| **Executor** | `executor-<p>` | Worker do cartão `[impl]`: lê o cartão, roda o OpenCode no worktree, verifica, comita e pede revisão. Num projeto com a opção ligada (em teste), também envia o branch do próprio cartão e abre o PR. | Sem memória, sem integrar. Sem push, fora essa opção; nunca na `main`. |
| **Revisor** | `revisor-<p>` (+ `revisor-codex` manual) | Veredito no SHA exato, só leitura, em **sessão nova**. Em diffs de risco (R2) soma-se **outra família de modelo**. | Não edita, não integra. |
| **Consultor sob demanda** | CLIs externas | Parecer em arquivo, só leitura. | Não despacha, não edita. |

O líder **decide sozinho e registra** tudo que não é do responsável (lista em `papeis.md` e na regra TR2): fechar abas, limpezas dentro da retenção, trocas de sessão, ordem e paralelismo dentro de um objetivo autorizado... A linha `AUTO-DECIDED: ... | como desfazer` vai para `PENDENCIAS.md`.

## 2. Um conjunto de perfis por projeto

```
coordinator                      (um só; cwd neutro; modelo mais forte)
lider-projeto-a   executor-projeto-a   revisor-projeto-a    board: projeto-a    checkout: <PROJECTS_ROOT>/projeto-a
lider-projeto-b   executor-projeto-b   revisor-projeto-b    board: projeto-b    checkout: <PROJECTS_ROOT>/projeto-b
revisor-codex                    (manual, outra família, sem projeto)
```

Cada perfil tem a própria home: `config.yaml`, `SOUL.md`, memória, sessões e `omh_home`. Cada projeto tem **um** board Kanban, **um** checkout, **um** cofre Obsidian e **um** `projetos/<p>.toml`.
**Não se copiam credenciais, homes nem históricos entre perfis.** Os exemplos prontos estão em [`hermes/profiles/`](../hermes/profiles/); como criar um novo, em [novo-projeto.md](novo-projeto.md).

Como os perfis são gerados (fonte única):

```
team/papeis/padrao.toml          modelos, delegação, deny, plugins por papel
team/papeis/elenco_padrao.toml   cast padrão (impl, revisão, integração, arquitetura, doc, QA...)
team/projetos/<p>.toml           o que muda neste projeto
        └── team/ferramentas/catalogo_por_papel.py --tudo  ->  render_papel.py
              ├─ hermes config set (folhas do config.yaml de cada perfil)
              └─ bloco <!-- elenco:inicio --> ... <!-- elenco:fim --> do SOUL.md
```
Ensaio por padrão; `--diff` grava diffs; `--aplicar` faz backup antes; `--desfazer <carimbo>` restaura com conferência de sha256.
O texto do SOUL fora do bloco do elenco nunca é tocado (limite do bloco: 1536 bytes).

## Paralelismo: como o time trabalha ao mesmo tempo

O time **não é uma fila**. Dois níveis de paralelismo valem ao mesmo tempo:

- **Entre projetos:** cada projeto tem o seu conjunto de perfis, o seu board e o seu cofre. Vários projetos andam juntos; o coordenador fica acima de todos.
- **Dentro de um projeto:** o líder corta o objetivo em cartões **independentes** (escopo de escrita disjunto) e os roda **em paralelo**.

**Regras do paralelismo**

1. **Um worker, um worktree, uma rodada do OpenCode por cartão.** Cada cartão ganha o próprio worker `executor-<p>`, o próprio worktree do Git (`.worktrees/<cartão>`, branch `wt/<cartão>`) e a própria rodada do OpenCode. Nunca dois cartões escrevendo na mesma árvore.
2. **Tetos (config raiz, `hermes/root/config.yaml`):** um por board (`kanban.max_spawn`) e um no host inteiro, somando todos os boards (`kanban.max_in_progress`). **São ajustes, não lei.** Os nossos em 30/12/2026: **10 por board e 10 no host**. Só em 29/12 o teto por board variou entre 6 e 10. O nosso desce quando a memória livre fica abaixo de 4 GB, quando a cota de 5 horas da assinatura caminha para passar de 85% ou quando os cartões esperam mais de 20 minutos por um contêiner. O que passar do teto espera em `ready` até abrir vaga. Não há teto por área: o pool é compartilhado. Comece com menos e suba só se a máquina e a cota aguentarem.
3. **Serializa só na dependência real.** Dois cartões que mexem no mesmo arquivo, tipo ou contrato não são independentes: o líder abre antes um cartão de **contrato** (`[arquitetura]`: ADR + stub commitado) e liga os consumidores com `parents=[...]`. Sem dependência real, não se liga `parents`: o gargalo seria inventado.
4. **A revisão é por cartão e começa assim que o cartão termina (pipeline).** Enquanto o cartão 1 está em revisão, os cartões 2 a 5 continuam codando. O revisor (sessão nova; nos cartões R2, também outra família de modelo) lê o **SHA exato**; ele não edita o código, só dá o veredito. Ninguém espera o lote inteiro.
5. **Aprovou → integra na hora.** No fluxo por PR, o revisor empurra o branch `wt/<cartão>` e abre o PR como primeiro passo, para o CI rodar durante a revisão; onde a opção em teste está ligada, o executor já fez isso antes de pedir a revisão (seção 4). Ao aprovar, o revisor ativa o auto-merge. O cartão vira `done` com o PR em `MERGED`, o líder é acordado e os cartões que dependiam dele começam.
6. **Pediu mudanças → só aquele cartão volta.** O cartão volta ao próprio executor com `esperado / observado / escopo`; os outros não param. Se o mesmo achado volta duas vezes, o líder muda a abordagem, o escopo ou o cartão em vez de pedir um terceiro remendo; depois da segunda devolução, de qualquer tipo, não há uma terceira rodada completa (ver seção 4).
7. **GO de objetivo (TR10).** O responsável autoriza **um objetivo inteiro**, com limites, pelo coordenador. O líder então roda **todas as frentes** sem pedir aprovação por cartão. Uma frente bloqueada (ou com decisão `[D]` para o responsável) estaciona **só ela**; as independentes seguem no mesmo turno.
8. **Além dos cartões:** o líder usa `delegate_task` para sub-tarefas curtas (vários ajudantes em paralelo, no mesmo turno) e consultores externos de leitura (Claude Code, Codex CLI, Antigravity CLI). Trabalho longo é sempre cartão.

**Exemplo: objetivo de design**

O líder recebe "renovar a identidade visual do site" e abre 6 cartões de escopos disjuntos (cinco já podem começar, o sexto espera o primeiro), cada um com a especialidade certa do [elenco padrão](../team/papeis/elenco_padrao.toml) (`arquitetura`, `impl` com a especialidade `tela`):

| Cartão | Papel do elenco | Escopo (escrita) |
|---|---|---|
| C1 tokens de design | `[arquitetura]` (contrato) | `tokens/` |
| C2 home page | `[impl]` + `tela` | `pages/home` |
| C3 componentes | `[impl]` + `tela` | `components/` |
| C4 movimento (motion) | `[impl]` + `tela` | `motion/` |
| C5 acessibilidade | `[impl]` + `tela` | `a11y/` |
| C6 página de preços (espera o C1) | `[impl]` + `tela` | `pages/precos` |

Os cinco entram em `running` juntos (cinco das vagas do board). Se um deles precisa de algo que só outro produz (por exemplo, os componentes consomem tokens que ainda não existem), esse é o único `parents`: o cartão dependente espera o merge do pai, e o resto não espera ninguém.

Linha do tempo (cada coluna é uma fatia de tempo; as larguras são ilustrativas):

```
                              |-> tempo
C1 tokens (arquitetura)       |========RRRM
C2 home page (impl+tela)      |============RRRM
C3 componentes (impl+tela)    |==========RRR<<<<RRM
C4 motion (impl+tela)         |==============RRRM
C5 acessibilidade (impl+tela) |=======RRRM
C6 depende de C1 (parents)    |............======RRRM

=  executor + OpenCode codando no worktree do cartão
R  revisão do cartão no SHA exato (sessão nova; R2 soma outra família)
<  pediu mudanças: o cartão volta ao executor e a correção é revisada de novo
M  CI + merge (o PR abriu no começo da revisão, ou antes dela); o cartão fecha e acorda o líder; filhos de `parents` liberam
.  espera de verdade (parents), o único caso em que o time serializa
```

Lendo o diagrama: quando C5 termina, C1 a C4 ainda estão codando e a revisão de C5 já está rodando. C3 recebe mudanças, mas C2 e C4 nem sentem. C6 só começa depois do merge de C1 porque depende dele. O lote inteiro nunca é a unidade de espera.

```mermaid
flowchart LR
  L[Líder: corta o objetivo em N cartões independentes] --> C1[Cartão 1: executor + worktree + OpenCode]
  L --> C2[Cartão 2: executor + worktree + OpenCode]
  L --> CN[Cartão N, até o teto do board]
  C1 --> R1[Revisão do SHA do cartão 1]
  C2 --> R2[Revisão do SHA do cartão 2]
  CN --> RN[Revisão do SHA do cartão N]
  R1 -- aprovou --> M1[CI + merge, cartão done, acorda o líder]
  R1 -. pediu mudanças .-> C1
  R2 -- aprovou --> M2[CI + merge]
  RN -- aprovou --> MN[CI + merge]
  M1 -. libera parents .-> D[Cartão dependente]
```

## 3. Cartão e Kanban

- **Um dispatcher só** (o Kanban nativo do Hermes, dentro do gateway), para todos os boards. Limites no config raiz: `max_in_progress` (host) e `max_spawn` (por board).
- **Board explícito** em toda ferramenta Kanban (`--board` / `board=`). O board padrão não é o do projeto.
- **Contrato do cartão** (`team/nucleo/contrato_cartao.md`): **objetivo + escopo + feito-quando**, mais `## BASE` (sha do qual o branch nasce), `Execution` e `Delivery`. Cartão só com `kanban_create`, com `idempotency_key=<tarefa>:<papel>:g<n>`, **sem modelo no cartão** (vem do perfil do papel), 1 a 3 skills pinadas.
- **Estados:** `ready → running → review → done`; mais `blocked`, `scheduled` (pausa: agenda, nunca bloqueia), `triage`. Detalhe em `estados.md`.
- **Grafo padrão:** `[impl]` (+ `[doc]` em paralelo) → `[juncao]` com `parents=[...]` → revisão citando o SHA. Tarefa linear: um `[impl]` que pede a revisão.
- **Pool de workers compartilhado** por board, sem teto por área: um worker nasce por cartão e termina com ele. A área vai no prefixo do título e nos pins. Verificadores-folha (`[dominio]`, `[produto]`, `[qa]`) leem o código já integrado, não bloqueiam a cadeia e abrem cartões de correção.
- **O executor nomeia a prova de cada linha de aceite** que descreve um comportamento: um teste que já existe, o resultado de um comando, um teste temporário, uma captura de tela ou `arquivo:linha`.
- **Teste permanente só para uma falha com nome:** o executor guarda um teste novo quando sabe dizer que falha ele pega e nenhum outro teste já a pega. Dinheiro, datas, permissões, dados salvos e migrações sempre mantêm os seus. Fora dessa lista, a falta de um teste, sozinha, não devolve o cartão.
- **Testes:** enquanto corrige, só os testes do que mudou; build e suíte completa uma vez, no commit final. Suíte longa (API, integração, ponta a ponta) roda só no CI, quando o toml do projeto faz do CI o portão completo; o portão local pode rodar só os testes ligados aos arquivos mudados (por exemplo, `vitest --changed`). Essa seleção não enxerga teste que lê arquivo direto do disco (um `.css`, por exemplo): liste esses arquivos em `test.forceRerunTriggers`, no config do Vitest, e a suíte inteira roda quando um deles mudar. Exemplo em [`projeto-b.toml`](../team/projetos/projeto-b.toml).
- **Telas:** as capturas são nos tamanhos do próprio projeto (`AGENTS.md` ou o cartão). Só um site que não informa nenhum usa 390 e 1440.
- **Tamanho do cartão:** a meta é cerca de 100 linhas de produto (sem testes, documentos, dados nem arquivos gerados), e quem escreve para em 200. Um cartão maior diz o motivo no corpo. Não corte abaixo do que funciona sozinho: todo cartão paga um preço fixo, então consertos minúsculos da mesma área vão juntos. É uma meta, não um ganho provado ([números](melhoria.md#o-que-testamos-de-28-a-30122026)).
- **O primeiro cartão de um projeto** é a menor coisa que liga e passa no CI, e entra sozinho. Os outros são cartões pequenos que não seguram ninguém.
- **A primeira versão tem só o necessário.** Pergunte de cada cartão: sem ele, a pessoa ainda faz o trabalho do começo ao fim? Se sim, ele fica para depois da versão. Aprovação errada ou dinheiro errado no uso comum, perda de dados e falha de segurança ficam dentro. O último cartão escreve no README o que a versão não faz. Passo a passo: [`card-creation.md`](../skills/devops/kanban-leader-cycle/references/card-creation.md), "Cutting a version to the essential".
- **Janela de contexto:** se o modelo e a rota oferecem 1 milhão de tokens, peça-o também no executor e no revisor, não só no líder ([providers.md](../hermes/providers.md#janela-de-contexto-de-1-milhão)).
- **Trabalho longo é cartão**, não turno do líder. `delegate_task` só para filho curto; modo `--goal --goal-max-turns 8 --max-runtime 45m` para cartões com juiz de meta.
- **Código:** o executor roda o OpenCode ([integracoes.md](integracoes.md)) e confere o resultado na mesma execução do cartão (goal mode). Um cartão sem goal mode pode ser estacionado durante a rodada e volta a `ready` pelo cron `retorno-oc`, sem agente.

## 4. Revisão e integração (R1 / R2)

- **R1:** sessão nova do revisor do projeto, só leitura, no SHA do pedido. Vereditos: aprovar ou `changes_requested` com `esperado / observado / escopo`. Rejeitar **nunca** é `kanban_complete`.
- **R2:** quando o diff toca os `r2_caminhos` do projeto (migrações, identidade, config, CI, dependências...), exige também a leitura de **outra família** no mesmo SHA: Antigravity (`agy -p`) primeiro, Codex (`-s read-only`) se a cota do primeiro acabar, e o contrário. Cota baixa não é cota esgotada. Se as duas outras famílias estão de fato indisponíveis, a revisão do Claude e o CI verde bastam para integrar; o líder anota uma **segunda olhada tardia**, feita quando a cota voltar (ou, enquanto não houver, por uma sessão nova do Claude que não escreveu nem revisou). Exceção: projeto em que um erro custa dinheiro de verdade espera a outra família.
- **O veredito da outra família é um conselho** (adotado em 29/12/2026, depois de um [teste pequeno](melhoria.md#o-que-testamos-de-28-a-30122026)). O nosso revisor reproduz cada achado e dá a nota: só o que ele classifica como `must` devolve o cartão. O resto vai para a lista, com a reprodução e o motivo de não ser `must`. A mesma exceção vale aqui: com dinheiro de verdade, a outra família precisa aprovar.
- **O que devolve o cartão** (uma definição só, a mesma para as duas revisões): um achado `must`, que é um destes: (a) defeito que a mudança cria ou expõe e que uma pessoa encontra no uso normal; (b) requisito declarado não atendido, com o produto se comportando errado; (c) teste vermelho causado pelo cartão, ou trabalho fora do escopo; (d) dado errado ou perdido, dinheiro errado ou falha de segurança criada, exposta ou facilitada pela mudança. Sem `must`, o veredito é **aprovar**, com o resto listado na aprovação. Um problema grave que já existia na base, e que a mudança não piora, não segura este merge: ganha cartão próprio na hora, antes do resto, e segura o próximo release.
- **Um `should` só vira cartão** se é defeito de produto num caminho comum, ou se pode mostrar dinheiro errado, perder dado ou expô-lo. Os demais ficam anotados na aprovação, sem cartão.
- **Limpeza do próprio teste:** o revisor não edita código, mas pode remover os contêineres que o teste dele abriu, só pelo prefixo do nome e quando o toml do projeto libera ([`revisao_integracao.md`](../team/nucleo/revisao_integracao.md), item 3).
- **Correções:** o número de devoluções (`changes_requested`) vai escrito em cada retorno. O mesmo achado devolvido duas vezes vai ao líder, que muda a abordagem, o escopo ou o cartão. Depois da **segunda devolução**, de qualquer tipo, não há uma terceira rodada completa: o líder decide na hora, juntando a parte boa e pondo o resto num cartão pequeno, ou dividindo o cartão.
- **Aprovou → integra na hora (TR9).** Se algo quebrar depois, abre-se um cartão de correção; nada fica parado esperando o líder.
- **Fluxo local:** `git merge --ff-only <sha>` (mantém o SHA). Cherry-pick/merge mudam o SHA e voltam à revisão.
- **Fluxo por PR** (`fluxo_integracao = "pr"` no toml): o **revisor** (com o config de push do perfil dele, sem editar código) empurra `wt/<id>` e abre o PR antes de ler o diff; o CI roda; na aprovação ele ativa `gh pr merge <n> --auto --merge --match-head-commit <sha>`. Nunca na `main`, nunca `--force`, sem tags. O cartão só conclui com o PR em `MERGED`. O líder só trata exceções. Cerca de deny em `padrao.toml` (`[fluxo_pr.revisor.config]`).
- **Opção: o executor envia o branch e abre o PR** (em teste em dois projetos desde 29/12/2026). Vale só onde o toml do projeto tem um passo de envio (SEND) em `[papeis.executor].entrega`; nos outros, o revisor faz como acima. O executor confere os arquivos e procura segredos, envia **só** `wt/<id>`, abre o PR, lê o CI do próprio PR (no máximo 25 minutos por rodada, com um só conserto) e então pede revisão. O revisor continua ativando o merge. A lista `deny` do executor deixa passar só essas formas de comando; ela compara texto, não é uma barreira. Exemplo comentado em [`projeto-b.toml`](../team/projetos/projeto-b.toml).
- **PR que espera o merge do pai:** com a revisão aprovada e o PR do pai ainda aberto, o revisor liga o pai (`kanban_link`) e usa `kanban_block` com `kind="dependency"`. A vaga fica livre e o cartão volta sozinho à revisão quando o pai fecha.
- **TR11:** commits pequenos, cada um com teste verde, com a identidade Git do mantenedor humano (sem autor de IA), integrados por PR.

## 5. Estado, retomada e troca de sessão

- **Estado = Git + board + cofre Obsidian.** Sessão nova começa pelo bloco `RETOMAR` da nota de estado do projeto, pelo board (`kanban_show`) e pelo Git, nunca pelo histórico de conversa.
- **Troca de sessão em ~250k tokens por chamada** (TR5), num ponto seguro: `RETOMAR` escrito, nenhuma edição pela metade, subagentes e fila vazios. Antes de escrever o `RETOMAR`, o líder responde às perguntas paradas nos cartões, porque elas não acordam nenhuma das duas sessões. O `RETOMAR` é reescrito, não aumentado: só o que a próxima sessão precisa fazer. O líder religa as assinaturas do Kanban na sessão nova (`religar_inscricoes.py`) e confere cartão por cartão: um que fique de fora nunca mais acorda o líder.
- **Pausa** de um projeto inteiro = `pausado = "<razão>"` no topo do toml; o cron `retorno-oc` ignora esse board.
- **Quatro momentos de registro no cofre, sem ser pedido:** marco fechado, decisão, parada, bloqueio.

Para saber se uma mudança nestas regras melhorou o time, veja [melhoria.md](melhoria.md).

## 6. Consultores e pesquisa

Claude Code (`claude -p ...` somente leitura), Codex CLI (`-s read-only`) e Antigravity CLI (`agy -p`) dão parecer em arquivo + comentário no cartão. No limite de uma família, **relata** e escolhe outra rota incluída: não tenta de novo para driblar, não paga fallback (TR7). Pesquisa pública: `web_search` para achar, `web_extract` na fonte primária; snippet não é fonte.

## 7. Comunicação entre agentes

Resultados de rotina ficam **no próprio cartão**. Quando precisa de recado direto, um único `avisar_sessao.py --para <perfil>` por destinatário (entrega por cartão Kanban com assinatura de acordar). O líder escala ao coordenador com `avisar_coordenador.py`. Nunca digitar no terminal de outra aba. Todo texto entre agentes é em inglês (TR8).
