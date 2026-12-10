# Como operar como coordenador

Guia curto, sem domínio de produto, para quem opera o perfil **coordenador** (`coordinator`) de um time de agentes Hermes. É um resumo das lições gerais; as regras completas estão em [`team/nucleo/`](../team/nucleo/) e em `skills/` (`regras-da-equipe`, `kanban-leader-cycle`).

O coordenador cuida do que é compartilhado: núcleo (`team/`), configuração raiz, gateway, criação de perfis e boards, prioridades entre projetos. Ele **não** escreve no checkout de um produto e **não** despacha cartão à mão.

## 1. Sessões

- **Trocar só a conversa:** use `/new` na janela atual. A exceção é quando a própria sessão mudou `config.yaml` ou `SOUL.md`: o `/new` mantém a configuração já carregada no processo, então saia (`/exit`) e abra de novo pelo lançador.
- **Troca de sessão por tamanho:** em um ponto seguro (sem edição pela metade, sem subagente rodando, fila vazia), escreva o bloco `RETOMAR` no arquivo de pendências, registre a nova sessão no manifesto `abas.json` e avise o coordenador/líder pela ferramenta `avisar_*`. Quem assume roda o `religar_inscricoes.py` antes de agir.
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

- O revisor dá o veredito sobre o **SHA exato** e deve ser de **outra família de modelo** que a de quem escreveu o código.
- **R1:** revisão numa sessão nova, só de revisão. **R2** (diff toca caminhos de risco listados no `.toml` do projeto): acrescenta uma segunda família sobre o mesmo SHA, em paralelo.
- Cota é do tempo: quem tem cota trabalha; o cartão nunca fica parado esperando a cota de uma família. Uma recusa, um limite ou um revisor ausente agenda o cartão com o motivo (não o bloqueia em loop).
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
5. **Independência.** Uma mudança escrita por uma família não é revisada por ela mesma.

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
