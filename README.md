# Hermes: time de agentes por projeto

Este repositório é um manual, com os arquivos, para montar um time de agentes de IA que desenvolve software no [Hermes Agent](https://hermes-agent.nousresearch.com/docs). Você dá um objetivo; os agentes dividem o trabalho em tarefas, escrevem o código, revisam uns aos outros e registram o que fizeram. Você decide dinheiro, contas, publicação e prioridade.

A estrutura é a que usamos. Foi removido o que é privado, e [alguns scripts ficaram de fora](#antes-de-copiar).

**English:** [README.en.md](README.en.md)

**Neste README:** [em poucas palavras](#em-poucas-palavras) · [palavras](#palavras-que-aparecem) · [quando usar](#quando-usar-o-time-e-quando-não) · [quem faz o quê](#quem-faz-o-quê) · [como um cartão anda](#como-um-cartão-anda) · [segurança](#segurança-leia-antes-de-rodar) · [início rápido](#início-rápido) · [como sabemos se melhora](#como-sabemos-se-o-time-melhora) · [mapa](#mapa-do-repositório)

## Em poucas palavras

É como uma empresa pequena, só que os funcionários são IAs.

- **Você é o dono:** diz o que quer e decide dinheiro, contas e o que vai para o ar.
- **O coordenador é o gerente:** é com ele que você fala.
- **Cada projeto tem um líder,** que divide o trabalho em tarefas pequenas.
- **O executor** pega uma tarefa e escreve o código.
- **O revisor** confere. Se estiver ruim, devolve. Quem fez nunca aprova o próprio trabalho.

As tarefas ficam num quadro, parecido com o Trello. Cada tarefa abre uma IA nova, que faz só aquilo e fecha.

Em uma frase: uma IA planeja, outra faz, outra confere, e você decide.

## Palavras que aparecem

- **Kanban, board e cartão:** o quadro de tarefas do Hermes. Cada projeto tem um board; um **cartão** é uma tarefa, com objetivo, o que pode mudar e como saber que ficou pronta.
- **Perfil:** uma instalação separada dentro do Hermes, com configuração, instruções e memória próprias.
- **OpenCode:** um programa de terminal que escreve código com IA. O executor o conduz.
- **CI:** os testes automáticos que rodam no GitHub a cada mudança.
- **R1 e R2:** revisão comum (R1) e revisão de mudança de risco (R2), que pede uma segunda opinião de outra família de IA.
- **OMH:** Oh My Hermes, um plugin do Hermes com skills e ferramentas de fluxo de trabalho.
- **Orca:** programa opcional que organiza as abas de terminal e as cópias de trabalho.

## Quando usar o time e quando não

| Situação | Use |
|---|---|
| Dúvida, ajuste pequeno, tarefa única | **um agente direto**, numa conversa |
| Você ainda está descobrindo o que quer | **um agente direto**; leve ao time quando o objetivo estiver claro |
| Várias partes independentes, que podem andar juntas | **o time** |
| Trabalho de dias, que precisa de revisão, memória e registro | **o time** |

Todo cartão paga um preço fixo: ler, preparar, testar, revisar. Numa tarefa pequena e única, esse preço não compensa. Esta tabela é a nossa prática, não o resultado de um estudo.

## Quem faz o quê

| Papel | O que faz | Modelo que usamos (30/12/2026) |
|---|---|---|
| **Responsável** (você) | Decide dinheiro, contas, publicação e prioridade. Pode falar com o coordenador ou direto com um líder. | pessoa |
| **Coordenador** (um só) | Cuida do que é comum a todos: perfis, boards, regras. Passa o objetivo aos líderes. | Claude Opus 5.6 |
| **Líder** (um por projeto) | Planeja, cria os cartões e resolve as exceções. | Claude Opus 5.6 |
| **Executor** (um por cartão) | Conduz o OpenCode, testa e entrega o commit. Nunca mexe na branch principal. | Claude Sonnet 5.6 |
| **Revisor** (um por cartão) | Aprova ou devolve. Não edita o código. | Claude Opus 5.6 |
| **Segunda revisão** (só R2) | Outra opinião sobre o mesmo commit. | outra família: Gemini (Antigravity CLI) ou GPT (Codex CLI) |

Cada projeto tem o próprio conjunto de perfis, board, memória e cofre de notas no Obsidian. O estado fica no board, no Git e no cofre, não no histórico de conversa: uma sessão nova continua de onde a outra parou.

## Como um cartão anda

![Visão geral: você conversa com o coordenador, que passa o objetivo ao líder de cada projeto. O líder cria cartões no board Kanban. Cada cartão tem um executor, que usa o OpenCode para escrever o código, e um revisor em sessão nova. Cartões de risco passam também por outra família de IA. O pull request é juntado após a aprovação e o CI.](docs/visao-geral.png)

![Caminho de um cartão: o cartão tem o aceite escrito, a execução testa e prova cada linha, a revisão é feita por outro perfil em sessão nova e o merge espera o CI. Mudança de risco passa por outra família de modelo no mesmo commit. Um achado sério devolve o mesmo cartão.](docs/caminho-do-cartao.png)

1. O **líder** corta o objetivo em cartões pequenos, que não dependem um do outro. A meta é cerca de 100 linhas de produto por cartão; quem escreve para em 200.
2. Cada cartão ganha um **executor** e uma cópia de trabalho só dele (um *git worktree*). O **OpenCode** escreve o código; o executor testa, faz o commit e pede revisão. Cada linha do aceite precisa de uma prova, mas um teste novo só fica se pegar uma falha que o executor saiba nomear. Dinheiro, datas, permissões, dados salvos e migrações sempre mantêm os seus testes.
3. O **revisor** abre uma sessão nova e confere aquele commit exato. Só um achado sério devolve o cartão. Depois da segunda devolução não há uma terceira rodada completa: o líder junta a parte boa e põe o resto num cartão pequeno, ou divide o cartão.
4. Se a mudança é de risco (login, dados, dinheiro, CI: **R2**), outra família de IA também lê o mesmo commit. A opinião dela é um conselho: o nosso revisor confere cada achado, e só o que ele confirma como sério devolve o cartão. Em projeto que lida com dinheiro real, a outra família precisa aprovar. Se as duas outras famílias que usamos estiverem sem cota, essa revisão fica para depois do merge, menos em projeto que lida com dinheiro real.
5. Com a aprovação e o CI verde, o pull request é juntado: por *auto-merge* onde o repositório permite; onde não permite, o revisor junta depois de ver o CI verde. Em projeto sem PR, o líder integra.

**Quem abre o pull request** é uma opção de cada projeto. Por padrão, o revisor envia o branch e abre o PR, como primeiro passo da revisão. **Em teste** em dois projetos desde 29/12/2026: o executor envia o branch do próprio cartão, abre o pull request, lê o resultado do CI (espera no máximo 25 minutos por rodada) e só então pede revisão. Nos dois casos, quem ativa o merge é o revisor.

Os cartões andam **em paralelo**. O limite é um ajuste, não uma regra: hoje (30/12/2026) o nosso é 10 por board e 10 no computador inteiro. Só em 29/12 o limite por board variou entre 6 e 10, conforme a memória livre do PC e a cota da assinatura. Comece com menos. A revisão de um começa assim que ele termina, sem esperar os outros. Exemplo com linha do tempo: [Paralelismo](docs/modelo-da-equipe.md#paralelismo-como-o-time-trabalha-ao-mesmo-tempo).

**Você não aprova cartão por cartão.** Você autoriza um objetivo inteiro, com limites. O time decide o resto e anota cada decisão com o motivo e o jeito de desfazer. Nos arquivos daqui, um comando perigoso sem ninguém para confirmar é recusado, e o cartão para com o motivo. O nosso time roda com menos confirmações, uma escolha com riscos: [modo autônomo](docs/modo-autonomo.md).

Mais detalhes: [o modelo da equipe](docs/modelo-da-equipe.md).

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

**Leia antes:** este repositório não entrega um time pronto para rodar. O executor só escreve código pelo `oc_run.py`, e esse script precisa de um `preparar_oc.py` que **não publicamos**: você escreve o seu. Também não seguimos estes passos num Hermes limpo.

**Você precisa de:** uma assinatura ou chave de um provedor de IA, um repositório Git, o OpenCode e, para o fluxo de PR, uma conta no GitHub com o `gh` conectado no perfil revisor. Chaves ficam no `.env` ou no login de cada perfil, nunca nos arquivos do time.

### A) Os perfis no Hermes

Os templates usam `anthropic` para o modelo forte e `openai-codex` no revisor, de propósito: assim quem revisa é de outra família. No nosso time o revisor é Claude, e a outra família entra nos cartões R2. Troque pelo que você tem: [hermes/providers.md](hermes/providers.md).

Os templates de líder e executor e o exemplo de coordenador ligam o OMH e leem `<USER_HOME>/.omh/skills`. Instale o OMH ([docs/tecnologias.md](docs/tecnologias.md)) ou tire essas linhas.

```bash
# 1. Instale o Hermes (docs/tecnologias.md) e escolha um provedor
hermes model
# 2. Crie o coordenador e os perfis do primeiro projeto (evite --clone: ele copia o .env)
hermes profile create coordinator
hermes profile create lider-meu-projeto
hermes profile create executor-meu-projeto
hermes profile create revisor-meu-projeto
# 3. Gere os arquivos (edite antes a lista PROJECTS no topo do script)
python hermes/render_examples.py
# 4. Copie config.yaml e SOUL.md de hermes/profiles/<perfil>/ para <HERMES_HOME>/profiles/<perfil>/
#    (os do coordenador já vêm prontos) e troque os <PLACEHOLDERS> que sobrarem
# 5. Confira o provedor e o login de cada perfil (repita para os quatro)
hermes -p lider-meu-projeto model
# 6. Leve para o seu config.yaml raiz o que quiser de hermes/root/config.yaml.
#    Se copiar kanban.dispatch_profiles, ponha os nomes dos SEUS perfis: cartão de perfil fora da lista não roda
# 7. Crie o board e informe --board em toda chamada Kanban
hermes kanban boards create meu-projeto
# 8. Ligue o gateway: é dentro dele que roda o despachador dos cartões
hermes gateway run
```

### B) O que falta para o time completo

A parte A cria os perfis. Os `SOUL.md` e as skills apontam para a pasta `team/` (`<TEAM_REPO>`), então faça também:

1. Copie `team/` para um repositório Git seu e ajuste as variáveis de [caminhos.py](team/ferramentas/caminhos.py): `ORCH_TEAM`, `ORCH_LAB`, `ORCH_PROJECTS` e `HERMES_HOME`.
2. Escreva o seu `preparar_oc.py` em `team/ferramentas/`. O `oc_run.py` também importa `encerrar_processos.py`, não incluído, para limpar processos no fim: pela leitura do código, no Windows a falta vira um aviso no recibo; no Linux e no macOS a rodada quebra no fim.
3. Registre o projeto em `team/projetos/<chave>.toml`, a partir de um dos dois exemplos. Passo a passo: [docs/novo-projeto.md](docs/novo-projeto.md).
4. Gere os perfis: `python team/ferramentas/catalogo_por_papel.py --tudo --projeto <chave>` só ensaia; com `--aplicar`, grava e faz backup antes. `--tudo --desfazer <carimbo>` volta.
5. Instale as outras ferramentas que quiser: [o que cada uma faz](docs/tecnologias.md) e [como se encaixam](docs/integracoes.md).
6. Abra o coordenador na pasta `hermes/infra-cwd/` e cada líder com `team/ferramentas/abrir_perfil.cmd` (ou `.sh`). Dê o primeiro objetivo ao coordenador e comece por um cartão pequeno.

O `oc_run.py` só inicia com um `opencode.json` que diga o que pode editar e executar, num worktree em `.worktrees/`.

## Como sabemos se o time melhora

![Ciclo de uma mudança: medir, escolher uma só, anotar antes o número esperado e o limite, rodar, ler no número prometido e decidir se fica, desfaz ou segue em aberto.](docs/ciclo-de-mudanca.png)

Mudamos uma regra por vez, com o resultado esperado escrito antes. O que não ajuda sai.

**O que muda com o tamanho do cartão**, nos nossos números (dois projetos, 23 a 27/12/2026). A tabela compara cartões pequenos com grandes, não o antes com o depois:

| Linhas de produto mudadas (sem testes) | Aprovados na primeira revisão | Tempo de agente por cartão (mediana) | Tempo de agente por 100 linhas |
|---|---|---|---|
| até 300 | 67 de 79 | 34 min | 43 min |
| mais de 300 | 13 de 43 | 85 min | 10 min |

O cartão pequeno passa mais vezes, mas cada linha sai mais cara. **Isto não mostra ganho no tempo total**, e parte da diferença é trabalho mais fácil. Uma comparação com páginas parecidas, não as mesmas, está pela metade (29/12/2026): vai dar um indício, não uma prova. Ainda sem resultado.

**Por que a meta agora é 100 linhas:** num projeto, de 04 a 29/12/2026, 127 de 147 cartões com menos de 100 linhas passaram na primeira revisão, contra 38 de 66 entre 100 e 300 e 20 de 99 acima disso. É uma meta, não um ganho provado: o nosso teste de cartões de 100 linhas em outro projeto parou em 5 de 9 aprovados na primeira, e a marca era 7 de 10. [Todos os testes e os resultados](docs/melhoria.md#o-que-testamos-de-28-a-30122026).

O método, os limites e uma lista para copiar: [como auditamos](docs/melhoria.md).

## Mapa do repositório

| Quero... | Vá para |
|---|---|
| entender papéis, cartões e revisão | [docs/modelo-da-equipe.md](docs/modelo-da-equipe.md) e as regras em [team/nucleo/](team/nucleo/) |
| configurar um perfil | [hermes/templates/](hermes/templates/) (templates), [hermes/profiles/](hermes/profiles/) (exemplos prontos), `hermes/root/` (config raiz) |
| registrar um projeto | [docs/novo-projeto.md](docs/novo-projeto.md), [team/projetos/](team/projetos/), [projeto_modelo.toml](team/papeis/projeto_modelo.toml) |
| ver as regras e as skills dos agentes | [skills/](skills/README.md), a começar por [regras-da-equipe](skills/devops/regras-da-equipe/SKILL.md) |
| operar como coordenador | [docs/coordenador.md](docs/coordenador.md) |
| atualizar as ferramentas sem quebrar o time | [janela de atualização](docs/coordenador.md#9-janela-de-atualização-de-ferramentas) e [versões de referência](docs/tecnologias.md#versões-de-referência) |
| saber o que cada tecnologia faz | [docs/tecnologias.md](docs/tecnologias.md), [docs/omh.md](docs/omh.md), [docs/integracoes.md](docs/integracoes.md) |
| ver os scripts do time | [team/ferramentas/](team/ferramentas/), explicados em [docs/novo-projeto.md](docs/novo-projeto.md#ferramentas-de-teamferramentas) |
| ver o diagrama com todos os detalhes (em inglês) | [PNG](docs/arquitetura.png) · [SVG](docs/arquitetura.svg) · [draw.io](docs/arquitetura.drawio) |

As figuras deste README também estão em SVG e draw.io, na pasta `docs/`.

## Antes de copiar

- **Não está incluído:** credenciais, memórias, bancos de sessão e Kanban, logs, os nossos patches locais do Hermes, o plugin local de rota por assinatura, os projetos privados e vários arquivos citados nas skills e nas regras. Nem todos estão marcados como "não publicado". Entre os scripts que faltam: `preparar_oc.py`, `encerrar_processos.py`, `pre_revisao.py` e `portoes.py`. Onde uma regra manda rodar um deles, escreva o seu ou tire o passo.
- **Nomes para trocar:** o perfil `workshop` nos textos é o coordenador (`coordinator` nos exemplos). O board dele é `infra`; mude com `ORCH_INFRA_BOARD`. `projeto-a`, `projeto-b` e os ids de cartão são inventados.
- **Modelos de IA:** os nomes são os que usamos na data acima. Troque pelos seus.
- **Idioma:** o que os agentes leem está quase todo em inglês; parte das skills e das regras está em português.
- **Testado até onde:** os exemplos passaram só por um ensaio do gerador numa cópia vazia do Hermes. Teste num perfil novo antes.

## Licença e créditos

MIT para o material próprio: [LICENSE](LICENSE). Material de terceiros mantém a licença e os créditos originais: [NOTICE.md](NOTICE.md) e [LICENSES/](LICENSES/).
