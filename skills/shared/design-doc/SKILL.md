---
name: design-doc
description: Use when planning multi-task work before tickets.
version: 0.1.0
author: Hermes workshop
license: MIT
metadata:
  hermes:
    tags: [planning, design-doc, rfc, tasks, quality]
    related_skills: [grill-me, test-driven-development, requesting-code-review, dogfood]
---

# Design doc: planejar antes de abrir tarefas

Um design doc é curto, técnico e opinativo. É escrito antes de implementar e responde a quatro perguntas:
- o que será entregue;
- como será construído (arquitetura, dados e contratos);
- como se prova que ficou pronto;
- em que tarefas o trabalho se divide.

**Como se diferencia dos outros documentos:**
- o PRD diz o quê e por quê, do ponto de vista de quem usa;
- a spec diz como o produto se comporta;
- o design doc diz como será construído;
- a RFC é uma proposta aberta a comentários e revisão antes de virar decisão; no Sentry há RFCs de funcionalidade, de decisão e só informativas. Nesta oficina, a forma usada é a **RFC curta de decisão**: uma decisão só, que precisa da aprovação do responsável.

**Fontes:**
- **Estrutura:**
  - Google, "Design Docs at Google" (contexto, metas e não-metas, desenho, alternativas e aspectos transversais);
  - RFCs do Sentry (feature, decision e informational) e do Rust (alternativas e questões abertas);
  - um documento de exemplo de outra equipe (Discovery, depois Engineering, depois tarefas com link).
- **Fluxo:** `to-spec` → `to-tickets` → `implement-spec`, de mattpocock/skills, commit `5beb35b`, licença MIT.
- **Exemplos:** https://www.designdocs.dev/library.

## Quando usar

Escreva o doc quando valerem 3 ou mais destes critérios, adaptados do Google:
- o trabalho vai ocupar várias tarefas, sessões ou commits;
- muda um contrato, os dados salvos, a fronteira entre módulos ou outro projeto;
- há mais de um desenho razoável, ou a escolha é discutível;
- algo transversal pode ser esquecido: segurança, credenciais, custo, privacidade ou observabilidade;
- outra pessoa ou outro agente vai executar partes em paralelo.

**Risco crítico:** um único risco crítico em dados, contratos ou arquitetura também exige o doc, mesmo com menos de 3 critérios.

**RFC curta de decisão:** use quando a questão é uma decisão só, como adotar ou não uma ferramenta. Preencha só as seções 1, 6, 7 e 8 do template.

**Não use para:**
- uma alteração simples;
- uma correção pontual;
- uma tarefa de uma sessão sem contrato novo.

Nesses casos basta uma TASK curta, sem burocracia. As regras de "risco crítico" e "sem burocracia" são decisão do responsável.

## Onde fica o documento

- **Produto:** no tracker (http://localhost:3001), como documento do projeto, ligado às tarefas. Essa é a primeira questão a revisar com o responsável. Os contratos que o código usa continuam no checkout.
  - Quem escreve é o Hermes do projeto, que conhece o código. O consultor revisa e faz o grill com o responsável (decisão do responsável).
  - A nota do projeto no Obsidian guarda só o resumo e o link.
  - Se o tracker estiver fora do ar, escreva no checkout, em `docs/design/AAAA-MM-DD-<tema>.md`, e suba o doc depois.
- **Oficina, perfis e ferramentas:** no projeto INFRA do tracker, onde publica o perfil de infra; os outros perfis só leem o INFRA. Quando for pacote de entrega, na pasta da tarefa, em `<EXPORTS>/<tarefa>/`.
- **Permissão por perfil:** cada Hermes publica só nos projetos do usuário-agente do seu perfil (por exemplo, um projeto de um tracker próprio). Sem permissão no projeto, escreva o doc em arquivo e peça ao Hermes do perfil dono que publique.
- **Pacote do consultor:** o design doc é o próprio `TASK_<TEMA>.md` do pacote em `handoff/`.

## Procedimento

1. **Rascunho, sem entrevista.**
   - Junte o que já foi conversado e levante os fatos (código, notas, tracker, board e documentação oficial), só com leitura.
   - Use o template `templates/design-doc.md`, que fica na pasta desta skill, ao lado deste `SKILL.md`. **Abra-o com uma leitura de arquivo** (a ferramenta de leitura, `cat` ou `Get-Content`): o cliente carrega só este `SKILL.md`, e o sandbox só leitura permite ler.
   - Seções do template: 1 Contexto e problema · 2 Proposta · 3 Definição de pronto · 4 Arquitetura · 5 Dados e contratos · 6 Alternativas consideradas · 7 Decisões · 8 Pendências · 9 Tarefas · 10 Escada de testes do projeto.
   - Coloque em "Pendências" cada ponto ainda não decidido.
   - Pronto quando: cada afirmação técnica tem fonte (arquivo:linha, URL ou comando).
   - **Norma citada:** baixe o texto da norma (RFC, especificação, termos) para a pasta do pacote, lendo antes o robots do site, e guarde o sha. Cada afirmação normativa cita a linha e o nível (MUST, SHOULD ou MAY). Separe o requisito normativo da escolha conservadora do produto. Norma citada de memória volta como achado do grill.
2. **Grill.**
   - Rode a skill `grill-me` sobre as Pendências até a fronteira esvaziar.
   - Em trabalho de produto, o grill é do consultor; o Hermes do projeto escreve o doc. Perguntas técnicas o consultor responde sem o responsável (grill-me, "Grill por consultor"); só as reservadas ao responsável chegam a ele.
   - **Antes de lançar o grill,** procure "o responsável" no doc. Cada escolha técnica marcada como dele (dono de pendência, "pode executar" de uma correção) volta para o Hermes com o consultor. Ajuste por script, com cópia `<DOC>.vN-pre-ajuste-hermes.md` e registro `ajustes_hermes_pre_grill_vN.json` (sha antes e depois), e refaça as checagens e o `SHA256SUMS` antes do grill (`references/consistencia-do-pacote.md`, "Depois de cada correção").
   - **Antes de lançar o grill, passe também** `references/achados-tecnicos-recorrentes.md`. Ele lista as classes de bloqueante que os grills acham com contraexemplo: proteção que falha aberta pelo leitor de baixo, universo de regressão incompleto, parser com retrocesso ou com branco genérico, código de recusa perdido, vínculo do contrato sem regra nem mutação. Cada classe fechada no rascunho poupa uma rodada.
   - **Antes de lançar o grill, confira também a âncora.** Se o doc cita um commit anterior ao HEAD, cruze os arquivos citados com `git diff --name-only <âncora> HEAD` e declare a deriva no prompt (`references/consistencia-do-pacote.md`, "Código citado numa âncora fixa"): o grill lê `git show <âncora>:` e aprovaria contra código que já mudou.
   - **Antes de lançar o grill, feche o que o grill acharia de graça** (práticas adaptadas do Spec Kit `clarify`/`checklist`/`analyze`, sem adotar a ferramenta):
     - até 5 perguntas abertas, priorizadas por impacto × incerteza, respondidas pelo Hermes com o consultor; o que sobrar vai para Pendências;
     - checklist de qualidade dos requisitos do §3 e do §8 (mensurável, sem ambiguidade, casos de borda), marcado por quem não escreveu o doc;
     - conferência de cobertura critério de pronto × tarefa × teste RED nomeado: um script seu de conferência de cobertura (`conferir_cobertura_dd.py`, não publicado). A saída é insumo, não veredito: IDs citados de outro doc aparecem como falsos positivos, por isso os docs novos prefixam o ID externo com a origem (`A5:P-17`).
     - Antes da revisão de uma fatia de implementação, use a mesma ideia: extraia os nomes `test_*` que o doc dá à fatia e procure `def <nome>` na `tree/` da staging, marcando como esperados os que pertencem a sub-rodadas seguintes. Grave a saída em `_run/` e mande-a ao revisor. Um nome que é arquivo, e não função, ou que é teste de outra fatia, aparece como falso positivo: confira cada ausência antes de chamá-la de lacuna.
   - **Veredito aprovado com notas e sem bloqueante:** o coordenador aplica as notas como decisão nova, pelo mesmo ritual (`ajustes_hermes_pos_grill_vN.json`), e segue para a implementação sem outra rodada de grill.
     - Se as notas mudam código de conferência (inventário, parser, gramática), em vez de só texto, faça uma rechecagem focal só dessas notas, no mesmo revisor e somente leitura, com a contagem "N de M notas fechadas" no `verified`. Uma ressalva residual que não é regressão (o caso já escapava na versão anterior) se fecha numa versão pequena: corrigir a classe e trocar a garantia absoluta do doc pela garantia exata que o código dá (as formas cobertas pelo ensaio e o que fica para revisão manual), sem terceira rodada. Na mesma decisão, ele fecha com motivo as dúvidas que o escritor deixou para o grill e que o veredito não decidiu. Uma pendência fora do escopo vira cartão próprio de diagnóstico, ligado por `relates`, e o doc passa a citar a chave dele.
   - **Bloqueantes que voltam na mesma classe:** quando o grill acha outra instância da classe que a versão anterior corrigiu caso a caso, ou quando o número de bloqueantes para de cair, a próxima versão fecha a classe inteira. Remendo por contraexemplo só troca o furo de lugar. É a regra dos ciclos escritor → revisor descrito em `docs/coordenador.md`, aplicado às versões do doc.
     - Escreva a especificação da versão (`TAREFA_V<n>_HERMES.md`, ao lado do doc) por classe: o que fechar, a matriz que prova o fechamento (entrada × violação, também pelos caminhos indiretos, como um salto), uma mutação por guarda nova e as decisões já tomadas sobre as pendências do veredito. O escritor recebe essa especificação, e não só o veredito.
     - Feche a classe num ponto único: uma função de validação por onde passa todo evento antes de qualquer decisão, uma guarda em volta da operação inteira, uma tabela do que a biblioteca tolera com a política de cada item.
     - Se a classe de solução continua gerando furos, compare alternativas com protótipo antes de outra rodada (`references/achados-tecnicos-recorrentes.md`, "Troque a classe de solução").
   - **Aplicar o parecer (v2):**
     - copie o doc para `<DOC>.v1.md` antes de editar. A cópia fica ao lado do doc, nunca só no scratch do Hermes, que é podado depois de 24 h;
     - atualize as Pendências e as Decisões no lugar:
       - cada pendência resolvida ganha "**Resolvida (parecer):**" com a decisão, e o prazo vira "—";
       - cada decisão confirmada troca "confirmar" por "confirmada pelo parecer";
       - uma pendência que o parecer manda separar diz que é unidade própria e não bloqueia o núcleo;
     - o "Bloqueado por" das fatias também muda: uma pendência resolvida sai de lá. Aplique as trocas num script com contagem exata de cada âncora;
     - abra a v2 com uma linha de versão e uma tabela "§0 Mudanças da v2": ajuste, seção alterada e como ficou;
     - confira no código cada colisão apontada antes de aceitá-la. Se ela estiver errada, registre a divergência com evidência e não aplique o ajuste: o consultor leu sem rodar nada;
     - com outro escritor ativo no checkout, diga em qual commit vale cada `arquivo:linha` (`git show <HEAD>:<arquivo>` dá a versão estável).
   - Pronto quando: as Pendências estão vazias, ou cada uma tem dono e prazo.
3. **Fatiar em tarefas.** As regras vêm do `to-tickets`:
   - a fatia é vertical: atravessa as camadas necessárias (dados, API, interface, testes) e entrega algo que se verifica sozinho;
   - cada fatia cabe numa sessão nova de contexto;
   - a preparação (refatorar para facilitar a mudança) vem primeiro;
   - uma refatoração larga, como renomear algo em muitos lugares, segue três passos: expandir, migrar em lotes e contrair;
   - cada tarefa declara "bloqueada por", o critério de aceite, os degraus da escada de testes, o perfil sugerido e a autorização que exige. Trabalho técnico dentro do mandato e do plano só precisa do design aprovado no grill; o ID de uma decisão do responsável entra só quando a fatia toca algo reservado a ele (lista no fim deste passo);
   - marque também se a fatia pode começar já, como arquivo novo numa área de preparação fora do checkout, ou se espera o escritor único (um escritor por checkout: `docs/coordenador.md`);
   - diga se a fatia gera commit próprio ou só staging. Uma fatia só de staging não tem commit: a fatia de checkout que a consome a promove byte a byte, e o commit acontece lá.
   - **Fatias paralelas que tocam os mesmos arquivos:** antes de lançá-las, defina o responsável de cada arquivo compartilhado e a interface entre elas, cada uma na sua staging. A fatia que promove recebe o conjunto consolidado e revisado; resolver um conflito gera um diff novo, que volta à revisão.
     - Peça a um subagente, só leitura, uma matriz arquivo × fatia com o responsável de cada arquivo, as interfaces congeladas e a ordem de integração, com as citações conferidas por script. Registre o resultado como decisão no doc antes de lançar os escritores.
     - Duas fatias que criam o mesmo módulo, ou em que uma usa uma função nova da outra, viram uma sequência com um só escritor. Dividir o módulo para paralelizar muda o desenho.
     - Um arquivo com dois donos ganha ordem: o primeiro edita, o segundo depois, cada um só nas suas partes.
     - Um aceite que termina numa recusa listada por outra fatia passa a essa fatia; a outra testa só a pré-condição. Um aceite que depende do código da fatia integradora passa a ela.
     - Quando uma revisão ou decisão passa um item à fatia integradora (um aceite, uma nota de revisão, um ajuste do doc), registre-o na hora numa lista viva ao lado do doc, `OBRIGACOES_<integradora>.md`, com a origem (veredito e item). O brief da integradora parte dessa lista: espalhados pelos vereditos das fatias, os itens se perdem.
     - Uma regra que duas fatias implementam cada uma (a mesma data derivada, por exemplo) ganha conferência de paridade assim que as duas chegam, antes da revisão. Aplique as fatias em ordem num archive limpo e compare as duas funções por script, num domínio realista. Meça antes uma chamada e o tamanho do domínio: um calendário inteiro com busca linear numa lista vira horas. Mande ao revisor as diferenças de contrato na borda, como o que cada uma faz no primeiro elemento.
   - **Fatia de medição (tempo, memória):** máquina exclusiva, sem testes, builds ou agentes concorrentes, porque a oficina roda várias frentes ao mesmo tempo e a interferência invalida a medição, que então se repete. Declare o método de captura do pico de memória e meça o tempo sem instrumentação de perfil ou de memória. Uma medição que muda um contrato (baixa um teto, por exemplo) reabre os aceites que dependem dele antes da promoção.
   - Depois do grill e da revisão, leve a lista ao consultor: granularidade, bloqueios e o que deve ser fundido ou dividido. Informe o responsável do resultado. O responsável decide só o que as regras reservam a ele: dinheiro, contas, dados pessoais, publicação ou push, operação real e reversão de uma decisão dele.
   - Pronto quando: o consultor aprovou a lista.
4. **Publicar.**
   - Criar e editar tarefas e documentos no tracker local é o plano de trabalho do Hermes, não publicação, e não espera o responsável. Publicação é push ou divulgação pública.
   - **No tracker (padrão):**
     - uma tarefa por fatia, no projeto do trabalho, em ordem de dependência, ligada ao design doc;
     - a descrição aponta para a seção do doc;
     - use "bloqueado por" para os bloqueios. O vínculo só liga tarefas do mesmo projeto; entre projetos, cite a chave no texto.
   - **Hermes Kanban:** um cartão só quando a execução precisa dele: despacho para outro perfil, revisão formal ou trabalho longo com handoff.
     - O título do cartão cita a chave da tarefa, e `parents` repete os bloqueios.
     - O `hermes kanban decompose <id>` faz o corte automático a partir de um cartão em triagem. Revise o grafo antes de liberar.
   - **Se o tracker estiver fora do ar:** um arquivo por tarefa em `<pasta-do-doc>/tarefas/NN-<tema>.md`, publicado depois.
   - **Linear:** não é usado. Foi substituído pelo tracker em.
   - Pronto quando: cada tarefa do doc tem chave (por exemplo, PROJ-14), e a seção "Tarefas" lista essas chaves.
5. **Executar e devolver as decisões ao doc.**
   - Cada decisão tomada durante a execução entra na seção "Decisões", com data, quem decidiu e motivo. Se for decisão de produto, entra também na nota do Obsidian.
   - **Decisão nova com escritores ativos:** quem segue um plano que cita o doc por linha perde as citações quando o doc ganha linhas. Guarde a pré-imagem `<DOC>.pre-<decisão>.md` ao lado do doc e diga a cada escritor que as linhas do plano valem nessa cópia, e o texto vigente, no doc atual. Depois do ajuste, regere as fontes e rode a conferência de citações do pacote.
   - Quando o código muda o desenho, o doc é atualizado no mesmo passo, para não contradizer o código.
   - Antes de planejar o commit de uma fatia, releia a tabela de fatias. Uma fatia só de staging fecha congelada e espera a fatia de checkout que a promove. **Congelada** quer dizer: parecer de revisão concluído, correções reconferidas pela re-revisão, desvios declarados no handoff resolvidos ou aceitos, e base, doc e hashes identificados. Enquanto a revisão corre, as fatias que dependem dela não começam.
   - No contexto do escritor de cada fatia, aponte `references/achados-tecnicos-recorrentes.md`: as revisões de implementação acham as mesmas classes que os grills.
   - **Fusão do delta de uma fatia.** O escritor entrega `DESIGN_DELTA_<fatia>.md` e não edita o doc.
     - Copie antes o doc para `<DOC>.pre-<fatia>-merge.md`, ao lado dele.
     - Quem funde grava os scripts de conferência e a lista de desvios na pasta do pacote, e não no scratch, que é podado em 24 h.
     - Antes de pedir a revisão da fusão, passe o bloco "Estados e pendências" de `references/consistencia-do-pacote.md`. Os ajustes que a revisão pedir entram por script: confira antes o sha do doc, exija uma ocorrência de cada âncora, grave em LF e registre os IDs aplicados e o sha antes e depois em `ajustes_hermes_pos_revisao.json`, na pasta da fusão.
     - Nos aceites e nos resumos, separe o entregue do trabalho futuro. Uma fatia que entregou só a recusa conservadora não marca como feito o caminho que depende de uma condição ainda não satisfeita.
     - Nomeie a revisão pelo papel ("de outra família que o escritor"), não por um modelo fixo: o escritor muda de fatia para fatia, e o nome fixo vira afirmação falsa.
     - Uma revisão de outra família compara o backup com o doc atual. Ela confere se cada item está na seção certa, se os desvios batem com o código, se há contradições e se as obrigações das fatias seguintes estão abertas.
     - Termine a fusão e a revisão dela antes de lançar o escritor da fatia seguinte, que lê o doc como fonte.
   - **Fusão de relatórios de resultado** (rodadas de medição, investigações) no doc publicado: um subagente gera um candidato, sem tocar no doc.
     - O candidato fica numa pasta de staging do pacote, com `fusao.diff`, `MAPA_FUSAO.md`, os scripts de conferência, `reproduzir.sh` e `SHA256SUMS`. No fim, confira que o sha do doc publicado não mudou.
     - Quebre os relatórios em unidades (número, decisão, limite, achado) e confira por script que cada uma está no candidato ou aparece no mapa como fora, com o motivo. Junte controles negativos: tirar ou alterar uma unidade no candidato tem de fazer a conferência falhar, senão a cobertura verde não prova nada.
     - Não apague texto. A seção datada das rodadas anteriores fica intacta, as rodadas novas entram numa seção nova e a linha superada ganha a marca de atualização no lugar (`references/consistencia-do-pacote.md`, "Estados e pendências").
     - Peça no mesmo pacote o rascunho de uma consulta única: revisar a fusão e decidir as pendências que dependem do resultado, com opções e uma recomendada. Para enviar, copie o rascunho para `consultor/` e marque a cópia como enviada, porque o `SHA256SUMS` do pacote cobre o rascunho.
     - Troque o doc pelo candidato só depois do parecer, com os ajustes pelo ritual de ajuste por script.
   - **PARE do escritor** (contradição entre o desenho e o código congelado, teste protegido vermelho):
     1. preserve o handoff e o delta da parada em `_prev_pare_<id>/` antes de retomar;
     2. decida num arquivo versionado, `DECISAO_<id>.md`, guardando cada versão anterior como `.vN.md`: origem, problema, decisão, edições autorizadas, limites, testes e mutações;
     3. leve a decisão ao consultor retomando a mesma sessão dele (`--resume`), que já tem o contexto e responde em minutos; aceite ou registre cada ajuste e grave a versão final;
     4. retome com um `PROMPT_RETOMADA_<n>.md` curto, concatenado antes do prompt original: continuar da `tree` atual, o que fica e o que muda, e as mesmas condições de PARE.
     - **Ao decidir, separe biblioteca e produtor.** Antes de endurecer uma regra de biblioteca genérica para caber na saída real de um produtor, rode as fixtures protegidas da biblioteca: elas podem modelar entradas que a regra nova proíbe, e o escritor para de novo. Deixe a biblioteca decidir pelo dado que recebe e ponha as checagens de fidelidade ao produtor (identidade das linhas, faixa da série, caminho único de entrada) no adaptador dele.
6. **Fechar.**
   - **Antes da revisão:** num pacote com vários documentos (design docs, ADRs, roadmap e relatório), passe o checklist de `references/consistencia-do-pacote.md`, que lista o que os revisores costumam apontar. Escreva o relatório final antes de pedir a revisão.
   - **Revisão:** um modelo de outra família que a do escritor revisa o doc e as evidências, só leitura, no esforço da matriz vigente (high; max só em corte crítico). Peça no `verified` quantos critérios foram conferidos sobre o total, para a cobertura do parecer ficar explícita sem mudar o schema. O Codex `gpt-6.3-astra` revisa o que Claude escreveu, e o Claude Code Opus revisa o que o Codex escreveu.
     - **Pacote de autoria mista:** rode as duas revisões em paralelo, com o mesmo prompt (skill `codex`, "Mixed authorship").
     - **Várias rodadas:** siga o roteiro de revisão em várias rodadas da skill `codex`.
   - **Retro curto:** o que a próxima sessão precisa encontrar mais fácil, seja um ponteiro, um teste automático ou uma regra.

## Escada de testes (entra na definição de pronto)

Cada tarefa diz quais degraus valem para ela:
1. Lint e análise estática: tipos e o scanner de segredos.
2. Testes unitários.
3. Testes de integração: contratos, dados salvos e fixtures.
4. Teste no navegador, quando há interface. Um agente abre a tela, clica e confere. A regra das evidências é decisão do responsável:
   - guarde screenshot e trace das falhas;
   - vídeo, só na falha ou quando for preciso investigar um comportamento visual;
   - use dados de teste, sem informação sensível;
   - não acumule arquivos: fica só a evidência da falha que importa, anexada à tarefa do tracker ou ao cartão (`kanban_attach`), ou citada no comentário ou no handoff.
   - No Playwright, isso corresponde a `screenshot: 'only-on-failure'`, `trace: 'retain-on-failure'` e `video: 'retain-on-failure'`.
5. Revisão independente por outra família de modelo, focal e só de leitura.

Se faltar algum degrau no projeto, registre a lacuna na seção 10 do doc em vez de pular o degrau.

## Por cliente

- **Hermes:**
  - usa `clarify` no grill;
  - publica no tracker pelas ferramentas `mcp_tracker_*`: `create_document`, `create_issue`, `link_issues` e `link_document_issue`. Pelo `tool_call`, cada chamada leva uma entrada só, porque ele recusa lote de ferramenta local; para vários vínculos, faça várias chamadas no mesmo turno;
  - `kanban_create` com `parents` fica para a execução que precisa do board.
- **Claude Code** (`/design-doc`) **e Codex** (`$design-doc`):
  - escrevem o doc e as tarefas em arquivos;
  - quem publica no tracker é o Hermes do projeto;
  - para ler o plano, use o acesso só leitura descrito no guia de acesso do seu ambiente.

## Armadilhas

- **Doc longo demais:** corte o que envelhece rápido, como caminhos e trechos de código, e guarde só o que sustenta decisões.
- **Doc que vira relatório:** se ele não muda nenhuma decisão nem nenhuma tarefa, não escreva.
- **Duas fontes da verdade:**
  - o tracker guarda o plano e o estado das tarefas, e o board guarda a execução;
  - o doc guarda o desenho e as decisões;
  - a nota do Obsidian guarda o rumo.
  - Aponte de um para o outro em vez de copiar.
- **Decisão do responsável tomada pelo agente:** toda escolha de produto, custo, conta ou risco vai para Pendências e passa pelo grill.
- **Escolha técnica entregue ao responsável:** quem escreve o doc sem conhecer a regra de roteamento põe "Dono: o responsável" numa pendência técnica ou pede o "pode executar" dele para uma correção, e o trabalho para esperando quem não decide isso. No contexto do subagente que escreve o doc, diga a regra: o técnico vai ao consultor no grill; ao responsável, só o reservado a ele.

## Verificação

- O doc tem uma definição de pronto verificável, e cada tarefa tem ID e bloqueios.
- Nenhuma pendência está sem dono.
- A revisão independente aprovou, ou os achados foram corrigidos e registrados.
