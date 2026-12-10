# O modelo da equipe, como funciona hoje

Complementa o diagrama ([arquitetura.png](arquitetura.png)). As regras completas, no texto original (inglês/português), estão em
[`team/nucleo/`](../team/nucleo/): `papeis.md`, `contrato_cartao.md` (+ `_detalhe`), `revisao_integracao.md`, `estados.md`, `retomada.md`, `glossario.md`.

## 1. Papéis

| Papel | Perfil Hermes | Faz | Não faz |
|---|---|---|---|
| **Responsável** (humano, você) | n/a | Decide dinheiro, contas, publicação/push na branch principal, operação real, prioridade entre projetos e a reversão das próprias decisões. | Não é mensageiro entre agentes. |
| **Coordenador** | `coordinator` (o nosso se chama `workshop`) | Núcleo compartilhado (`team/`), criação de perfis e boards, gateway, prioridades transversais, cofre da infra. Com um objetivo autorizado pelo responsável (TR10), é o ponto único de contato do responsável. | Não escreve checkout de produto, não despacha cartão à mão. |
| **Líder de projeto** | `lider-<p>` | Planeja, corta cartões, integra o SHA revisado, grava o cofre. Único escritor do checkout. | Não lê home, memória ou board de outro projeto. Não deixa trabalho longo no próprio turno. |
| **Executor** | `executor-<p>` | Worker do cartão `[impl]`: lê o cartão, roda o OpenCode no worktree, verifica, comita e pede revisão. | Sem memória, sem push, sem integrar. |
| **Revisor** | `revisor-<p>` (+ `revisor-codex` manual) | Veredito no SHA exato, só leitura. **Outra família de modelo** que a de quem escreveu o código. | Não edita, não integra. |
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

## 3. Cartão e Kanban

- **Um dispatcher só** (o Kanban nativo do Hermes, dentro do gateway), para todos os boards. Limites no config raiz: `max_in_progress` (host) e `max_spawn` (por board).
- **Board explícito** em toda ferramenta Kanban (`--board` / `board=`). O board padrão não é o do projeto.
- **Contrato do cartão** (`team/nucleo/contrato_cartao.md`): **objetivo + escopo + feito-quando**, mais `## BASE` (sha do qual o branch nasce), `Execution` e `Delivery`. Cartão só com `kanban_create`, com `idempotency_key=<tarefa>:<papel>:g<n>`, **sem modelo no cartão** (vem do perfil do papel), 1 a 3 skills pinadas.
- **Estados:** `ready → running → review → done`; mais `blocked`, `scheduled` (pausa: agenda, nunca bloqueia), `triage`. Detalhe em `estados.md`.
- **Grafo padrão:** `[impl]` (+ `[doc]` em paralelo) → `[juncao]` com `parents=[...]` → revisão citando o SHA. Tarefa linear: um `[impl]` que pede a revisão.
- **Pool de workers compartilhado** por board, sem teto por área: um worker nasce por cartão e termina com ele. A área vai no prefixo do título e nos pins. Verificadores-folha (`[dominio]`, `[produto]`, `[qa]`) leem o código já integrado, não bloqueiam a cadeia e abrem cartões de correção.
- **Trabalho longo é cartão**, não turno do líder. `delegate_task` só para filho curto; modo `--goal --goal-max-turns 8 --max-runtime 45m` para cartões com juiz de meta.
- **Código:** o executor roda o OpenCode ([integracoes.md](integracoes.md)) e o cartão volta a `ready` quando a rodada termina (cron `retorno-oc`, sem agente).

## 4. Revisão e integração (R1 / R2)

- **R1:** sessão nova do revisor do projeto, só leitura, no SHA do pedido. Vereditos: aprovar ou `changes_requested` com `esperado / observado / escopo`. Rejeitar **nunca** é `kanban_complete`.
- **R2:** quando o diff toca os `r2_caminhos` do projeto (migrações, identidade, config, CI, dependências...), exige também aprovação de **outra família** no mesmo SHA: Antigravity (`agy -p`) primeiro, Codex (`-s read-only`) se a cota do primeiro acabar, e o contrário.
- **Correções por geração:** 2 rodadas de `changes_requested` por cartão; na 3ª o implementador bloqueia com `ESCALA-2R` e o líder abre o sucessor `g+1` (no máximo `g2`).
- **Aprovou → integra na hora (TR9).** Se algo quebrar depois, abre-se um cartão de correção; nada fica parado esperando o líder.
- **Fluxo local:** `git merge --ff-only <sha>` (mantém o SHA). Cherry-pick/merge mudam o SHA e voltam à revisão.
- **Fluxo por PR** (`fluxo_integracao = "pr"` no toml): o **revisor** empurra `wt/<id>`, abre o PR, o CI roda, e na aprovação ativa `gh pr merge <n> --auto --merge --match-head-commit <sha>`. Nunca na `main`, nunca `--force`, sem tags. O cartão só conclui com o PR em `MERGED`. O líder só trata exceções. Cerca de deny em `padrao.toml` (`[fluxo_pr.revisor.config]`).
- **TR11:** commits pequenos, cada um com teste verde, com a identidade Git do mantenedor humano (sem autor de IA), integrados por PR.

## 5. Estado, retomada e troca de sessão

- **Estado = Git + board + cofre Obsidian.** Sessão nova começa pelo bloco `RETOMAR` da nota de estado do projeto, pelo board (`kanban_show`) e pelo Git, nunca pelo histórico de conversa.
- **Troca de sessão em ~250k tokens por chamada** (TR5), num ponto seguro: `RETOMAR` escrito, nenhuma edição pela metade, subagentes e fila vazios. O líder religa as assinaturas do Kanban na sessão nova (`religar_inscricoes.py`).
- **Pausa** de um projeto inteiro = `pausado = "<razão>"` no topo do toml; o cron `retorno-oc` ignora esse board.
- **Quatro momentos de registro no cofre, sem ser pedido:** marco fechado, decisão, parada, bloqueio.

## 6. Consultores e pesquisa

Claude Code (`claude -p ...` somente leitura), Codex CLI (`-s read-only`) e Antigravity CLI (`agy -p`) dão parecer em arquivo + comentário no cartão. No limite de uma família, **relata** e escolhe outra rota incluída: não tenta de novo para driblar, não paga fallback (TR7). Pesquisa pública: `web_search` para achar, `web_extract` na fonte primária; snippet não é fonte.

## 7. Comunicação entre agentes

Resultados de rotina ficam **no próprio cartão**. Quando precisa de recado direto, um único `avisar_sessao.py --para <perfil>` por destinatário (entrega por cartão Kanban com assinatura de acordar). O líder escala ao coordenador com `avisar_coordenador.py`. Nunca digitar no terminal de outra aba. Todo texto entre agentes é em inglês (TR8).
