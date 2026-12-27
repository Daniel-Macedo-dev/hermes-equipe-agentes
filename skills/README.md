# Skills

Este é o conjunto de skills **nossas** que o time executa, com os nomes de projetos removidos. Todas entram nos perfis por `skills.external_dirs`
(uma skill, um lugar: uma cópia local no perfil sobrepõe a da pasta compartilhada e o Hermes recusa um nome repetido entre pastas).

| Skill | Pasta | Quem usa | Para quê |
|---|---|---|---|
| `regras-da-equipe` | `devops/` | todos (auto_load) | Regras da equipe TR1 a TR12, cada uma com o motivo (skills pelo mapa, o que é só do responsável, nativo primeiro, juiz visual, troca de sessão ~250k, idioma, aprova → integra, objetivo GO, commits pequenos por PR, interface pronta por padrão). |
| `mapa-lider` | `devops/` | coordenador, líder (auto_load) | Mapa situação → skill e regras de pins por cartão. |
| `kanban-leader-cycle` | `devops/` | líder (auto_load) | O ciclo do líder no board: acordar, criar cartões, revisar, integrar, pausas, triagem, objetivo GO. Com `references/`. |
| `portao-especificacao` | `devops/` | líder | Portão de especificação antes de abrir cartões (design doc, matriz de cobertura, revisores de plano). Inclui material de terceiros (veja `NOTICE.md`). |
| `sdlc-review` | `devops/` | revisor | Revisão independente de handoffs do Kanban (terceiros, MIT). |
| `opencode-executor` | `autonomous-ai-agents/` | executor | Contrato de uso do OpenCode dentro do cartão. |
| `orca-cli` | raiz | coordenador, líder | Comandos do Orca (abas, worktrees, navegador). |
| `before-you-code` | `software-development/` | executor, revisor (auto_load) | Escopo e seis checagens antes de mexer em código (terceiros, MIT). |
| `design-doc`, `grill-me` | `shared/` | líder | Planejar antes de abrir cartões; entrevista até fechar um plano (a segunda adaptada de terceiros, MIT). |
| `omh-*` (6 skills) | `reviewer/` | revisor | Cópias das skills de revisão do OMH (veja `reviewer/README.md`). |

## Skills que o mapa cita e que NÃO estão aqui

Vêm do **OMH** (`omh-plan`, `omh-decide`, `omh-backend`, `omh-frontend`, `omh-web-research`, `ulw-*`...), do próprio **Hermes** (`test-driven-development`,
`systematic-debugging`, `requesting-code-review`, `github`, `dogfood`...) ou de catálogos públicos (`design-md`, `claude-design`, `make-interfaces-feel-better`...).
Instale-as pela fonte original. O renderizador avisa (`ERRO ... skill não carrega no perfil`) quando um elenco pede uma skill que não está visível.

Também não publicamos: `skill-scouting` (triagem de posts e repositórios, ligada a estudos internos) e `replica-diff` (fluxo de réplica de um site privado).

## Pins por tipo de cartão

`team/nucleo/skills_por_tipo.json` guarda, por tipo de cartão, o texto de skills que vai ao código (`team/nucleo/extratos/`, não publicado aqui) e a lista `cobre`.
Em tela web, o programa que escreve o código recebe três skills prontas, inteiras, com pequenos acréscimos locais, e não um resumo nosso: um resumo único da casa pode dar a mesma cara a todos os projetos. O efeito dessa escolha ainda não foi medido. Fontes:

- [`make-interfaces-feel-better`](https://github.com/jakubkrehel/make-interfaces-feel-better) (Jakub Krehel, MIT)
- [`frontend-design`](https://github.com/anthropics/skills/tree/main/skills/frontend-design) (Anthropic, Apache-2.0)
- [`senior-frontend`](https://github.com/davila7/claude-code-templates/tree/main/cli-tool/components/skills/development/senior-frontend) (claude-code-templates, MIT), que adaptamos

Em código, o `test-driven-development` também vai inteiro, como exceção ao limite de tamanho por skill: é a skill que vem com o
[Hermes Agent](https://github.com/NousResearch/hermes-agent/tree/main/skills/software-development/test-driven-development) (adaptada de `obra/superpowers`, MIT),
seguida de regras curtas da equipe, que valem sobre o texto dela:

- guardar a saída do teste vermelho (comando, saída e a asserção que falhou) para o relatório de entrega;
- depois do verde, rodar a suíte inteira do pacote, sem falha nem aviso novo;
- a asserção traz a regra ou o número do cartão, nunca o que o código faz hoje;
- corrigir a classe do erro, não só o caso: testar também a variação antes de mexer no código;
- não enfraquecer, pular nem afrouxar teste existente para passar;
- fixtures não dependem do checkout (fim de linha, caminho absoluto, relógio ou rede);
- na execução não há a quem perguntar nem `delegate_task`, não se faz commit, e em conflito vale o cartão.

O efeito dessa mudança também não foi medido.

Regra aprendida em medição: **2 a 3 pins** rendem mais que 4 ou mais. Cartões de código fixam `test-driven-development`; o revisor carrega `omh-visual-qa` e `omh-accessibility-audit` quando há tela.
