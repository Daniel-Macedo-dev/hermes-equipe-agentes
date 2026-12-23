# Como operar como coordenador

Guia curto, sem domínio de produto, para quem opera o perfil **coordenador** (`coordinator`) de um time de agentes Hermes. É um resumo das lições gerais; as regras completas estão em [`team/nucleo/`](../team/nucleo/) e em `skills/` (`regras-da-equipe`, `kanban-leader-cycle`).

O coordenador cuida do que é compartilhado: núcleo (`team/`), configuração raiz, gateway, criação de perfis e boards, prioridades entre projetos. Ele **não** escreve no checkout de um produto e **não** despacha cartão à mão.

## 1. Sessões

- **Trocar só a conversa:** use `/new` na janela atual. A exceção é quando a própria sessão mudou `config.yaml` ou `SOUL.md`: o `/new` mantém a configuração já carregada no processo, então saia (`/exit`) e abra de novo pelo lançador.
- **Troca de sessão por tamanho:** em um ponto seguro (sem edição pela metade, sem subagente rodando, fila vazia), escreva o bloco `RETOMAR` no arquivo de pendências, registre a nova sessão no manifesto `abas.json` e avise o coordenador/líder pela ferramenta `avisar_*`. Quem assume roda o `religar_inscricoes.py` antes de agir.
- **Troca da própria sessão por script:** a sessão não consegue se trocar sozinha no meio do turno. Dispare um script avulso e destacado (no Windows, por `Start-Process` do PowerShell; um `start` do `cmd` chamado a partir do bash falha com caminho entre aspas) que (1) espera a aba ficar ociosa, (2) envia `/new`, (3) confirma que existe uma sessão mais nova no banco antes de (4) enviar a nota de retomada. Releia o handle do terminal da aba (`orca terminal list --json`) antes: os handles mudam depois de reinícios. Avise a pessoa para **não** digitar `/new` por conta própria (abrem-se duas sessões) e mate um lançador antigo antes de repetir.
- **MCP é hospedado no gateway:** depois de mudar a autenticação de um servidor MCP, ou depois de um reinício do PC para um servidor `lazy: true` cujo aplicativo só abre depois, alterne `mcp_servers.<nome>.enabled` para `false` e de volta para `true`. Reiniciar o processo, `/new` e `/reload mcp` **não** registram as ferramentas de novo. Confira nos logs do gateway a linha com o número de ferramentas registradas.
- **O estado vem de fontes duráveis** (estado do projeto, Kanban, Git), não do histórico de conversas. Não use a busca em sessões antigas como fonte de estado.
- **Nunca copie** credenciais, homes ou históricos entre perfis. Perfis novos nascem sem `--clone`.

## 2. Um escritor por checkout

- Cada checkout tem **um** escritor (o líder do projeto) e cada configuração compartilhada tem **um** dono de despacho. Consultores, executores e subagentes trabalham em worktrees próprios e entregam por cartão ou patch.
- Worktree não é sandbox: ele só separa o histórico. Para uma barreira de verdade, veja [seguranca.md](seguranca.md).
- Quando uma mudança de configuração toca o perfil de outra pessoa, o coordenador a aplica ele mesmo: não peça a um agente que edite `SOUL.md`/`AGENTS.md` de outro (com a proteção ligada, o Hermes recusa ou espera uma pessoa).

## 3. Contrato do cartão

Um cartão tem: objetivo numa frase, escopo (o que entra e o que fica fora), critério de pronto com o **comando de teste**, ids/SHAs de referência, perfil e board **explícitos**.

- Passe `--board`/`board=` em **toda** chamada Kanban. Se uma listagem vier vazia ou aparecer "unknown task" para um cartão conhecido, repita com o board correto antes de supor perda de dados.
- Um cartão = uma entrega verificável. Se não cabe em um turno do revisor, divida em cartões ou reaproveite evidência já aceita.
- Resultado de rotina vai **no próprio cartão**. Quando precisar acordar outro perfil, junte os itens relacionados numa só mensagem substantiva (`avisar_sessao.py --para <perfil>`); não digite no terminal de outro agente, não envie "recibos" vazios nem duplique a mesma entrega por dois canais.

## 4. Roteamento de revisão

- O revisor dá o veredito sobre o **SHA exato** numa sessão nova, que não escreveu o código. Nos cartões de risco (R2) exige-se também **outra família de modelo**.
- **R1:** revisão numa sessão nova, só de revisão. **R2** (diff toca caminhos de risco listados no `.toml` do projeto): acrescenta uma segunda família sobre o mesmo SHA, em paralelo.
- Cota é do tempo: quem tem cota trabalha; o cartão nunca fica parado esperando a cota de uma família. Uma recusa, um limite ou um revisor ausente agenda o cartão com o motivo (não o bloqueia em loop).
- O veredito de R2 é um **arquivo ligado ao cartão e ao SHA exato** (por exemplo `<familia>_verdict__<modelo>__<sha12>.json`, no schema de [`team/nucleo/schemas/`](../team/nucleo/schemas/)); o guarda de integração só o aceita se o SHA bater. Se o PR receber um commit novo, o veredito antigo não vale.
- Amostragem: no nosso uso, um em cada cinco cartões R1 já integrados é conferido depois por outra família, sem bloquear o cartão, para pegar o que o R1 deixou passar.
- Revisão aprova por padrão e só reprova com um bloqueador verificável e ponteiro de evidência; o resto é nota.
- Lembrete: o revisor é **somente leitura por instrução, não por sandbox** (ver [seguranca.md](seguranca.md)).

## 5. Consultores externos

Claude Code, Codex CLI e Antigravity CLI dão **parecer em arquivo e só leem**: uma tarefa por chamada, resposta guardada em arquivo e citada no cartão. Não despacham, não editam, não são o motor de um perfil Hermes.

- Peça a saída estruturada (veredito + achados) com um schema: [`team/nucleo/schemas/`](../team/nucleo/schemas/).
- Confira o resultado por **artefato**, não pelo status: compare `git status --porcelain` antes e depois (qualquer diferença = reverta e relate) e exija a saída esperada não vazia. Registre versão da CLI, modelo pedido e modelo observado.
- Respeite os termos de cada serviço: use a CLI sem modificá-la, como ferramenta chamada pelo orquestrador; não reaproveite o token OAuth dela em outras ferramentas e não a transforme no provedor de inferência de um perfil.
- Envie só material que pode ser visto pelo fornecedor: nada de segredos, dados pessoais ou contas.

### Antigravity (`agy -p`) como consultor opcional somente leitura

1. **Arquivo de settings verificado.** Use um arquivo (ou JSON inline) com regras `deny` para toda ferramenta que escreve ou executa: veja o exemplo [`team/nucleo/schemas/agy_settings.example.json`](../team/nucleo/schemas/agy_settings.example.json). Substitua `<HOME>` e `<HERMES_HOME>` do exemplo pelos caminhos reais antes de usar. O exemplo não define `agentMode` nem `artifactReviewPolicy` de propósito, e os nomes das ferramentas (`edit_file`, `delete_file` etc.) são um palpite: confira a lista de ferramentas da **sua** versão do `agy` e negue todas as que alteram arquivos. Não dê o mesmo comando à CLI sem ele. **Teste antes do primeiro uso e depois de cada atualização da CLI**: peça a um modelo, num repositório de teste, para criar um arquivo, editar outro e rodar um comando de shell; os três devem ser recusados e o hash da árvore deve ficar igual.
2. **Pasta isolada.** As regras de `deny` só bloqueiam **escrita e execução**; a leitura continua livre no disco. Por isso rode a CLI numa pasta que contenha **somente** o material aprovado para leitura (um worktree limpo ou uma cópia exportada), nunca perto de `.env`, credenciais ou do home dos agentes. O prompt também diz "somente leitura; não crie, edite, mova ou apague arquivos; não rode comandos".
3. **Saída fora da pasta.** Grave o resultado fora do worktree e julgue pelo `git status` antes/depois. Nunca use o modo `plan`, `--dangerously-skip-permissions` nem `--continue` (pode retomar a sessão de uma pessoa).
4. **Cota.** Consulte o comando de uso da CLI antes de um lote; abaixo de ~15% troque de família. Nunca habilite cobrança extra por automação. Defina um tempo máximo e **não faça laço de repetição** em erro de capacidade.
5. **Independência.** Quem escreveu a mudança não a revisa: a revisão é de uma sessão nova e, em mudança de risco (R2), soma outra família de modelo.

## 6. Reuse primeiro, mecanismo mínimo

- Antes de criar um script, cron, watcher, hook, plugin ou skill, registre qual opção **nativa** do Hermes/OMH/Orca você verificou e por que ela não basta. Prefira remover uma camada a acrescentar uma.
- Reaproveite provas e evidências já aceitas antes de ampliar a preparação. Não crie "coordenador do coordenador", gerenciador de MCPs ou framework de inspeção para cobrir uma lacuna operacional.
- Instalar uma skill não amplia autoridade: preserve proteções e hooks existentes; se um deles atrapalha, apresente o diagnóstico e a mudança proposta, e não o desative para terminar a tarefa.

## 7. Armadilhas ao criar perfis novos

- **Plugins são por perfil:** um perfil que usa um provedor via plugin abre com "Unknown provider" até o plugin ser instalado e habilitado nele.
- **O líder precisa do toolset `kanban`** em `platform_toolsets.cli` e de `kanban.auto_subscribe_on_create: true`; sem isso ele não consegue criar cartões. Confira a contagem de ferramentas no banner de início.
- **`sdlc-review` fica oculta** fora de um worker Kanban (`environments: [kanban]`); verifique a instalação pelo arquivo, não por `skills list`.
- **Confira um revisor novo por paridade:** `diff` do `config.yaml` e do `SOUL.md` contra um revisor já aprovado deve ser vazio (modelo, provedor, runtime, esforço e memória).
- **O título da aba deve ser idêntico** ao campo `aba_orca` do projeto; um sufixo faz o painel mostrar "aba fechada".
- **Cada líder recebe a base comum inteira** de skills; as listas do `.toml` são piso, nunca teto.
- **Passe o mandato como arquivo durável** (o que está delegado, critérios, o que é proibido enquanto o responsável está ausente: contas, pagamentos, ações irreversíveis, custo novo, apagar dados), não só como linha de chat.
- **Aceite só depois de ver rodar:** confirme runtime, pins e inventário de ferramentas numa execução real antes de dar o perfil por pronto; um teste verde no disco não prova o laço de revisão.

## 8. Antes de dizer "feito"

Confirme implementação e revisão nos registros reais (cartão, SHA, PR), artefatos completos, identidade do serviço e que só o escopo mudou. Relate o resultado observável, os caminhos/URLs utilizáveis e os limites que restam.

## 9. Janela de atualização de ferramentas

Atualizar Hermes, OMH, OpenCode e as CLIs mexe, ao mesmo tempo, em tudo que o time usa. Trate como uma operação própria, com método, e não como "um `update` rápido".

1. **Pesquise antes, só leitura.** Para cada ferramenta: versão instalada (`--version`, metadados do pacote), última versão **estável** (a página oficial de releases; ignore pré-lançamento e *canary*), o que mudou nas partes que você usa (flags headless, formato do JSON de saída, padrões novos, migração de config ou de banco), benefício, risco e ordem. Nada é instalado nesta fase.
2. **Ordem sugerida.** (a) CLIs independentes e de baixo risco (Claude Code, Codex CLI, `gh`, Node, Docker), com uma chamada de teste cada; (b) OMH, em janela própria ([omh.md](omh.md#8-atualizar-o-omh-e-as-rotas-de-modelo)); (c) Hermes, em janela própria (o maior risco); (d) consultores que mudam toda semana (Antigravity) esperam alguns dias; (e) OpenCode só com todos os projetos pausados e pelo procedimento de versão fixada da skill `opencode-executor`. Antes de subir o OpenCode, leia os padrões novos (aninhamento de subagentes, teto de contexto): se mudam custo ou concorrência, fixe-os na config antes da primeira rodada.
3. **Antes de começar.** Todos os projetos pausados, nenhum cartão rodando, gateway ocioso, nenhum consultor em uso. **Não abra conversas do Hermes (de nenhum perfil) durante a janela:** no Windows, cada conversa pode iniciar o gateway, e uma fase que exige o gateway parado falha. Feche antes as abas de conversa ociosas que não estão no manifesto de abas.
4. **Backups** (guarde por alguns dias): `config.yaml` da raiz e de cada perfil, `state.db` de cada home, as pastas de plugins e os arquivos de roteamento do OMH. A primeira abertura de um Hermes novo pode migrar o banco (aditivo, mas irreversível pelo número de versão): daí o backup.
5. **Um script de janela, em fases,** com registro de cada fase e uma verificação de gateway parado antes das fases que exigem isso. Leia o **JSON** do resultado e não só o código de saída. Um erro de rede passageiro (por exemplo, ao consultar o repositório remoto) merece uma nova tentativa, não o aborto da janela.
6. **Armadilha do gateway no Windows.** `hermes update --yes --no-gateway-restart` ainda pode iniciar o gateway quando o item de inicialização automática está instalado, e ele passa a rodar a versão nova **sem os patches locais**. Depois do `update`: pare o gateway de novo, confira quem o segura, só então aplique os patches e inicie. Qualquer comando `hermes` que encontre um registro de pausa órfão (`.hermes-update-paused-gateways*`) também retoma gateways: confira que ele não existe antes de começar.
7. **Plugins.** A atualização automática de plugins vem ligada desde a v1.0.4. Desligue em cada home (`plugins.auto_apply: false`, ou `hermes -p <perfil> plugins auto-update off`) para que cada upgrade de plugin seja deliberado, e compare a lista de plugins de cada perfil com a esperada depois da janela.
8. **Patches locais do Hermes (se você mantém algum).** Guarde, por patch, a base (tag + commit) e o hash de cada arquivo depois de aplicado. Antes da janela, rode `git apply --check` contra a nova tag num clone separado e veja se o upstream já resolveu o problema (issue ou PR), para aposentar o patch. Depois, confira os hashes e rode **só** os testes do patch.
9. **Fumaça mínima, não suíte inteira.** Um turno real por rota de modelo; um cartão ponta a ponta (criar, despachar, worker, revisão, feito) num board de teste, com `--board` explícito; para um patch de acordar sessão, uma prova de que a sessão acorda **exatamente uma vez**; o script de reinício do gateway em modo de teste.
10. **Rollback pronto antes de começar:** versão anterior, backups e o comando. Voltar o código sem restaurar um banco já migrado nem sempre funciona (OpenCode, formatos novos do OMH).
11. **CLIs de consultoria.** Depois de cada atualização, refaça o teste de `deny` da seção 5 e registre a versão e o modelo observado. Leitores de `--json` devem ignorar tipos de evento novos. Não atualize uma CLI com sessões dela abertas (no Windows o executável fica travado).
12. **Credenciais.** A partir do `gh` 2.108, logins **novos** criam credencial com expiração. Se uma automação (como o fluxo de PR) depende de token longo, refaça o login com `--no-expiring` e não refaça login sem necessidade. Tokens já logados não mudam.
13. **Depois.** Registre versões, hashes e o caminho de rollback no registro datado do coordenador. Confira os padrões novos que tocam contas, custo ou instalação de software (troca automática de conta, medidores de uso, atualização de CLIs de dentro do Orca): a decisão é da pessoa, não do agente.
