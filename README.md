# Hermes: time de agentes por projeto

Este repositório é um manual, com os arquivos prontos, para montar um time de agentes de IA que desenvolve software no [Hermes Agent](https://hermes-agent.nousresearch.com/docs). Você dá um objetivo; os agentes dividem o trabalho em tarefas, escrevem o código, revisam uns aos outros e registram o que fizeram. Você decide dinheiro, contas, publicação e prioridade.

A estrutura é a que usamos. Só foi removido o que é privado.

**English:** [README.en.md](README.en.md)

![Visão geral: você conversa com o coordenador, que passa o objetivo ao líder de cada projeto. O líder cria cartões no board Kanban. Cada cartão tem um executor, que usa o OpenCode para escrever o código, e um revisor em sessão nova. Cartões de risco passam também por outra família de IA. O GitHub junta o pull request após a aprovação e o CI.](docs/visao-geral.png)

**Neste README:** [como um cartão anda](#como-um-cartão-anda) · [quem faz o quê](#quem-faz-o-quê) · [quando usar](#quando-usar-o-time-e-quando-não) · [segurança](#segurança-leia-antes-de-rodar) · [início rápido](#início-rápido) · [como sabemos se melhora](#como-sabemos-se-o-time-melhora) · [mapa](#mapa-do-repositório)

## Como um cartão anda

Um **cartão** é uma tarefa no board Kanban, com objetivo, o que pode mudar e como saber que ficou pronta.

![Caminho de um cartão: o cartão tem o aceite escrito, a execução testa e prova cada linha, a revisão é feita por outro perfil em sessão nova e o merge espera o CI. Mudança de risco passa por outra família de modelo no mesmo commit. Um achado sério devolve o mesmo cartão.](docs/caminho-do-cartao.png)

1. O **líder** corta o objetivo em cartões que não dependem um do outro.
2. Cada cartão ganha um **executor** e uma cópia de trabalho só dele (um *git worktree*). O **OpenCode** escreve o código; o executor testa, faz o commit e pede revisão.
3. O **revisor** abre uma sessão nova e confere aquele commit exato. Só um achado sério devolve o cartão.
4. Se a mudança é de risco (login, dados, dinheiro, CI; chamamos de **R2**), outra família de IA também revisa o mesmo commit. Se as duas outras famílias que usamos estiverem sem cota, essa revisão fica para depois do merge, menos em projeto que lida com dinheiro real.
5. Com a aprovação e o CI verde, o GitHub junta o pull request sozinho. Em projeto sem PR, o líder integra.

Os cartões andam **em paralelo**: até 6 por board e 10 no computador inteiro. A revisão de um começa assim que ele termina, sem esperar os outros. Exemplo com linha do tempo: [Paralelismo](docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo).

## Quem faz o quê

| Papel | O que faz | Modelo que usamos (27/12/2026) |
|---|---|---|
| **Responsável** (você) | Decide dinheiro, contas, publicação e prioridade. Pode falar com o coordenador ou direto com um líder. | pessoa |
| **Coordenador** (um só) | Cuida do que é comum a todos: perfis, boards, regras. Passa o objetivo aos líderes. | Claude Opus 5.6 |
| **Líder** (um por projeto) | Planeja, cria os cartões e resolve as exceções. | Claude Opus 5.6 |
| **Executor** (um por cartão) | Conduz o OpenCode, testa e entrega o commit. Não faz push. | Claude Sonnet 5.6 |
| **Revisor** (um por cartão) | Aprova ou devolve. Não edita o código. | Claude Opus 5.6 |
| **Segunda revisão** (só R2) | Outra opinião sobre o mesmo commit. | outra família: Gemini (Antigravity CLI) ou GPT (Codex CLI) |

Cada projeto tem o próprio conjunto de perfis, board, memória e cofre de notas no Obsidian. O estado fica no board, no Git e no cofre, não no histórico de conversa: uma sessão nova continua de onde a outra parou.

**Você não aprova cartão por cartão.** Você autoriza um objetivo inteiro, com limites. O time decide o resto e anota cada decisão com o motivo e o jeito de desfazer. Nos arquivos daqui, um comando perigoso sem ninguém para confirmar é recusado, e o cartão para com o motivo. O nosso time roda com menos confirmações, uma escolha com riscos: [modo autônomo](docs/modo-autonomo.md).

Mais detalhes: [o modelo da equipe](docs/modelo-da-equipe.md).

## Quando usar o time e quando não

| Situação | Use |
|---|---|
| Dúvida, ajuste pequeno, tarefa única | **um agente direto**, numa conversa |
| Você ainda está descobrindo o que quer | **um agente direto**; leve ao time quando o objetivo estiver claro |
| Várias partes independentes, que podem andar juntas | **o time** |
| Trabalho de dias, que precisa de revisão, memória e registro | **o time** |

Todo cartão paga um preço fixo: ler, preparar, testar, revisar. Numa tarefa pequena e única, esse preço não compensa. Esta tabela é a nossa prática, não o resultado de um estudo.

## Segurança: leia antes de rodar

> **Agentes com terminal podem apagar e alterar arquivos do seu computador.** Rode num usuário do sistema ou contêiner sem acesso ao que importa.
>
> - As confirmações vêm **ligadas** (`approvals.mode: smart` ou `manual`), e os arquivos de instrução, protegidos. Sem ninguém para responder, o comando perigoso é **recusado**.
> - As listas de comandos negados (`deny`) comparam texto. **Não impedem** o mesmo efeito por script ou pelas ferramentas de arquivo.
> - O revisor é somente leitura **por instrução, não por sandbox**. O `oc_run.py`, que roda o OpenCode, também **não é um sandbox**.
> - Nos consultores externos (por exemplo, `agy --settings`), o `deny` bloqueia escrita e execução, **não a leitura**. Use um arquivo de settings verificado e uma pasta isolada, só com o material aprovado ([como](docs/coordenador.md)).
>
> O que é barreira de verdade: [docs/seguranca.md](docs/seguranca.md). Antes de desligar qualquer confirmação, leia [docs/modo-autonomo.md](docs/modo-autonomo.md).

> **Nunca publique evidências.** Recibos, transcrições, capturas de tela, saídas do `oc_run.py` e bancos de sessão ou Kanban podem conter caminhos, nomes, tokens e dados de clientes. O `.gitignore` daqui já os exclui. Mantenha-o no seu repositório e revise cada arquivo antes de um `git add`.

## Início rápido

**Você precisa de:** uma assinatura ou chave de um provedor de IA, um repositório Git e, para o fluxo de PR, uma conta no GitHub com o `gh` conectado no perfil revisor. Chaves ficam no `.env` ou no login de cada perfil, nunca nos arquivos do time.

### A) Só o Hermes

```bash
# 1. Instale o Hermes (docs/tecnologias.md) e escolha um provedor
hermes model
# 2. Crie os perfis do primeiro projeto (evite --clone: ele copia o .env)
hermes profile create lider-meu-projeto
hermes profile create executor-meu-projeto
hermes profile create revisor-meu-projeto
# 3. Gere os arquivos (edite antes a lista PROJECTS no topo do script)
python hermes/render_examples.py
# 4. Copie config.yaml e SOUL.md de hermes/profiles/<perfil>/ para <HERMES_HOME>/profiles/<perfil>/
#    e troque os <PLACEHOLDERS> que sobrarem (caminhos, idioma, modelos)
# 5. Crie o board e informe --board em toda chamada Kanban
hermes kanban boards create meu-projeto
```

Os modelos de arquivo usam `anthropic` para o modelo forte e `openai-codex` no revisor, de propósito: assim quem revisa é de outra família. No nosso time o revisor é Claude, e a outra família entra nos cartões R2. Troque pelo que você tem: [hermes/providers.md](hermes/providers.md).

### B) Time completo

1. Faça a parte A.
2. Copie `team/` para um repositório Git seu e ajuste as variáveis de [caminhos.py](team/ferramentas/caminhos.py): `ORCH_TEAM`, `ORCH_LAB`, `ORCH_PROJECTS` e `HERMES_HOME`.
3. Registre o projeto em `team/projetos/<chave>.toml`, a partir de um dos dois exemplos. Passo a passo: [docs/novo-projeto.md](docs/novo-projeto.md).
4. Gere os perfis: `python team/ferramentas/catalogo_por_papel.py --tudo --projeto <chave>` só ensaia; com `--aplicar`, grava e faz backup antes. `--desfazer <carimbo>` volta.
5. Instale as ferramentas que quiser: [o que cada uma faz](docs/tecnologias.md) e [como se encaixam](docs/integracoes.md).
6. Abra o coordenador na pasta `hermes/infra-cwd/` e cada líder com `team/ferramentas/abrir_perfil.cmd` (ou `.sh`). Dê o primeiro objetivo ao coordenador e comece por um cartão pequeno.

O `oc_run.py` só inicia com um `opencode.json` que diga o que pode editar e executar, num worktree em `.worktrees/`. Ele importa o `preparar_oc.py`, que **não está incluído**: você fornece o seu.

## Como sabemos se o time melhora

![Ciclo de uma mudança: medir, escolher uma só, anotar antes o número esperado e o limite, rodar, ler no número prometido e decidir se fica, desfaz ou segue em aberto.](docs/ciclo-de-mudanca.png)

Mudamos uma regra por vez, com o resultado esperado escrito antes. O que não ajuda sai.

**Um exemplo com os nossos números** (dois projetos, 23 a 27/12/2026):

| Linhas de produto mudadas (sem testes) | Aprovados na primeira revisão | Tempo de agente por cartão (mediana) | Tempo de agente por 100 linhas |
|---|---|---|---|
| até 300 | 67 de 79 | 34 min | 43 min |
| mais de 300 | 13 de 43 | 85 min | 10 min |

O cartão pequeno passa mais vezes, mas cada linha sai mais cara. **Isto não mostra ganho no tempo total**, e parte da diferença é trabalho mais fácil. Uma comparação controlada está rodando, ainda sem resultado.

O método, os limites e uma lista para copiar: [como auditamos](docs/melhoria.md).

## Mapa do repositório

| Quero... | Vá para |
|---|---|
| entender papéis, cartões e revisão | [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md) e as regras em [team/nucleo/](team/nucleo/) |
| configurar um perfil | [hermes/templates/](hermes/templates/) (modelos), [hermes/profiles/](hermes/profiles/) (exemplos prontos), `hermes/root/` (config raiz) |
| registrar um projeto | [docs/novo-projeto.md](docs/novo-projeto.md), [team/projetos/](team/projetos/), [projeto_modelo.toml](team/papeis/projeto_modelo.toml) |
| ver as regras e as skills dos agentes | [skills/](skills/README.md), a começar por [regras-da-equipe](skills/devops/regras-da-equipe/SKILL.md) |
| operar como coordenador | [docs/coordenador.md](docs/coordenador.md) |
| atualizar as ferramentas sem quebrar o time | [janela de atualização](docs/coordenador.md#9-janela-de-atualização-de-ferramentas) e [versões de referência](docs/tecnologias.md#versões-de-referência) |
| saber o que cada tecnologia faz | [docs/tecnologias.md](docs/tecnologias.md), [docs/omh.md](docs/omh.md), [docs/integracoes.md](docs/integracoes.md) |
| ver os scripts do time | [team/ferramentas/](team/ferramentas/), explicados em [docs/novo-projeto.md](docs/novo-projeto.md#ferramentas-de-teamferramentas) |
| ver o diagrama com todos os detalhes (em inglês) | [PNG](docs/arquitetura.png) · [SVG](docs/arquitetura.svg) · [draw.io](docs/arquitetura.drawio) |

As figuras deste README também estão em SVG e draw.io, na pasta `docs/`.

## Antes de copiar

- **Não está incluído:** credenciais, memórias, bancos de sessão e Kanban, logs, os nossos patches locais do Hermes, o plugin local de rota por assinatura, os projetos privados e alguns arquivos citados nas skills (marcados como "não publicado").
- **Nomes para trocar:** o perfil `workshop` nos textos é o coordenador (`coordinator` nos exemplos). O board dele é `infra`; mude com `ORCH_INFRA_BOARD`. `projeto-a`, `projeto-b` e os ids de cartão são inventados.
- **Modelos:** os nomes são os que usamos na data acima. Troque pelos seus.
- **Idioma:** o que os agentes leem está quase todo em inglês; parte das skills e das regras está em português.
- **Testado até onde:** os exemplos passaram só por um ensaio do gerador numa cópia vazia do Hermes. Teste num perfil novo antes.

## Licença e créditos

MIT para o material próprio: [LICENSE](LICENSE). Material de terceiros mantém a licença e os créditos originais: [NOTICE.md](NOTICE.md) e [LICENSES/](LICENSES/).
