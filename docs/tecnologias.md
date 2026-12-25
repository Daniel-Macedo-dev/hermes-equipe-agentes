# Tecnologias usadas

Para cada ferramenta: o que é, por que usamos, onde ela encaixa, e o link oficial de instalação. Links conferidos na data da publicação deste repositório
(páginas abertas ou resultado de busca). Se um link mudar, procure o nome da ferramenta no site oficial.

| Ferramenta | Obrigatória? | Papel |
|---|---|---|
| Hermes Agent | sim | O agente. Perfis, Kanban, skills, plugins, gateway. |
| Oh My Hermes (OMH) | recomendado | Plugin de workflows: skills, `omh_*`, DAG. |
| OpenCode | recomendado | Escreve o código dentro dos cartões do executor. |
| Orca | opcional | Gerenciador de abas de terminal/navegador e worktrees. |
| Claude Code | opcional | Consultor/revisor externo, somente leitura. |
| Codex CLI | opcional | Consultor/revisor de outra família, somente leitura. |
| Antigravity CLI | opcional | Terceira família (Google), segunda revisão. |
| Obsidian | opcional | Cofre de estado, decisões e `RETOMAR`. |
| restic | opcional | Backup versionado do código-texto e dos dados vivos. |

## Versões de referência

As versões abaixo são as que o time roda hoje e que passaram nos testes de aceitação (um turno real, um cartão ponta a ponta, a checagem de cada CLI). São ponto de partida, não exigência: leia as notas da versão antes de subir e use o método de [coordenador.md](coordenador.md#9-janela-de-atualização-de-ferramentas).

| Ferramenta | Versão | Observação |
|---|---|---|
| Hermes Agent | v1.1.1 | A atualização automática de plugins vem **ligada** desde a v1.0.4: veja a seção do Hermes. |
| Oh My Hermes (OMH) | 7.0.0 | Instalado por perfil; veja [omh.md](omh.md#8-atualizar-o-omh-e-as-rotas-de-modelo). |
| OpenCode | 2.6.7 | Versão fixada (`OPENCODE_DISABLE_AUTOUPDATE=1`) e `experimental.subagent_depth: 1`. |
| Orca | 1.4.321 | Terminais sobrevivem à atualização do app, mas os handles podem mudar. |
| Claude Code | 2.1.357 | Atualização nativa (`claude update`). |
| Codex CLI | 0.180.0 | `exec --json` ganhou tipos de evento. |
| Antigravity CLI (`agy`) | 1.6.3 | Refaça o teste de `deny` depois de cada atualização. |

## Hermes Agent

- **O que é:** agente de IA da Nous Research que roda no terminal ou desktop, com perfis isolados, Kanban nativo, skills, plugins, cron, gateway de mensagens e MCP.
- **Por que usamos:** é a base de tudo. Perfil = home isolada (config, SOUL, memória, sessões), então cada papel de cada projeto tem o seu.
- **Como encaixa:** os `config.yaml` e `SOUL.md` de `hermes/` são perfis Hermes. O dispatcher Kanban nativo é o **único** despachante da equipe (`kanban.dispatch_in_gateway`).
- **Instalar:** documentação oficial https://hermes-agent.nousresearch.com/docs (guia de início rápido: `/docs/getting-started/quickstart`). O guia mostra o instalador de uma linha para Linux/macOS/WSL2 e para Windows (PowerShell) e o comando `hermes model` para escolher o provedor. Confira o comando atual na página, não copie de terceiros.
- **Comandos que este repositório usa:** `hermes profile create <nome>`, `hermes kanban boards create <board>`, `hermes -p <perfil> config set <chave> <valor>`, `hermes model`.
- **Cuidado:** `hermes profile create --clone` copia o `.env` do perfil atual. Para perfis de projeto prefira criar vazio e fazer o login de cada um.
- **Ao atualizar:** (1) a atualização automática de plugins vem **ligada** desde a v1.0.4 (o check diário do gateway aplica upgrades de plugins sozinho). Para que cada upgrade seja deliberado e testado, desligue em cada home: `hermes -p <perfil> plugins auto-update off` (grava `plugins.auto_apply: false`). (2) No Windows, `hermes update --no-gateway-restart` ainda pode iniciar o gateway: veja a armadilha em [coordenador.md](coordenador.md#9-janela-de-atualização-de-ferramentas). (3) Com `kanban.max_spawn: 0` (pausa por configuração), o despacho **manual** também fica parado.

## Oh My Hermes (OMH)

- **O que é:** pacote de workflows para o Hermes: ~150 skills (planejar, revisar, verificar, pesquisar...), ferramentas `omh_*` (roteamento, DAG, memória, delegação), plugin e CLI. Licença MIT. Versão em uso: 7.0.0 (tabela de versões acima).
- **Por que usamos:** skills de workflow prontas (o `mapa-lider` diz qual abrir; `skills_list` de reserva), `omh_delegate_route` para escolher o modelo de um subagente, e as skills de revisão que o revisor usa.
- **Como encaixa:** plugin `omh` habilitado nos perfis de líder e executor; cada perfil tem o seu `omh_home` (memória e estado separados). Veja [omh.md](omh.md).
- **Instalar:** repositório https://github.com/rlaope/oh-my-hermes (metadata do pacote Python `oh-my-hermes`; site https://omher.app/). Siga o README de lá.

## OpenCode

- **O que é:** agente de código open source para terminal, com modo headless (`opencode run`).
- **Por que usamos:** separa quem *gerencia o cartão* (worker Hermes, modelo médio) de quem *escreve o código* (OpenCode com edit/bash limitados pelo cartão). Dá recibo por rodada e limites de tempo.
- **Como encaixa:** o executor chama `team/ferramentas/oc_run.py` dentro do worktree do cartão; a skill `skills/autonomous-ai-agents/opencode-executor` descreve o contrato. Usamos o provedor `claude-agent` (assinatura do Claude Code) como modelo de escrita: troque pelo seu provedor no `opencode.json`.
- **Instalar:** https://opencode.ai/docs/

## Orca

- **O que é:** aplicativo de código aberto (MIT) para rodar agentes em abas de terminal, navegador e worktrees paralelos, com CLI própria.
- **Por que usamos:** uma aba por líder e por coordenador, abas de navegador com o Kanban e o painel da equipe, um worktree por projeto. Mover a aba não troca SOUL, memória nem sessão.
- **Como encaixa:** `abrir_perfil.cmd/.sh` abre um perfil numa aba e exporta as variáveis `ORCA_*` (o config deixa passar via `terminal.client_env_passthrough`). A skill `skills/orca-cli` guarda os comandos.
- **Instalar:** https://github.com/stablyai/orca (site: orca.dev, link da página do repositório).
- **Ao atualizar:** os terminais continuam rodando durante a atualização do app, mas o identificador (*handle*) de um terminal pode mudar. Guarde o id da **aba** e rode `orca terminal list` de novo depois de qualquer atualização ou reinício; não reuse um handle em cache. Atualize com os agentes ociosos. Confira depois os padrões que tocam contas (troca automática de conta, medidores de uso de provedor): uma versão nova pode ligá-los, e a decisão é da pessoa.

## Claude Code

- **O que é:** CLI de agente de código da Anthropic.
- **Por que usamos:** consultor independente, só leitura: `claude -p --tools Read,Glob,Grep --output-format json`. Também é a fonte da assinatura usada pelo nosso provedor local opcional.
- **Como encaixa:** o coordenador chama o `claude -p` e guarda o parecer em arquivo + comentário no cartão. Não despacha, não edita.
- **Instalar:** https://code.claude.com/docs/en/quickstart
- **Ao atualizar:** `claude update` (instalador nativo, para manter o caminho do executável). Não atualize com um consultor rodando (no Windows o executável fica travado). Depois, uma chamada headless com o conjunto completo de flags, comparando as chaves do JSON (`result`, `usage`, `session_id`, custo) com o recibo anterior.

## Codex CLI

- **O que é:** CLI de agente de código da OpenAI.
- **Por que usamos:** contraponto de outra família que lê arquivos. Sempre com `-s read-only`.
- **Como encaixa:** consultor do coordenador e rota alternativa do R2 (segunda revisão por outra família). O perfil `revisor-codex` usa o mesmo modelo dentro do Hermes.
- **Instalar:** https://github.com/openai/codex
- **Ao atualizar:** a saída de `codex exec --json` ganhou tipos de evento (chamadas de ferramenta, subagentes, avisos rotulados): o leitor da saída deve ignorar o que não conhece. Passe o modelo sempre com `-m` explícito (o padrão de um chat novo mudou entre versões) e refaça uma chamada somente leitura depois de atualizar.

## Antigravity CLI

- **O que é:** CLI de agente do Google (família Gemini), com modo headless (`agy -p`).
- **Por que usamos:** terceira família: segunda opinião padrão e segunda revisão (R2), e juiz visual do portão TR4 (veja `regras-da-equipe`).
- **Como encaixa:** consultor read-only; a invocação com deny-by-default e pasta isolada está em [coordenador.md](coordenador.md) (seção Antigravity).
- **Instalar:** documentação oficial https://antigravity.google/docs/ (seções "Get started" e "Antigravity CLI"; o login é compartilhado entre App, CLI e IDE).
- **Ao atualizar:** a CLI muda com frequência (flags e padrões quase toda semana) e pode se atualizar sozinha. Depois de cada versão nova, refaça o teste de `deny` descrito em [coordenador.md](coordenador.md) (criar, editar e executar devem ser recusados; hash da árvore igual) e registre `agy --version`, modelo pedido e modelo observado. Em versões recentes, um hook de pré-ferramenta que sai com sucesso sem o campo `decision` passa a **permitir**: não use hook como única barreira de negação. Não rode a atualização da CLI enquanto sessões abertas dela estiverem em uso.

## Obsidian

- **O que é:** editor de notas em Markdown, local.
- **Por que usamos:** é a memória durável do time: um cofre por projeto (estado, pendências, registro datado, decisões, bloco `RETOMAR`) mais um cofre da infra. O estado de uma sessão nova vem daí, não do histórico de chat.
- **Como encaixa:** o líder grava sem ser pedido em quatro momentos (marco, decisão, parada, bloqueio). `team/ferramentas/registrar.py` acrescenta uma linha datada ao fim do registro. O caminho do cofre fica no `[contexto]` do toml do projeto.
- **Instalar:** https://obsidian.md/

## restic (backup)

- **O que é:** programa de backup com snapshots criptografados e deduplicados.
- **Por que usamos:** o código-texto da equipe vai para o Git; os dados vivos (bancos, memórias, cron, estado do OMH) não. O restic guarda snapshots diários numa pasta da nuvem, já com a cópia dos dados vivos. A senha do repositório fica **fora** de qualquer repositório Git.
- **Como encaixa:** fora do Hermes; um agendador do sistema roda o backup. Restaurar é a última fase da reconstrução do PC (ideia em [novo-projeto.md](novo-projeto.md)).
- **Instalar:** https://restic.net/ (manual: https://restic.readthedocs.io/)
