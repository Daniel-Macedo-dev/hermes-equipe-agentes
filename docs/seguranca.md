# Segurança: o que é barreira de verdade e o que é só instrução

Este documento separa o que o Hermes **impõe** do que o time apenas **combina por texto**. Leia antes de dar acesso ao terminal a qualquer agente.

Referência oficial (confira sempre a versão atual): https://hermes-agent.nousresearch.com/docs/user-guide/security

## 1. Padrões deste repositório

| Item | Padrão publicado |
|---|---|
| Aprovações | `approvals.mode: smart` (líder, executor) e `manual` (revisor); `destructive_slash_confirm: true`. |
| Turnos sem ninguém para responder (`-q`, Kanban, webhook, cron) | `single_query_mode`, `unattended_mode`, `cron_mode` = `deny`: o comando perigoso é **recusado**, nunca aprovado automaticamente. |
| Arquivos de instrução (`AGENTS.md`, `CLAUDE.md`, `SOUL.md`) | `security.protected_instruction_files: true`. |
| Subagentes | não herdam aprovação automática. |
| `command_allowlist` | ausente. Nenhuma categoria é liberada. |
| Revisor | toolsets reduzidos (sem navegador, execução de código, delegação, cron, memória); **somente leitura por instrução, não por sandbox**. |
| `oc_run.py` | recusa iniciar sem `opencode.json` com permissões explícitas de `edit`/`bash` num worktree em `.worktrees/`. É um envelope, **não um sandbox**. |

O modo sem confirmações é opcional e arriscado: [modo-autonomo.md](modo-autonomo.md).

## 2. O que NÃO é uma barreira

- **Listas `approvals.deny`.** São padrões de texto sobre a linha de comando. Não impedem o mesmo efeito por um script em arquivo, um interpretador, as ferramentas de arquivo ou outro binário.
- **"O revisor só lê."** É regra do SOUL e do contrato do cartão. O terminal do revisor existe (para `git show`, `git diff`, testes de leitura) e as ferramentas de arquivo também; o que o impede de escrever é a instrução e o gate de aprovação, não o sistema operacional.
- **`command_allowlist` por prefixo.** `docker rm -f meu-app-*` também aceita um segundo nome na mesma linha. Se liberar a limpeza de contêineres de teste, negue no `deny` o nome de cada banco real.
- **Worktrees.** Isolam histórico do Git, não o disco.
- **Permissões do OpenCode (`opencode.json`) e o `oc_run.py`.** Reduzem o que o executor pode fazer pela API do OpenCode; um comando de shell permitido ainda pode escrever fora da pasta.
- **Regras de `deny` do Antigravity (`agy --settings`).** Bloqueiam escrita e execução; **a leitura continua livre no disco**. Veja [coordenador.md](coordenador.md) (pasta isolada).
- **`.gitignore`.** É rede de proteção contra *commit* acidental, não contra vazamento.

## 3. O que É barreira (use estas)

1. **Usuário do sistema dedicado ou contêiner.** O agente tem as permissões do usuário que o roda. O backend de contêiner do Hermes (`docker`, etc.) é a fronteira real: nele, as checagens de comando são dispensadas porque o contêiner é a barreira. Monte só o necessário.
2. **Montagens somente leitura.** No backend `docker`, use `terminal.docker_volumes` com `:ro` (`"host:container:ro"`) para tudo que um revisor só deve ler; e `terminal.docker_network: false` (`--network=none`, sem rede) quando a tarefa não precisa dela. Um revisor de verdade somente leitura roda num contêiner cujo checkout está montado `:ro` e que tem uma pasta de rascunho gravável separada.
3. **`HERMES_WRITE_SAFE_ROOT`.** Restringe `write_file` e `patch` a uma ou mais pastas (separe várias com `;` no Windows e `:` nos demais). **Não restringe o terminal.** Combine com 1 ou 2.
4. **Toolsets.** `platform_toolsets.cli` e `agent.disabled_toolsets` retiram ferramentas inteiras da sessão; o Hermes **impõe** isso (a ferramenta nem é oferecida). Por isso o revisor publicado não tem navegador, execução de código, delegação, cron nem memória.
5. **Outro processo com sandbox próprio.** Para uma revisão realmente somente leitura por outra família, rode a CLI do consultor num sandbox de leitura (por exemplo, `codex exec -s read-only` num worktree descartável) e entregue o resultado em arquivo.
6. **Segredos fora do alcance.** Nenhuma chave de API em arquivos do repositório; cada perfil guarda as suas em `.env`/OAuth; não use `--clone` ao criar perfis (copia o `.env`); arquivos `.env` do projeto são de leitura negada às ferramentas de arquivo.
7. **Revisão humana de publicação.** Dinheiro, contas, publicação e dados reais continuam com o responsável.

## 4. Modelo de ameaça resumido

| Ameaça | Mitigação deste repo | Lacuna que sobra |
|---|---|---|
| Comando destrutivo pedido pelo modelo | `approvals.mode` + `deny` por turno sem ninguém + lista `deny` | Mesmo efeito via script/arquivo |
| Revisor que escreve | toolsets reduzidos + instrução + gate de aprovação | Terminal e ferramentas de arquivo continuam disponíveis; só contêiner `:ro` fecha |
| Reescrever regras (`SOUL.md`, `AGENTS.md`) | proteção nativa ligada | Desligar a proteção (modo autônomo) a remove |
| Injeção de prompt por conteúdo externo | permissões mínimas, revisão do diff, sem allowlist por categoria | Não há defesa completa contra injeção |
| Vazamento de segredos | `.env` fora do repo, deny de leitura de `.env`/credenciais, `.gitignore` | Leitura livre no disco por consultores externos |
| Publicar evidências sensíveis | `.gitignore` de recibos, transcrições, capturas e pacotes de evidência | Revisar cada arquivo antes de publicar |

## 5. Lista de conferência antes de rodar um time

- [ ] `approvals.mode` não é `off` em nenhum perfil (`hermes -p <perfil> config`).
- [ ] `single_query_mode`, `unattended_mode` e `cron_mode` são `deny`.
- [ ] `command_allowlist` está vazio ou só tem comandos exatos que você revisou.
- [ ] Os perfis rodam como um usuário/contêiner sem acesso a credenciais pessoais.
- [ ] O revisor usa o toolset reduzido; para revisão crítica, num contêiner com checkout `:ro`.
- [ ] `oc_run.py` só roda em worktrees descartáveis em `.worktrees/` com `opencode.json` restritivo.
- [ ] O `.gitignore` do seu núcleo cobre recibos, transcrições, capturas e `abas.json`.
