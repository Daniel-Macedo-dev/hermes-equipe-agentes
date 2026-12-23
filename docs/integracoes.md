# Como as ferramentas se encaixam

Links de instalação em [tecnologias.md](tecnologias.md). Aqui, o encaixe.

## OpenCode: quem escreve o código do cartão

1. O dispatcher cria o worktree do cartão (`<checkout>/.worktrees/<card>`, branch `wt/<card>`). O plugin opcional `base-do-cartao` (`team/ferramentas/base_do_cartao.py`) faz o branch nascer no `## BASE` do cartão, sem corrida com o dispatcher.
2. O worker `executor-<p>` lê o cartão e prepara o `opencode.json` do worktree: escopo de edição e **allowlist exata de comandos bash** vinda de `papeis.executor.opencode_bash` do toml.
3. Roda `team/ferramentas/oc_run.py` (envelope do `opencode run`; requer o `preparar_oc.py`, **não incluído**: você fornece o seu): timeout duro, guarda contra laço (N erros iguais seguidos), `started.json`, `receipt.json` e um `RECEIPT.md` para o revisor (arquivos mudados, comandos, resultados, erros). Modelo e esforço do OpenCode são pedidos pelo envelope (`claude-agent/sonnet#high` no nosso caso) e conferidos no recibo.
4. Um cartão em goal mode (o comum) espera a rodada na própria execução e segue para a conferência. Um cartão sem goal mode larga o run em background e agenda o cartão (`kanban_schedule(reason="OC_RUN=...")`); o cron `retorno_oc.py` (sem agente, 1 min) devolve o cartão a `ready` com `OC_RETORNO` quando o recibo existe, `OC_PERDIDO` se o processo morreu, `OC_NAO_INICIOU` se não iniciou em 10 min.
5. Verificação final **uma vez** no commit final, `HANDOFF` com o SHA, `kanban_request_review(reviewer="revisor-<p>")`.

Detalhe do contrato: `skills/autonomous-ai-agents/opencode-executor/` e a seção "Execução de código" de `team/nucleo/contrato_cartao.md`. Casos de fallback (o worker escreve sem OpenCode) são fechados na skill (3 casos).

## Orca: abas por perfil

- Uma aba `Hermes - <Projeto>` por líder e uma para o coordenador; uma aba de navegador com o Kanban (`http://localhost:9119/kanban`, o dashboard do Hermes) e, se houver, uma com o preview do produto. As abas de cada projeto estão **como dados** em `[[orca.aba]]` do toml, e quem retoma o projeto cria só as que faltam.
- `abrir_perfil.cmd` / `.sh <perfil> <board> [args]` abre o perfil com `HERMES_KANBAN_BOARD` e as variáveis `ORCA_*`.
- Workers de cartão rodam **sem aba** (processos do dispatcher). Aba é só para sessões de conversa.
- Mover uma aba não troca SOUL, memória, cwd nem sessão. Skill: `skills/orca-cli/`.

## Obsidian: um cofre por projeto

Cada projeto tem `Estado.md` (ESTADO VIGENTE + **Pendências vigentes** = única fonte da próxima ação + bloco `RETOMAR`), `Registro.md` (linhas datadas, acrescentadas por `registrar.py`), `PENDENCIAS.md` (mandato e `[ ] [~] [D] [x]`, incluindo `## AUTO-DECIDED`) e as decisões. O coordenador mantém o cofre da infra com a mesma forma. Os caminhos ficam em `[contexto]` do toml.

## Consultores externos

Claude Code, Codex CLI e Antigravity CLI: só leitura, uma tarefa por chamada, resposta guardada em arquivo e citada no cartão. Invocações testadas no SOUL do coordenador (`hermes/profiles/coordinator/SOUL.md`) e em [coordenador.md](coordenador.md) (seção Antigravity).

## Backup

Código-texto: Git (repositório privado da equipe e dos cofres). Dados vivos (bancos, memórias, cron, OMH): snapshots diários do restic numa pasta da nuvem, com cópia dos dados vivos. Segredos: gerenciador de senhas, nunca no Git; a senha do restic fica fora de qualquer repositório.

## Gateway e dashboard

O gateway do Hermes sobe com o PC e hospeda o dispatcher Kanban. O dashboard (`localhost:9119`) mostra os boards. Um painel de equipe local (plugin nosso) lista cartões por projeto; não está neste repositório.
