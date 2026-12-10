# Consistência de um pacote de documentos

Checklist para passar antes da revisão independente de um pacote com vários documentos: design docs, ADRs, roadmap, decisões, fichas de pesquisa e relatório final. Cada item corresponde a um tipo de achado que revisores de outra família de modelo costumam apontar.

## Números e regras

- **Uma fonte canônica por número e por regra.** Os outros documentos citam essa fonte e apontam para ela. Uma nota de pesquisa pode manter o número bruto, desde que diga o que ele não inclui (por exemplo, "subtotal sem o serviço X") e aponte para a composição canônica.
- **Linha de custo com memória.** Cada componente traz a fórmula e as entradas. Valor obtido "por diferença" sem memória vira achado. Se um resíduo não se reproduz pelas fórmulas, escreva que ele é um resíduo e diga por quê.
- **Mudança de número canônico:** antes de mudar, liste todos os lugares que derivam dele (tabelas, ADRs, decisões, relatório). Depois, atualize todos no mesmo passo.
- **Política decidida num documento:** alinhe as fichas de referência e os resumos que recomendavam o contrário. Numa nota de pesquisa, marque a proposta antiga como "Superado" na própria linha, com link para a regra vigente, em vez de reescrever a pesquisa.
- **Itens numerados vindos de fatias paralelas** (limites declarados, riscos): dois deltas podem dar o mesmo número a itens diferentes. Nos deltas, adendos e pré-registros, cite o item pelo nome; renumere uma vez na fusão, na ordem dos commits, e atualize as referências.

## Afirmações

- **Sem exclusividade incondicional.** Só escreva "única opção que..." depois de comparar as alternativas nas mesmas condições. Separe o que cada uma resolve; por exemplo, build e distribuição de um lado, criação e depuração do outro.
- **Limite de alternativa como está documentado.** Escreva o limite concreto, por exemplo "a última escrita vence por padrão; conflito explícito exige implementação adicional". Não transforme esforço extra em impossibilidade.
- **Ausência:** escreva "não identificado nas fontes consultadas", também nos resumos, nas matrizes e nas hipóteses de diferencial (skill `app-competitor-evidence`).
- **Precedente histórico.** "Como era no commit X" só entra com o trecho do diff desse commit: a revisão confere no diff e derruba o precedente que não está lá.
- **Garantia do tamanho da prova.** Escreva só a garantia que a evidência cobre: um gerador que usa o temporário do sistema não "grava só no repositório". Quando a revisão acha uma garantia mais forte que a prova, inclusive numa decisão do coordenador, reduza o texto ao provado e registre que a redação anterior era mais forte.
- **Interação entre duas pessoas** (bloquear, convidar, encerrar): descreva o que cada lado vê e pode fazer. Use a mesma regra no modelo de dados, nos fluxos e no aceite.

## Limites e âncoras

- **Pior caso é limite, não exemplo.** Quando o revisor pede o pior caso de um envelope (bytes, nós, profundidade), derive um limite analítico campo a campo do schema declarado: listas no `max_length`, textos no máximo do padrão, o `Literal` mais longo, números na forma mais larga. Os tetos saem do limite, com margem declarada. Medir valores escolhidos não prova limite superior, e todo campo sem limite de tamanho impede o cálculo.
  - **Na fase de design, o documento de forma máxima gerado por script é estresse estrutural.** Declare-o não válido. Um script que só conhece o schema erra calendário, digests, vínculos e coerência entre campos derivados, e prometer que ele passa nos validadores vira bloqueante. A fixture válida do pior caso nasce do construtor e dos validadores do produto, na implementação; passar pela produção, pela auditoria e pela leitura é aceite dessa fatia.
  - **Dimensione cada leitura por tudo o que o caminho realmente lê**, inclusive os documentos genéricos (o Job, por exemplo), e pelos limites realmente aplicados. Um campo genérico sem `max_length` vale pelo teto global do leitor, não pelo formato que o design espera dele. Separe bytes lógicos, trabalho de reserialização e memória.
  - **Estimativa de memória ou de trabalho não é limite.** O máximo sobre algumas estruturas candidatas é um cenário: com os mesmos tetos de bytes, nós e profundidade, chaves distintas e objetos não compartilhados criam mais objetos que a amostra.
    - Sem uma derivação para toda árvore dentro dos tetos, escreva "cenário heurístico", com a hipótese.
    - Separe o limite comprovado (os tetos e o que decorre deles por construção), a estimativa e a medição. O aceite da medição traz um teto declarado antes e a ação se ele for passado, como baixar os tetos antes de seguir.
    - Uma contagem de operações de alto nível também não conta os nós visitados: rotule-a como aproximação e liste os passos internos que ficaram fora.
- **Código citado numa âncora fixa.** Cite `arquivo:linha` num commit fixo (`git show <âncora>:<arquivo>`). Se o HEAD andar durante o trabalho, acrescente um comando que compare os arquivos citados entre a âncora e o HEAD novo e registre no doc o que se moveu. Assim o catálogo de fontes continua válido e o revisor vê a deriva. Antes de lançar um grill, o coordenador faz a mesma comparação, cruzando `git diff --name-only <âncora> HEAD` com os caminhos citados no doc. Se algum mudou, ele acrescenta uma linha de âncora antes da linha final do prompt, numa cópia própria (`prompt_grill_vN_hermes.md`), e pede que o grill confira as citações e os pins no HEAD e diga se a fatia de implementação reancora. O prompt do escritor fica intacto, porque o `SHA256SUMS` do pacote o cobre.

## Tarefas e aceite

- **Uma tarefa, um escopo.** Procure cada chave de tarefa (`rg '<CHAVE>-18'`) e confira se todas as menções dão o mesmo escopo e a mesma ordem de dependência.
- **O aceite exercita o cenário.** O critério ligado a um cenário testa a condição que distingue esse cenário. Por exemplo, "outro usuário encerra" exige dois atores e os dois autores no histórico.

## Estados e pendências

- **Um estado vigente por pendência.** Quando uma pendência operacional é encerrada ou substituída, procure todas as menções (`grep -n '<NOME>'`: pendências, tabela de fatias, riscos, notas de progresso) e atualize todas no mesmo passo. O texto vigente cita o recibo; os trechos antigos ganham "*[Substituído em <data>: …]*" e ficam como histórico. Um item que aparece ao mesmo tempo como encerrado e como pendente é achado bloqueante.
- **Caso que a regra manda registrar entra na hora.** Se uma regra do doc diz onde registrar um caso (por exemplo, uma regra de parada que manda pôr cada caso nas Pendências), crie a linha no mesmo passo em que a tabela de fatias cita o caso, com dono, estado e critério de fechamento, ligando o fechamento à revisão e à medição seguintes.
- **Efeito de fatia sem generalizar.** Uma afirmação de compatibilidade ("os limites contam pontos de código") vale só para os campos que a fatia mudou; cite as exceções que as revisões anteriores já registraram.

## Relatório final

- Escreva-o antes de iniciar a revisão, para que entre no manifesto.
- Tire as contagens (documentos, tarefas, links) de script, não de memória.
- Use o vocabulário de status do modelo do pacote, por exemplo "concluída" ou "parcial". Nada aparece como testado ou aprovado sem evidência.
- Siga os vínculos de bloqueio na ordem das próximas tarefas.

## Depois de cada correção

Busque no cofre inteiro o valor ou a frase antiga, inclusive nas notas de pesquisa e no relatório. Depois, rode a conferência de links (skill `obsidian`, `scripts/check_md_links.py`). As rodadas de revisão seguem a skill `codex`, seção "Read-only cross-family review of files (Windows)". Não edite o corte nem um documento que ele cita enquanto a revisão lê, porque o revisor confere cada arquivo pelo sha.

**Conferência presa ao sha do doc.** Um catálogo de fontes que grava o sha do doc (`dd_sha256` num `fontes.json`) fica inválido a cada edição, e o conferidor reprova o corte. Guarde o catálogo anterior, rode o gerador do pacote e só depois o conferidor, com os argumentos da linha de uso do script. Se o catálogo pode guardar números de linha do doc, edite sem mudar a contagem de linhas. Refaça o `SHA256SUMS` no formato que ele já tem antes de lançar o revisor.

**Ajuste por script.** Copie cada âncora da linha real do doc (`grep -n`), não da memória: uma linha de tabela pode ter uma coluna vazia antes do texto lembrado (`| — | Fase C |`). Valide todas as âncoras em memória, uma ocorrência de cada, antes de gravar qualquer arquivo, backup incluído: um backup gravado antes de a validação falhar faz a guarda "backup já existe" recusar a nova execução, e ele precisa de `cmp` e remoção à mão. Grave em LF e registre o sha antes e depois num `ajustes_hermes_<etapa>.json`.
