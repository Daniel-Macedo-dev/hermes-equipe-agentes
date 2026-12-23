# Auditar se o executor realmente olha a tela

Use quando um cartão de tela volta com nota visual baixa, ou ao verificar se a regra do laço visual (contrato_cartao, passo 3) está sendo cumprida.

1. **Meça pelo registro, não pelo relato.** O `events.jsonl` de cada rodada (`<worktree>/.oc/<n>/`) é a fonte. Alimente `oc_run.RunState` com `feed_line` e leia `tools_summary()`: `images_read` (PNG abertos) e `skills_loaded`. Rodada de tela com `images_read` vazio é escrita às cegas: recuse e reabra.
2. **Skills citadas no cartão não garantem carga.** With `--tela` and pins, `preparar_oc.py` puts their extracts in OpenCode's `instructions`, with no order in the prompt. Check `skills.missing` in the receipt: `[]` = `replica-diff`/`omh-visual-qa`/the UI skills arrived (`skills_loaded` lists only calls of the `skill` tool).
3. **Capture com ferramenta comum.** `ferramentas/capturar_web.py` (headless Edge/Chrome, 390 e 1440, por tema) serve a qualquer projeto web; projeto com captura própria usa a dele. A entrada exata do comando tem de estar no `opencode.json` do cartão, senão o bash é negado e o worker pula a captura.
4. **Busca de design (search.py)** roda pelo condutor do cartão, e o resultado vai colado no prompt; no `-q` o worker não resolve isso sozinho.
5. **Rodada de correção visual** começa em sessão nova com a lista de defeitos e os PNG, não como remendo acumulado na conversa anterior.
6. **Corrija a classe, não o projeto.** Ao achar a falha num projeto, aplique no núcleo comum (ferramenta, contrato, instruções do executor) e avise cada líder; vale também para a infra e para `delegate_task`.
