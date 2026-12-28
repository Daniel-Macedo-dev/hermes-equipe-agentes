# Como o OMH (Oh My Hermes) está ligado ao time

OMH é um plugin do Hermes (pacote `oh-my-hermes`, MIT; veja [tecnologias.md](tecnologias.md)). Aqui só o que o time usa de fato. O princípio, da regra da equipe TR3:
**nativo primeiro**: prefira `auto_load`, pins de cartão, plugins/hooks, `skills_list`, `omh_delegate_route` e cron sem agente a scripts e regras em prosa.

## 1. Habilitar e isolar

- O plugin `omh` está em `plugins.enabled` do config raiz e dos perfis de **coordenador**, **líder** e **executor**. O **revisor** não carrega o plugin: recebe só cópias das skills de revisão (`skills/reviewer/`).
- Cada perfil tem o seu `omh_home` (`plugins.entries.omh.settings.omh_home`). Estado e **memória do OMH ficam por perfil** e nunca são compartilhados. A decisão do coordenador chega ao líder por cartão e por cofre, não por memória.
- Skills instaladas pelo OMH ficam em `<USER_HOME>/.omh/skills`; entram em cada perfil por `skills.external_dirs`. Desde o OMH 7.0.0 as skills do OMH ficam fora do índice do prompt, de propósito (menos `omh-routing` e `omh-doctor`): continuam carregando pelo nome com `skill_view` e aparecem em `skills_list`.

## 2. `auto_load` por papel

| Papel | `skills.auto_load` |
|---|---|
| Coordenador | `regras-da-equipe`, `mapa-lider` |
| Líder | `regras-da-equipe`, `mapa-lider`, `kanban-leader-cycle` |
| Executor | `regras-da-equipe`, `before-you-code` (+ os 1 a 3 pins do cartão) |
| Revisor | `regras-da-equipe`, `before-you-code` |

`regras-da-equipe` carrega as regras da equipe e vence briefs, handoffs e memória. `mapa-lider` é o mapa **situação → skill** (também usado para decidir os pins dos cartões).

## 3. Escolha de skill: `mapa-lider`, com `skills_list` de reserva

O OMH 7.0.0 removeu a ferramenta `omh_recommend`. Num pedido novo do responsável, o líder reescreve o pedido como **uma frase de tarefa em inglês** e escolhe as skills pelas linhas do `mapa-lider`; se nenhuma linha servir, usa `skills_list`. Os **pins de cartão** vêm das linhas de fase do `mapa-lider`: em 20 cartões rotulados, quando a ferramenta ainda existia, o mapa recuperou 0,68 dos pins corretos contra 0,18 do `omh_recommend`. Não há linha `SKILLS-PLAN` nem recibos de skill: a skill é usada no trabalho, não anunciada.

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
- **HUD e status:** `omh_status` para inspecionar o runtime (no OMH 7.0.0 ele cobre a antiga `omh_hud`).

## 7. O que o OMH não faz aqui

Não despacha cartões (isso é o Kanban nativo), não substitui o contrato do cartão e não dá prova de execução: uma rota ou dica do OMH é contexto, não evidência.

## 8. Atualizar o OMH e as rotas de modelo

- **Cadeias de modelo (`omh model-chains`):** desde a 5.0.5 a categoria de revisão se divide em `review-deep` (outra família primeiro, esforço alto) e `review-wide` (uma terceira família, depois Claude); `review` continua valendo como apelido de `review-deep`. Se o seu `model-chains.json` citar `review`, o primeiro `omh update` (ou `omh model-chains`) o migra uma vez e guarda `model-chains.json.pre-review-split`. Um plugin anterior à 5.0.5 **recusa** o arquivo novo: atualize todos os perfis antes de qualquer migração e guarde esse backup para poder voltar. Cadeias explícitas que você escreveu não mudam quando o pacote tira um modelo das cadeias padrão; troque os nomes por conta própria.
- **OMH 6.0:** o projeto não declara quebra de compatibilidade, e nossos `config.yaml` e rotas ficaram iguais depois da atualização. Os comandos `/agents` e `/dag` são nomes novos para `/ulw-work` e `/dag-ulw`, que continuam valendo. O modo `/persistent background` cria tarefas no Kanban por conta própria: aqui fica sem uso, porque quem cria cartão é o líder. O gateway só carrega a versão nova depois de reiniciar; faça isso com nenhum cartão rodando e termine com um cartão de teste.
- **OMH 7.0.0 (quebra de compatibilidade):** saíram 12 ferramentas do plugin, entre elas `omh_recommend`, `omh_hud` e `omh_team` (o `omh_dag` assume o lugar do `omh_team`, mas não promete que o OMH rodou uma checagem antes de contar a parte como feita). `omh-design-quality-gate` e `omh-award-bar-score` viraram `omh-visual-qa`, e `omh-design-orchestration` virou `omh-frontend`: o nome antigo falha no `skill_view` e no pin de cartão. As skills do OMH saíram do índice do prompt (seção 1).
- **Workers Kanban (5.0.7):** as dicas de roteamento do OMH vêm do corpo da tarefa (`## Body`, com o título de reserva), nunca de metadados do board nem de comentários. Mais um motivo para o contrato do cartão escrever o objetivo no corpo.
- **Entrega de PR sem pessoa (5.0.5):** leitura de API GraphQL do GitHub (sem `mutation`) conta como leitura; abrir PR de fork contra um upstream nomeado e comentar num PR adotado exigem uma concessão que só a **pessoa** liga, no próprio terminal (veja a ajuda da política de capacidades do OMH). O padrão é **desligado**; bots não conseguem ligar.
- **Como instalar uma versão nova:** crie um venv novo (`venv-<versão>`) a partir do arquivo `.zip` da **tag** (não de uma URL de git, quando um hook bloqueia o git em comandos compostos), aponte o lançador do OMH para ele e rode `omh update` e `omh doctor` com `--hermes-home`/`--omh-home` explícitos, perfil por perfil, **os de apoio antes do coordenador**. Faça isso com o gateway ocioso e sem reiniciá-lo (`--no-restart-gateway`): as sessões abertas seguem com o plugin antigo até reabrir. Antes, copie as pastas `plugins/omh` de cada perfil, o lançador e `~/.omh/routing/*.json`; o venv antigo fica como retorno.
- **Confira o JSON, não só o código de saída:** um `update` pode terminar com erro quando falhou só um perfil de apoio. Scripts que leem a saída do `omh` devem usar `--json`: o texto para pessoas muda entre versões (a `--help` curta, por exemplo, a partir da 5.0.4).
- **Reverter só é limpo antes de outra ferramenta gravar os formatos novos** (`review-deep` no `model-chains.json`, `gemini_route` no `providers.json`). A volta restaura esses arquivos dos backups.
