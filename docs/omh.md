# Como o OMH (Oh My Hermes) está ligado ao time

OMH é um plugin do Hermes (pacote `oh-my-hermes`, MIT; veja [tecnologias.md](tecnologias.md)). Aqui só o que o time usa de fato. O princípio, da regra da equipe TR3:
**nativo primeiro**: prefira `auto_load`, pins de cartão, plugins/hooks, `omh_recommend`, `omh_delegate_route` e cron sem agente a scripts e regras em prosa.

## 1. Habilitar e isolar

- O plugin `omh` está em `plugins.enabled` do config raiz e dos perfis de **líder** e **executor**. O **revisor** não carrega o plugin: recebe só cópias das skills de revisão (`skills/reviewer/`).
- Cada perfil tem o seu `omh_home` (`plugins.entries.omh.settings.omh_home`). Estado e **memória do OMH ficam por perfil** e nunca são compartilhados. A decisão do coordenador chega ao líder por cartão e por cofre, não por memória.
- Skills instaladas pelo OMH ficam em `<USER_HOME>/.omh/skills`; entram em cada perfil por `skills.external_dirs`. Instalar o perfil "full" põe ~150 skills no índice de **todo** request: instalamos só o que o mapa de skills usa.

## 2. `auto_load` por papel

| Papel | `skills.auto_load` |
|---|---|
| Coordenador | `regras-da-equipe`, `mapa-lider` |
| Líder | `regras-da-equipe`, `mapa-lider`, `kanban-leader-cycle` |
| Executor | `regras-da-equipe`, `before-you-code` (+ os 1 a 3 pins do cartão) |
| Revisor | `regras-da-equipe`, `before-you-code` |

`regras-da-equipe` carrega as regras da equipe e vence briefs, handoffs e memória. `mapa-lider` é o mapa **situação → skill** (também usado para decidir os pins dos cartões).

## 3. `omh_recommend`: só para pedido novo do responsável

O líder reescreve o pedido como **uma frase de tarefa em inglês** e chama `omh_recommend` para escolher o fluxo. Para **pins de cartão** usamos as linhas de fase do `mapa-lider`, não o `omh_recommend`: em 20 cartões rotulados o mapa recuperou 0,68 dos pins corretos contra 0,18 do `omh_recommend`. Não há linha `SKILLS-PLAN` nem recibos de skill: a skill é usada no trabalho, não anunciada.

## 4. `omh_delegate_route`: o modelo do subagente

`delegate_task` cria um filho curto dentro do turno. Por padrão o filho usa o modelo médio (`delegation.model`). Para mudar o modelo de **uma** chamada, o líder faz, no mesmo turno:

1. `omh_delegate_route(set, categoria)` (a categoria vem do catálogo `delegation.backends.model_map` do config do coordenador: `code`, `bounded`, `quick`, `deep`, `architect`, `other-family`);
2. `delegate_task(...)`;
3. `omh_delegate_route(clear)`.

Trabalho que precisa sobreviver ao turno, passa de ~20 min ou é aberto **não** vira filho: vira cartão Kanban. Veja a tabela "Cartão vs `delegate_task` vs DAG vs consultor" em [`team/nucleo/papeis.md`](../team/nucleo/papeis.md).

## 5. Skills OMH usadas por papel

| Papel | Skills OMH |
|---|---|
| Líder | `omh-plan`, `omh-decide`, `omh-web-research`, `omh-code-review` (para ler vereditos), `dag-ulw` (DAG grande), as da fase ativa do mapa |
| Executor | poucas, por cartão: `omh-backend`, `omh-frontend`, `omh-relational-db`, `omh-app-debugging`, `omh-visual-qa`, `omh-accessibility-audit` (verificador-folha) |
| Revisor | `omh-code-review`, `omh-verification-gate`, `omh-failure-signal-audit`, `omh-security-safety-review`, `omh-visual-qa`, `omh-accessibility-audit` (cópias em `skills/reviewer/`) |

O conjunto real por tipo de cartão está em [`team/nucleo/skills_por_tipo.json`](../team/nucleo/skills_por_tipo.json) (os "pins por tipo"). O elenco por projeto (`[[elenco.papel]]` do toml) liga prefixo de título, classe do papel e skills.

## 6. Outras peças do OMH que usamos

- **DAG (`dag-ulw`):** trabalho grande e sem estado compartilhado, dentro de uma sessão. Para trabalho de projeto, preferimos o Kanban.
- **`omh_memory`:** memória durável do OMH, por perfil. Pequena e curada; o conhecimento do projeto vai para o cofre.
- **HUD e status:** `omh_status` / `omh_hud` para inspecionar o runtime.

## 7. O que o OMH não faz aqui

Não despacha cartões (isso é o Kanban nativo), não substitui o contrato do cartão e não dá prova de execução: uma rota ou dica do OMH é contexto, não evidência.
