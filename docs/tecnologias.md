# Tecnologias usadas

Para cada ferramenta: o que é, por que usamos, onde ela encaixa, e o link oficial de instalação. Links conferidos na data da publicação deste repositório
(páginas abertas ou resultado de busca). Se um link mudar, procure o nome da ferramenta no site oficial.

| Ferramenta | Obrigatória? | Papel |
|---|---|---|
| Hermes Agent | sim | O agente. Perfis, Kanban, skills, plugins, gateway. |
| Oh My Hermes (OMH) | recomendado | Plugin de workflows: roteamento de skills, `omh_*`, DAG. |
| OpenCode | recomendado | Escreve o código dentro dos cartões do executor. |
| Orca | opcional | Gerenciador de abas de terminal/navegador e worktrees. |
| Claude Code | opcional | Consultor/revisor externo, somente leitura. |
| Codex CLI | opcional | Consultor/revisor de outra família, somente leitura. |
| Antigravity CLI | opcional | Terceira família (Google), segunda revisão. |
| Obsidian | opcional | Cofre de estado, decisões e `RETOMAR`. |
| restic | opcional | Backup versionado do código-texto e dos dados vivos. |

## Hermes Agent

- **O que é:** agente de IA da Nous Research que roda no terminal ou desktop, com perfis isolados, Kanban nativo, skills, plugins, cron, gateway de mensagens e MCP.
- **Por que usamos:** é a base de tudo. Perfil = home isolada (config, SOUL, memória, sessões), então cada papel de cada projeto tem o seu.
- **Como encaixa:** os `config.yaml` e `SOUL.md` de `hermes/` são perfis Hermes. O dispatcher Kanban nativo é o **único** despachante da equipe (`kanban.dispatch_in_gateway`).
- **Instalar:** documentação oficial https://hermes-agent.nousresearch.com/docs (guia de início rápido: `/docs/getting-started/quickstart`). O guia mostra o instalador de uma linha para Linux/macOS/WSL2 e para Windows (PowerShell) e o comando `hermes model` para escolher o provedor. Confira o comando atual na página, não copie de terceiros.
- **Comandos que este repositório usa:** `hermes profile create <nome>`, `hermes kanban boards create <board>`, `hermes -p <perfil> config set <chave> <valor>`, `hermes model`.
- **Cuidado:** `hermes profile create --clone` copia o `.env` do perfil atual. Para perfis de projeto prefira criar vazio e fazer o login de cada um.

## Oh My Hermes (OMH)

- **O que é:** pacote de workflows para o Hermes: ~150 skills (planejar, revisar, verificar, pesquisar...), ferramentas `omh_*` (roteamento, DAG, memória, delegação), plugin e CLI. Licença MIT. Nossa versão: 5.0.3.
- **Por que usamos:** roteamento pronto de pedido → skill, `omh_delegate_route` para escolher o modelo de um subagente, e as skills de revisão que o revisor usa.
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

## Claude Code

- **O que é:** CLI de agente de código da Anthropic.
- **Por que usamos:** consultor independente, só leitura: `claude -p --tools Read,Glob,Grep --output-format json`. Também é a fonte da assinatura usada pelo nosso provedor local opcional.
- **Como encaixa:** o coordenador chama o `claude -p` e guarda o parecer em arquivo + comentário no cartão. Não despacha, não edita.
- **Instalar:** https://code.claude.com/docs/en/quickstart

## Codex CLI

- **O que é:** CLI de agente de código da OpenAI.
- **Por que usamos:** contraponto de outra família que lê arquivos. Sempre com `-s read-only`.
- **Como encaixa:** consultor do coordenador e rota alternativa do R2 (segunda revisão por outra família). O perfil `revisor-codex` usa o mesmo modelo dentro do Hermes.
- **Instalar:** https://github.com/openai/codex

## Antigravity CLI

- **O que é:** CLI de agente do Google (família Gemini), com modo headless (`agy -p`).
- **Por que usamos:** terceira família: segunda opinião padrão e segunda revisão (R2), e juiz visual do portão TR4 (veja `regras-da-equipe`).
- **Como encaixa:** consultor read-only; a invocação com deny-by-default e pasta isolada está em [coordenador.md](coordenador.md) (seção Antigravity).
- **Instalar:** documentação oficial https://antigravity.google/docs/ (seções "Get started" e "Antigravity CLI"; o login é compartilhado entre App, CLI e IDE).

## Obsidian

- **O que é:** editor de notas em Markdown, local.
- **Por que usamos:** é a memória durável do time: um cofre por projeto (estado, pendências, registro datado, decisões, bloco `RETOMAR`) mais um cofre da infra. O estado de uma sessão nova vem daí, não do histórico de chat.
- **Como encaixa:** o líder grava sem ser pedido em quatro momentos (marco, decisão, parada, bloqueio). `team/ferramentas/registrar.py` acrescenta uma linha datada ao fim do registro. O caminho do cofre fica no `[contexto]` do toml do projeto.
- **Instalar:** https://obsidian.md/

## restic (backup)

- **O que é:** programa de backup com snapshots criptografados e deduplicados.
- **Por que usamos:** o código-texto da equipe vai para o Git; os dados vivos (bancos, memórias, cron, estado do OMH) não. O restic guarda snapshots em outro disco, e há uma cópia zip diária dos dados vivos. A senha do repositório fica **fora** de qualquer repositório Git.
- **Como encaixa:** fora do Hermes; um agendador do sistema roda o backup. Restaurar é a última fase da reconstrução do PC (ideia em [novo-projeto.md](novo-projeto.md)).
- **Instalar:** https://restic.net/ (manual: https://restic.readthedocs.io/)
