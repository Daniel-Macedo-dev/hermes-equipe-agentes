# Modo autônomo (opcional, com riscos)

> **Aviso.** Este modo **não é o padrão** deste repositório e **não é recomendado** para quem não entende os riscos abaixo. Os arquivos publicados vêm com confirmações ligadas ([seguranca.md](seguranca.md)). Aqui está o que a nossa equipe muda para rodar agentes **sem ninguém por perto**, o motivo e o que se perde.

## Por que alguém liga isso

Um time de agentes por cartões (líder, executor, revisor) trabalha em turnos que **ninguém acompanha**: workers Kanban rodam em sessões de uma consulta (`-q`), crons e webhooks não têm uma pessoa para responder `/approve`. Com as confirmações ligadas, o Hermes **recusa** o comando perigoso (`deny`) e o cartão para até alguém intervir. É o comportamento seguro. Para a equipe seguir sozinha durante a noite, é preciso trocar isso por aprovação automática. Faça só depois de decidir, por escrito, que o ganho vale o risco.

## O que a nossa configuração muda (cada item é uma escolha separada)

| Chave (em `team/papeis/padrao.toml` ou no `config.yaml` do perfil) | Padrão seguro (este repo) | Modo autônomo | Efeito |
|---|---|---|---|
| `approvals.mode` | `smart` (líder, executor) / `manual` (revisor) | `off` | `off` equivale a `--yolo`: nenhum comando passa por aprovação. |
| `approvals.single_query_mode`, `unattended_mode`, `cron_mode` | `deny` | `approve` | Sessões `-q`, webhooks, API e crons aprovam tudo o que pedirem. |
| `delegation.subagent_auto_approve` / `write_approval` (perfil do coordenador) | `false` / `true` | `true` / `false` | Subagentes e escritas de arquivo seguem sem pedir. |
| `security.protected_instruction_files` | `true` | `false` | O agente pode editar `AGENTS.md`/`CLAUDE.md`/`SOUL.md` sem passar pelo bloqueio nativo. |
| `command_allowlist` | ausente | comandos liberados um a um (por exemplo, ativar o *auto-merge*; parar e remover os contêineres do próprio teste, só pelo prefixo do nome, como `docker rm -f -v meu-app-*`) | Esses comandos passam mesmo em turnos sem ninguém. O prefixo aceita um segundo nome na mesma linha: mantenha no `deny` o nome de cada banco real. |
| Fluxo de PR do revisor | recusa `gh pr merge` sem ninguém para aprovar | libera o `gh pr merge` no `command_allowlist` | O revisor conclui o PR sozinho depois do veredito. A liberação vale para **qualquer** `gh pr merge`: usar `--match-head-commit <SHA>` é regra escrita, não trava. A lista `deny` publicada recusa `--admin`, `--squash` e `--rebase`. |
| Executor que envia o próprio branch (opção em teste em dois projetos) | recusa todo `git push` | a lista `deny` deixa passar só `git push origin wt/t_<id>`, `gh pr create` e a leitura do CI | Com `approvals.mode: off`, essa lista é a única trava local, e ela compara texto. Não impede enviar o branch de outro cartão nem um segredo: o executor roda uma busca de segredos antes, e o revisor confere. Num repositório público, o envio é público na hora. |

**No nosso time hoje (27/12/2026):**

- Coordenador, líderes e executores rodam com `approvals.mode: off`.
- O coordenador e a maioria dos líderes liberam no `command_allowlist` as categorias de script por `-e`/`-c` e por *heredoc*. Os executores liberam a de `-e`/`-c`, e um deles também a de *heredoc*. Com o modo `off`, essa lista não muda nada; ela volta a valer se o modo voltar.
- Líderes e executores rodam com `security.protected_instruction_files: false`.
- As listas `deny` continuam valendo onde existem. Vários líderes e um executor não têm nenhuma.
- Os **revisores não** usam `off`: ficam no padrão do Hermes, sem as categorias de script. Têm a lista `deny` e os comandos do `command_allowlist` (o *merge* do PR e, em alguns, limpar os contêineres do próprio teste).

Isso **não cumpre a regra de ouro abaixo**. É uma escolha nossa, com o risco descrito nesta página; não copie como padrão. É isso, junto com a autorização por objetivo (TR10), que dispensa o responsável de aprovar cartão por cartão.

Para ligar: edite `team/papeis/padrao.toml` (ou o `.toml` do projeto, em `[perfis.<perfil>.config]`), rode `catalogo_por_papel.py --tudo --projeto <chave>` (ensaio) e depois acrescente `--aplicar`. Desfazer: `catalogo_por_papel.py --tudo --desfazer <carimbo>` ou volte os valores da tabela.

**Regra de ouro:** nunca libere uma **categoria inteira** do `command_allowlist` (por exemplo, "execução de script por `-e`/`-c`"): ela aprova qualquer interpretador com qualquer código. Se precisar liberar algo, libere um comando exato e só depois de olhar o histórico de recusas (`hermes approvals suggest`).

## O que se perde (riscos reais)

1. **As listas `approvals.deny` comparam texto.** Elas bloqueiam uma linha de comando que bate com o padrão, **não** o mesmo efeito por outro caminho: um script em arquivo, um interpretador, as ferramentas de arquivo (`write_file`, `patch`) ou outro binário. Elas continuam valendo antes do `--yolo`, mas são uma rede de proteção, não uma barreira.
2. **Revisores são limitados por instrução, não por sandbox.** O revisor "só lê" porque o SOUL e o contrato do cartão mandam e porque o Hermes não oferece certas ferramentas (toolsets). Um modelo que ignore a instrução ainda consegue escrever pelo terminal. Ver [seguranca.md](seguranca.md).
3. **Com a proteção de arquivos de instrução desligada**, um agente (ou um texto malicioso que ele leu) pode reescrever as próprias regras e as de outros perfis. Mitigação nossa: a mudança passa por revisão antes de integrar e os caminhos de instrução entram na lista de revisão de risco (R2). Não elimina o risco.
4. **Injeção por conteúdo.** Páginas, issues, saídas de ferramentas e arquivos de terceiros são entradas de um agente que agora age sem confirmação.
5. **Alcance no disco.** O agente tem as permissões do usuário do sistema. Credenciais, chaves SSH, perfis de navegador e outros projetos no mesmo usuário ficam ao alcance.

## Como reduzir o dano (faça tudo, não só um)

- Rode os perfis num **usuário do sistema dedicado** ou num **contêiner** que só monta o que o projeto precisa (em modo somente leitura quando for o caso). No backend de contêiner o Hermes dispensa a checagem de comandos porque o contêiner é a barreira: então a barreira precisa existir de verdade.
- Aponte `HERMES_WRITE_SAFE_ROOT` para a pasta do projeto: ele restringe as ferramentas de arquivo (não o terminal).
- Mantenha as listas `approvals.deny` (push na branch principal, `--force`, apagar fora do projeto, ler `.env`/credenciais) **e** a proteção de segredos: nenhum perfil recebe chave que não precisa.
- Limites: teto de execuções paralelas, tempo máximo por cartão, cota por assinatura. Sem cobrança extra automática.
- Regra do time: um agente nunca pede ao responsável para "abrir mais" as confirmações para contornar uma recusa; ele bloqueia o cartão com o motivo (`regras-da-equipe`).
- Dinheiro, contas, credenciais, publicação e dados reais de produção continuam **só com o responsável**, mesmo neste modo.
- Revise de tempos em tempos: `hermes approvals suggest`, o histórico de comandos e os diffs integrados.

## Como voltar ao padrão seguro

Restaure os valores da coluna "Padrão seguro", apague do `command_allowlist` as categorias que você liberou (o renderizador não as remove), rode o renderizador com `--aplicar`, abra sessões novas (a configuração já carregada em um processo não muda com `/new`) e confira com `hermes -p <perfil> config` que `approvals.mode` não é `off`.
