---
name: grill-me
description: Use when asked to grill a plan or doc.
version: 0.1.0
author: Matt Pocock (mattpocock), adapted by the Hermes workshop
license: MIT
metadata:
  hermes:
    tags: [planning, design-doc, interview, decisions]
    related_skills: [design-doc, decision-questionnaire]
---

# Grill-me: entrevista até fechar um plano

**Origem:** `skills/productivity/grilling/SKILL.md` de mattpocock/skills, commit `5beb35b040e3de97e54fa9e386d7e42d15c295c2`, licença MIT (ver `LICENSE` nesta pasta).

**Adaptações locais:**
- no Hermes, as rodadas usam `clarify`;
- os fatos são levantados pelo próprio agente, só com leitura e sem subagentes (o upstream manda "dispatch a sub-agent");
- a entrevista é conduzida em português;
- a entrega final segue o formato descrito abaixo.

**Outros clientes:** o Claude Code tem a versão do upstream em `~/.claude/skills/grill-me`, chamada por `/grill-me`. O Codex tem a mesma versão em `~/.agents/skills/grill-me`, chamada por `$grill-me`.

## Quando usar

- o responsável pede para "fazer o grill", "me questionar", "entrevistar" ou "achar os buracos" de um plano, design doc, TASK ou decisão.
- No passo 2 da skill `design-doc`, antes de congelar o documento e criar as tarefas.

**Não use para:**
- pergunta de fato, que você mesmo levanta;
- decisão que já está registrada;
- tarefa trivial;
- decisão isolada que o responsável não consegue responder agora. Nesse caso, use a skill `decision-questionnaire`.

## Procedimento

1. **Monte a árvore de decisões.**
   - Leia o plano e o estado real (código, notas, board), só com leitura.
   - Cada decisão abre as que dependem dela.
   - Pronto quando: toda pendência do documento está na árvore.
2. **Pergunte a fronteira inteira.** A fronteira é o conjunto de decisões cujos pré-requisitos já estão resolvidos, ou seja, as perguntas que dá para fazer agora sem adivinhar respostas que ainda não vieram. Pergunte todas numa mesma rodada.
3. **No Hermes, cada rodada é uma chamada `clarify`, com até 5 perguntas.**
   - O texto da pergunta traz o contexto mínimo e nunca lista as opções.
   - As opções vão em `choices` (até 4), com a sua recomendação em primeiro lugar.
   - Escreva de modo que escolher a primeira opção aceite a recomendação.
   - Se a fronteira tiver mais de 5 perguntas, divida em sub-rodadas, na ordem das dependências.
   - Em cliente sem `clarify`, use o formato do upstream: `❓ **Q1** - **título**: corpo`, depois `➡️ recomendação`, com `---` entre as perguntas.
4. **Espere as respostas e recalcule.**
   - Cada resposta reorganiza a árvore. Recalcule a fronteira e faça a rodada seguinte.
   - Uma pergunta que depende de outra ainda aberta na mesma rodada vai para uma rodada posterior.
5. **Fatos e escolhas já orientadas são seus; decisões do responsável são dele.**
   - Quando uma pergunta depende de um fato do ambiente (arquivo, ferramenta, preço, versão, limite de plano), levante você mesmo, com ferramentas de leitura e dentro das permissões da sessão.
   - Antes de pôr uma pergunta na rodada, confira se a nota de rumo, o plano, o design doc ou a documentação do projeto já a respondem. Se respondem, registre a resposta com a fonte e não pergunte.
   - Escolha técnica ou de escopo sem registro, que o responsável não pediu para decidir: resolva com o consultor, quando houver, registre-a como decisão tomada, com o motivo, e mostre-a na entrega para ele vetar se quiser.
   - Pergunte ao responsável só o que as regras reservam a ele: gasto ou cobrança, contas e dados pessoais dele, publicação ou push, operação real, e mudança do rumo ou de uma decisão dele. Cada pergunta a mais trava o plano sem precisar dele.
   - Quando outro agente (um consultor) conduzir o grill, aplique o mesmo filtro às perguntas que ele devolver antes de repassá-las ao responsável.
   - Não pergunte ao responsável o que você pode descobrir.
   - Não use subagentes, a menos que ele peça.
6. **Termine quando a fronteira esvaziar.** Todos os ramos foram visitados e nada ficou assumido em silêncio. Não aja sobre o resultado antes do responsável confirmar que chegaram a um entendimento comum.

## Grill por consultor (perguntas técnicas, sem o responsável)

Use quando nenhuma pergunta do design cai nas reservadas ao responsável (passo 5): as respostas recomendadas viram um parecer de consultor, não uma entrevista. É o caso comum do grill de design de produto e engenharia.

1. **Prompt.** Escreva `PROMPT_GRILL_<FRENTE>.md` ao lado do design, a partir de `templates/prompt-grill-consultor.md`, que fica na pasta desta skill (abra-o com uma leitura de arquivo). Ele leva:
   - o contexto do produto e a regra de escalonamento;
   - as decisões vigentes;
   - o mandato, com seção e linhas;
   - o que ler: perguntas, design por seções e código citado;
   - os achados de outros grills que tocam esta frente.
2. **Rodar.** Use o Claude Code oficial só leitura, a partir do checkout, em background com notify, conferindo antes zero `ANTHROPIC_API_KEY`/`ANTHROPIC_AUTH_TOKEN` no ambiente:
   `claude -p --model "claude-opus-5-5[1m]" --effort max --settings '{"fastMode":false}' --tools Read,Glob,Grep --allowedTools Read,Glob,Grep --add-dir <pasta do pacote> --strict-mcp-config --output-format json < PROMPT > grill_run1.json`
   - Leva de 20 a 35 minutos e mais de 80 turnos. Siga com outras frentes enquanto isso.
   - Cada run gasta a mesma janela de sessão do Max que o coordenador e os subagentes Claude: conte-o no teto de consumidores simultâneos (`docs/coordenador.md`: respeite o limite de sessão da assinatura).
   - Uma CLI oficial separada não é subagente: a regra de não usar subagentes vale para a entrevista com o responsável.
3. **Conferir e extrair.** Grave o `result` em `GRILL_<FRENTE>_CONSULTOR_CLAUDE.md` e confira `subtype=success`, `is_error=false` e `api_error` nulo. Qualquer outro valor quer dizer grill não feito, não parecer. Uma linha `SessionEnd hook ... failed: Hook cancelled` no stderr vem de um plugin do Claude Code e não invalida o run: julgue pelo JSON.
4. **Consumir.**
   - O veredito é APROVAR, APROVAR_COM_AJUSTES ou REFAZER, com ajustes numerados. Aplique-os numa v2 do design (skill design-doc, passo 2), sem esperar confirmação do responsável, e mostre o resultado no relatório.
   - O que o consultor disser que iria ao responsável passa pelo filtro do passo 5 antes de chegar a ele.
5. **Propagar.**
   - Achado que toca outra frente entra no prompt do grill dela, porque cada consultor lê só o pacote que recebe.
   - Conflito entre duas frentes vira uma regra única proposta, registrada nos dois designs como "confirmação pendente" e levada ao consultor dono do mandato.
   - Defeito anterior ao design vira cartão próprio no backlog, citado pela frente, em vez de ampliar o escopo dela.

## Entrega

- **Três listas:**
  - decisões tomadas: as do responsável, com a resposta dele citada literalmente; as resolvidas por você, com a fonte (nota, documento ou `arquivo:linha`) ou o motivo;
  - pendências, cada uma com dono;
  - o que ficou fora do escopo.
- **Registro:** se houver documento (design doc, TASK, nota), grave as decisões na seção "Decisões" dele. Numa nota do Obsidian, use o corte da skill `llm-wiki`.
- **Limite:** não escreva TASK, código nem cartões sem pedido.

## Armadilhas

- **Rodada com perguntas que dependem umas das outras:** o responsável responde no escuro. Separe as perguntas por fronteira.
- **Opção do tipo "depende":** troque por um fato levantado ou divida a pergunta.
- **Resposta "Other" em texto livre:** cite literalmente no registro e não resuma.
- **Resposta cortada pela compressão de contexto:** o resultado do `clarify` continua íntegro no `state.db` do perfil, que pode ser lido só em modo de leitura.

## Verificação

- Toda pendência do documento virou decisão, pendência com dono ou item fora do escopo.
- Cada decisão registrada cita a resposta do responsável ou a fonte que a resolveu, e nenhuma pergunta levada a ele já estava respondida na documentação.
