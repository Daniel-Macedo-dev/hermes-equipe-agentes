# Hermes: time de agentes por projeto (manual de configuração e modo de trabalho)

Este repositório é um **manual com os arquivos prontos** para montar um time de agentes Hermes: um coordenador e, por projeto, um líder, um executor e um revisor.
Traz configs, SOULs, skills, o contrato dos cartões, as ferramentas que geram os perfis e um diagrama da infraestrutura.
Só foi removido o que é privado (nomes de projetos, caminhos, ids, segredos, memórias). A estrutura é a real.

> Versão em inglês: [README.en.md](README.en.md).

> **O time trabalha em paralelo, não em fila.** O líder corta o objetivo em cartões independentes e roda todos ao mesmo tempo (até 6 por board, 10 no host), cada um com o próprio executor, worktree e rodada do OpenCode. A revisão é por cartão e começa assim que ele termina; aprovou, o PR é integrado na hora. Linha do tempo, tetos e regras: **[Paralelismo: como o time trabalha ao mesmo tempo](docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo)**.

> **Como vocês auditam o trabalho dos agentes?** Cada tarefa é um cartão, quem revisa não é quem escreveu, e a ideia é medir cada mudança de regra. Resposta curta, números e lista para copiar: **[Como auditamos](docs/melhoria.md)**.

## Modo de uso

**Para quem é:** para quem responde por um ou mais projetos de software e quer delegar o trabalho a agentes Hermes sem perder o controle de dinheiro, contas e publicação. Você é o **responsável**: os agentes decidem e registram o resto.

**Como começar (4 passos):**

1. **Leia** a [ideia em 8 linhas](#a-ideia-em-8-linhas) e o [modelo da equipe](docs/modelo-da-equipe.md). Depois leia [docs/seguranca.md](docs/seguranca.md): ele diz o que é barreira de verdade e o que é só instrução.
2. **Instale** o Hermes e escolha um provedor ([docs/tecnologias.md](docs/tecnologias.md), [hermes/providers.md](hermes/providers.md)). Os padrões deste repositório pedem confirmação antes de comandos perigosos.
3. **Crie os perfis do primeiro projeto** a partir dos templates: [Início rápido A](#a-só-a-configuração-do-hermes-sem-as-outras-ferramentas); para a montagem completa, [B](#b-montagem-completa-time-de-agentes-por-projeto) e [docs/novo-projeto.md](docs/novo-projeto.md).
4. **Dê o primeiro objetivo ao coordenador** (aba aberta em `hermes/infra-cwd/`). Ele cria o board, o líder planeja os cartões, o executor escreve o código no worktree do cartão e o revisor dá o veredito. Você é consultado só para dinheiro, contas, publicação e prioridade.

**Onde fica cada parte:**

| Quero... | Vá para |
|---|---|
| entender os papéis e o fluxo de um cartão | [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md), [team/nucleo/](team/nucleo/) |
| configurar um perfil | [hermes/templates/](hermes/templates/) e [hermes/profiles/](hermes/profiles/) (exemplos prontos) |
| registrar um projeto | [team/projetos/](team/projetos/), [team/papeis/projeto_modelo.toml](team/papeis/projeto_modelo.toml) |
| ver as regras da equipe e as skills | [skills/](skills/README.md), em especial `regras-da-equipe` |
| operar como coordenador | [docs/coordenador.md](docs/coordenador.md) |
| saber como auditamos o trabalho e se o time está melhorando | [docs/melhoria.md](docs/melhoria.md) |
| atualizar Hermes, OMH, OpenCode e as CLIs sem quebrar o time | [docs/coordenador.md, seção 9](docs/coordenador.md#9-janela-de-atualização-de-ferramentas) e as [versões de referência](docs/tecnologias.md#versões-de-referência) |
| rodar sem confirmações (opcional, com riscos) | [docs/modo-autonomo.md](docs/modo-autonomo.md) |
| saber o que cada tecnologia faz | [docs/tecnologias.md](docs/tecnologias.md), [docs/omh.md](docs/omh.md), [docs/integracoes.md](docs/integracoes.md) |

> **Aviso de segurança.** Os padrões deste repositório vêm com confirmações **ligadas** (`approvals.mode: smart` ou `manual`), proteção dos arquivos de instrução **ligada** e nenhuma aprovação automática para sessões sem ninguém para responder (nelas, o comando perigoso é **recusado**). Agentes com acesso ao terminal podem apagar e alterar arquivos do seu computador: rode num usuário ou contêiner sem acesso ao que importa. O **revisor é somente leitura por instrução, não por sandbox**. As listas de comandos negados (`deny`) comparam texto e **não** impedem o mesmo efeito por script ou pelas ferramentas de arquivo. Do mesmo modo, as regras de `deny` dos consultores externos (por exemplo, `agy --settings`) bloqueiam escrita e execução, **não a leitura**: rode-os num arquivo de settings verificado e numa pasta isolada que exponha só o material aprovado ([docs/coordenador.md](docs/coordenador.md)). Para a barreira de verdade, veja [docs/seguranca.md](docs/seguranca.md). O modo sem confirmações que usamos é uma escolha **opcional e arriscada**, descrita em [docs/modo-autonomo.md](docs/modo-autonomo.md): leia antes de desligar qualquer confirmação.

> **Nunca publique evidências.** Recibos, transcrições, capturas de tela, pacotes de evidência e bancos de sessão/Kanban podem conter caminhos, nomes, tokens e dados de clientes. O `.gitignore` deste repositório já os exclui; mantenha-o assim no seu núcleo e revise cada arquivo antes de um `git add`.

![Visão geral da equipe de agentes](docs/visao-geral.png)

Diagrama detalhado (todos os campos e regras): [docs/arquitetura.png](docs/arquitetura.png) · vetorial: [docs/arquitetura.svg](docs/arquitetura.svg) · editável (draw.io): [docs/arquitetura.drawio](docs/arquitetura.drawio). A visão geral também tem [SVG](docs/visao-geral.svg) e [draw.io](docs/visao-geral.drawio).

## A ideia em 8 linhas

1. **Um coordenador** (perfil Hermes) cuida da infraestrutura compartilhada e conversa com o responsável pelo projeto (você).
2. **Cada projeto tem o seu conjunto de perfis:** `lider-<projeto>`, `executor-<projeto>`, `revisor-<projeto>`, com **board Kanban**, checkout, SOUL, memória e home do OMH próprios.
3. O **líder** planeja e corta cartões **independentes, rodados em paralelo** ([como](docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo)). Cada cartão tem o seu **executor** (worker), que usa o **OpenCode** para escrever o código num *git worktree* só dele.
4. O **revisor** dá o veredito sobre o SHA exato. A revisão comum (R1) roda numa sessão nova, que não escreveu o código; no nosso uso, de Claude. Os cartões R2 (quando o diff toca caminhos de risco) acrescentam **outra família de modelo**.
5. Aprovado, o código entra por **pull request** (o revisor abre o PR e ativa o auto-merge, sem editar o código; o cartão só fecha com `MERGED`) ou por *fast-forward* local.
6. **Consultores externos** (Claude Code, Codex CLI, Antigravity CLI) só leem e opinam, por instrução. Não despacham nem editam.
7. O estado vive em **Obsidian** (um cofre por projeto) e no Git, não no histórico de conversa. Sessões trocam por volta de **250k tokens**, a partir do bloco `RETOMAR`.
8. O **responsável** decide só dinheiro, contas, publicação, prioridade e a reversão das próprias decisões. O resto, os agentes decidem e registram (linha `AUTO-DECIDED`, com o motivo e como desfazer).

Detalhes: [team/README.md](team/README.md) e [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md).

## Mapa do repositório

| Pasta | O que tem |
|---|---|
| `hermes/root/` | `config.yaml` raiz comentado (kanban, compressão, slots auxiliares, plugins). |
| `hermes/templates/` | Templates por papel: config + SOUL de líder, executor, revisor (com `<PLACEHOLDERS>`). |
| `hermes/profiles/` | **Exemplos já renderizados:** `coordinator`, `revisor-codex` e os conjuntos `*-projeto-a` e `*-projeto-b` (gerados por `hermes/render_examples.py`). |
| `hermes/providers.md` | Provedores: o que usamos, a rota local opcional, e a alternativa padrão (Anthropic / OpenAI / outros). |
| `hermes/infra-cwd/AGENTS.md` | Pasta neutra onde o coordenador abre a sessão. |
| `team/nucleo/` | Regras do time: papéis, contrato do cartão, revisão e integração, estados, retomada, glossário, skills por tipo. |
| `team/papeis/` | Padrões por papel (`padrao.toml`), elenco padrão, **template de projeto** (`projeto_modelo.toml`) e blocos de SOUL por papel. |
| `team/projetos/` | **Registro de projetos** com dois exemplos completos: `projeto-a.toml` (local, sem PR) e `projeto-b.toml` (PR, R2, verificadores-folha). |
| `team/ferramentas/` | Renderizador de perfis (`render_papel.py`), onboarding de projeto, `oc_run.py` (OpenCode), retorno por cron, avisos entre sessões etc. |
| `skills/` | O conjunto de skills: regras da equipe, mapa do líder, `kanban-leader-cycle`, portão de especificação, `sdlc-review`, `opencode-executor`, revisor etc. |
| `docs/` | Diagrama, [tecnologias](docs/tecnologias.md), [OMH](docs/omh.md), [integrações](docs/integracoes.md), [novo projeto](docs/novo-projeto.md), [coordenador](docs/coordenador.md), [segurança](docs/seguranca.md), [modo autônomo](docs/modo-autonomo.md), [como auditamos e como saber se o time está melhorando](docs/melhoria.md). |
| `LICENSES/` | Textos das licenças de terceiros (ver [NOTICE.md](NOTICE.md)). |

## Início rápido

### A) Só a configuração do Hermes (sem as outras ferramentas)

```bash
# 1. Instale o Hermes (veja docs/tecnologias.md) e escolha um provedor: hermes model
# 2. Crie os perfis do seu primeiro projeto (evite --clone: ele copia o .env)
hermes profile create lider-meu-projeto
hermes profile create executor-meu-projeto
hermes profile create revisor-meu-projeto
# 3. Gere os arquivos a partir dos templates (troca <PROJECT>, <BOARD> etc.)
python hermes/render_examples.py            # edite a lista PROJECTS no topo
# 4. Copie config.yaml e SOUL.md de hermes/profiles/<perfil>/ para <HERMES_HOME>/profiles/<perfil>/
#    e troque os <PLACEHOLDERS> que sobraram (caminhos, idioma do usuário, modelos).
# 5. Crie o board do projeto e use-o em TODA chamada Kanban
hermes kanban boards create meu-projeto
```

Os templates já vêm com as confirmações ligadas (`approvals.mode: smart`; sessões `-q`, cron e Kanban sem ninguém para responder **recusam** o comando perigoso). Se um cartão parar numa recusa, o caminho certo é ajustar o cartão ou aprovar o passo à mão; só desligue confirmações depois de ler [docs/modo-autonomo.md](docs/modo-autonomo.md). Os templates usam
`provider: anthropic` para o modelo "forte" e `provider: openai-codex` para a outra família. Troque pelo que você tem: [hermes/providers.md](hermes/providers.md).

### B) Montagem completa (time de agentes por projeto)

1. Tudo de A.
2. Copie `team/` para a pasta do seu "núcleo" (um repositório Git só de texto) e aponte as variáveis de [team/ferramentas/caminhos.py](team/ferramentas/caminhos.py) (`ORCH_TEAM`, `ORCH_LAB`, `ORCH_PROJECTS`, `HERMES_HOME`).
3. Registre cada projeto como `team/projetos/<chave>.toml` (parta de `projeto-a.toml` ou `projeto-b.toml`; passo a passo em [docs/novo-projeto.md](docs/novo-projeto.md)).
4. Renderize os perfis: `python team/ferramentas/catalogo_por_papel.py --tudo --projeto <chave>` (ensaio), depois `--aplicar` (faz backup antes; `--desfazer <carimbo>` volta).
5. Instale as ferramentas que quiser: OMH, OpenCode, Orca, Obsidian, restic, CLIs de consultoria. Tudo em [docs/tecnologias.md](docs/tecnologias.md); o encaixe de cada uma em [docs/integracoes.md](docs/integracoes.md) e [docs/omh.md](docs/omh.md).
6. Abra a sessão do coordenador na pasta neutra (`hermes/infra-cwd/`) e as dos líderes com `team/ferramentas/abrir_perfil.cmd` (ou `.sh`).

O executor de código (`oc_run.py`) **recusa iniciar** sem um `opencode.json` com permissões explícitas de `edit`/`bash` num worktree em `.worktrees/`. Ele é um envelope de conveniência, **não um sandbox**. O `preparar_oc.py` que ele importa **não está incluído**: você fornece o seu; sem ele o `oc_run.py` recusa iniciar. As saídas brutas do `oc_run.py` (`events.jsonl`, `stderr.txt`, `run.diff`, pacotes de evidência) não são seguras para publicar.

## O que você precisa fornecer

- **Suas assinaturas ou chaves** (Anthropic/OpenAI/etc.). Nada disso está aqui; as chaves ficam no `.env` ou no armazenamento OAuth de cada perfil.
- **Seus caminhos:** `<HERMES_HOME>`, `<REPO_ROOT>` (este repositório), `<TEAM_REPO>` (o seu núcleo), `<PROJECTS_ROOT>`, `<VAULT_ROOT>`.
- **Seus projetos, repositórios e cofres Obsidian.**
- Contas de GitHub (para o fluxo de PR) e o login do `gh` do perfil revisor, se usar PR.

## O que NÃO está incluído

- Credenciais de qualquer tipo (`.env`, `auth.json`, tokens, chaves, senha do backup, perfis de navegador).
- Memórias dos agentes, bancos de sessão e Kanban (`state.db`, `kanban.db`), logs, histórico de conversas, estado do OMH e do Orca.
- **Patches locais do Hermes** que mantemos à parte, e o plugin local de rota por assinatura (`claude-subscription-directsdk-experimental`).
- Projetos privados, seus nomes, repositórios, portas e dados. Os exemplos `projeto-a`/`projeto-b` são inventados.
- O snapshot de reconstrução do PC (`reconstruir/`) e as skills ligadas a estudos internos.
- Alguns arquivos de referência privados citados nas skills; eles aparecem marcados como "não publicado".

Tudo foi limpo por regras automáticas e conferido com uma busca de padrões sensíveis antes da publicação.

## Avisos de leitura

- No texto das skills e das ferramentas aparece o perfil **`workshop`** (= o coordenador, aqui `coordinator`) e o board do coordenador (`infra` por padrão; troque com a variável `ORCH_INFRA_BOARD`). Renomeie o perfil `workshop` para o seu.
- Parte das skills e dos documentos do núcleo está em português; o que é voltado para agentes está em inglês (regra TR8 das regras da equipe).
- Nomes de modelos (`claude-opus-5-6`, `claude-sonnet-5-6`, `gpt-6.3-astra`...) são os da data do diagrama. Troque pelos seus. No nosso time hoje, coordenador, líderes e revisores rodam no Claude Opus 5.6 e os executores no Claude Sonnet 5.6; a outra família entra nos cartões de risco (R2). Os exemplos de `hermes/` trazem o revisor em outra família de propósito. As versões das ferramentas que o time roda (Hermes, OMH, OpenCode, Orca, CLIs) estão em [docs/tecnologias.md](docs/tecnologias.md#versões-de-referência).
- Os exemplos foram validados só com um ensaio do renderizador (sem aplicar) em uma cópia vazia do Hermes. Teste num perfil novo antes de usar no seu.
- Ids de cartões e de tarefas nos exemplos (`PROJ-123`, `t_xxxxxxxx`) são fictícios.

## Licença e créditos

MIT para o material próprio: [LICENSE](LICENSE). Material de terceiros mantém a licença e os créditos originais: [NOTICE.md](NOTICE.md) e a pasta [LICENSES/](LICENSES/).
