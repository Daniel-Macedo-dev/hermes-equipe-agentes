# Monitor OpenCode (oc_status.py): como mexer no painel

O painel fica em `<TEAM_REPO>/ferramentas/oc_status.py`. É a aba "Monitor OpenCode (segundo plano)" e só lê.

## Padrão visual recomendado

- **Caixas, não colunas espremidas.** O desenho segue três referências:
  - btop: cantos arredondados, título na borda e barras `▰▱` de ocupação;
  - k9s: estado colorido na tabela e resumo de contexto no topo;
  - gh-dash: seções separadas, com o secundário em cinza.
- **Ordem na tela:**
  1. cabeçalho com o farol geral e o host N/10;
  2. uma caixa por projeto, com N/5 e as contagens de revisão, fila e bloqueados do Kanban;
  3. "Em andamento";
  4. "Terminadas", limitada a N e toda em cinza.
- **Coluna id separada do título.** O título do cartão é a coluna elástica. Com o id no fim do título, o corte com `…` come o id.
- **Cores médias em truecolor** (verde 46,158,79; âmbar 201,138,0; vermelho 209,52,59; cinza 138,143,152). Assim a tela fica legível em tema claro e escuro. Amarelo e branco brilhantes somem no tema claro.
- **Só biblioteca padrão.** O `py -3.12` global não tem `rich` nem `textual`, e o painel precisa voltar sozinho depois de um reinício. Por isso, nada de dependência nova.
- **Redesenho no lugar:** `\x1b[H`, depois as linhas com `\x1b[K` e por fim `\x1b[J`. Use `cls` só na abertura, porque o `cls` a cada ciclo pisca. No Windows, `os.system("")` liga o VT antes da primeira cor.
- **Som:** `winsound.Beep` duas vezes quando uma sessão fica vermelha pela primeira vez, uma vez por id. A primeira volta não apita, para não tocar pelo que já estava vermelho. `--sem-som` desliga.

## Mexer e testar

1. Faça backup: `oc_status.py.antes_<evento>_<data>`.
2. Escreva a versão nova num arquivo do scratch, com `write_file` ou `patch`, e copie por `cp`.
   - O `write_file` recusa sobrescrever um arquivo existente lido só em parte.
   - Não substitua trechos com `\033`/`\x1b` por Python dentro de um heredoc do bash. O escape vira um ESC cru no fonte, e a regex de corte quebra. Para isso, use `patch`.
3. Teste fora da aba: `COLUMNS=150 py -3.12 -I -X utf8 <arq> --once` (e `--sem-cor`). Confira o alinhamento: tire o ANSI de cada linha com `re.sub(r'\x1b\[[0-9;]*m','',l)` e veja se todas têm a mesma largura visível. Use uma função `ajusta()` que mede a largura sem ANSI e, ao cortar, reaplica a cor inicial da célula.
4. Relance a aba:
   ```
   orca terminal send --terminal <monitor> --text $'\x03'
   orca terminal send --terminal <monitor> --text "cls & py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/oc_status.py" --enter
   ```
   Depois de ~25 s, leia a aba e confira o cabeçalho.
5. Faça o commit no repositório do núcleo. Alinhe a linha do monitor no `SKILL.md` e no passo de onboarding do projeto (projeto novo entra em `PROJETOS` como `(nome, trecho do caminho, board)`, na lista `ORDEM` e, se estiver pausado, em `PAUSADOS`).

## Leitura do painel

"Terminou ok" com o cartão ainda "rodando" no Kanban é normal: o OpenCode acabou, e o worker do cartão segue com os testes e a entrega. Sessões de etapa (`t_xxxx-red`, `t_xxxx-g2r1`) pertencem ao cartão `t_xxxx`.
