# Achados técnicos recorrentes nos grills e nas revisões

Classes de bloqueante que revisores de outra família acharam, com contraexemplo executado, em designs e implementações de proteção, de protocolo, de contrato e de regressão.

Passe a lista no rascunho, antes de lançar o grill, e ponha-a no contexto do escritor de cada fatia: cada classe fechada antes poupa uma rodada. Para cada item que se aplica, o doc declara a regra e o teste que a prova. Teste cada classe com recusas pela interface real (falhar fechado), não só com o caso feliz.

## Proteção que falha fechada

- **Siga a leitura até o armazenamento.** Uma validação que falha fechada não protege se o leitor abaixo dela devolve o mesmo valor para a linha ausente e para o payload `null`, como em `json.loads(row) if row else default`. Nesse caso o registro corrompido vira ausência, é sobrescrito e a ação passa. Uma decodificação fora do `try` vira o erro genérico, sem o código tipado e sem o `retry_at`.
  - **Desenho:** distinga a ausência física do payload presente. Decodifique dentro do `try`, com JSON estrito (`parse_constant` recusando NaN e Infinity, `object_pairs_hook` recusando chave duplicada), e nunca sobrescreva o registro inválido.
  - **Teste:** `null`, JSON malformado, NaN, tipo errado e chave extra, até a resposta HTTP completa. Os bytes do registro ficam preservados e nada mais acontece: nenhuma metadata, nenhum ciclo, nenhum Job e nenhuma emissão.
  - **Inventário dos leitores:** liste todos os que leem o registro, inclusive os genéricos que copiam os valores crus de todos os registros (helpers de teste, exportadores). Uma tabela montada pelo nome do registro deixa esses de fora.
- **Decisão sobre tudo o que foi avaliado.** Uma regra de congelamento ou aprovação que lê só os itens admitidos deixa passar um erro de observação num item descartado. O agregado dos erros cobre todos os itens avaliados e fica gravado, e a decisão o recalcula.
- **Código de recusa até a saída visível.** Uma recusa com código próprio que passa por uma camada que agrega (complemento, lacuna, log) costuma chegar como código genérico. Teste cada código de ponta a ponta, da recusa até o que o usuário lê e a releitura persistida.
- **Proteção global sem isenção por rota.** Para cada rota que poderia escapar (aquisição direta, outro provedor, modo de teste), declare um cenário que exercite essa rota durante a proteção e uma mutação que a isente.
- **Cache de permissão: a recusa vence enquanto válida.** Com leituras concorrentes, a última a terminar não pode trocar uma recusa já publicada por uma permissão atrasada. Teste conclusões fora de ordem de forma determinística.
- **O teste concorrente prova o que diz.** Ele exige:
  - o relógio controlado;
  - as duas threads concluídas e os dois resultados;
  - o motivo explícito da recusa;
  - a contagem exata do que foi persistido.

  Contar só um retorno e um registro não prova "exatamente um".

## Contratos, fixtures e mutações

- **Recusa pertinente.** O teste exige o código, o local e o tipo do erro. Um teste que aceita qualquer `ValidationError` ou qualquer 409 não detecta a mutação que troca uma recusa por outra (fail-closed-tests §6).
- **Vínculo sem regra não tem mutação.** Mutações mortas cobrem só as regras que o escritor escreveu. Mapeie cada vínculo e cada domínio do doc para a regra e a mutação que os provam; os que faltam são os bloqueantes da revisão. Os que mais escapam (fail-closed-tests §5 e §12):
  - campos que registram o mesmo fato, iguais entre si. Um vínculo gravado se compara com a projeção da fonte pelas chaves declaradas, porque a fonte tem campos a mais;
  - índice dentro da janela antes de classificar o estado;
  - tipos exatos na prova de equivalência com a SPEC.
- **Eventos na ordem do tempo.** Um construtor de fixture que aplica um tipo de evento inteiro antes do outro (tipo de evento A antes do tipo B) erra quando os tipos se intercalam, e o oráculo herda o erro sem nenhum teste vermelho (fail-closed-tests §12).

## Universo de regressão

- **Fecho transitivo, não grep de construtor.** O grep dos construtores perde os testes que chegam ao código por helpers definidos em outros arquivos de teste.
  - Calcule o fecho pela AST (imports e aliases), a partir dos módulos-semente.
  - Confirme o fecho com uma sonda dinâmica em staging, que registra por teste as chamadas afetadas.
  - Audite os testes que continuam verdes, procurando recusas mascaradas.
- **Sem cardinalidade fixa.** O aceite não fala em "os N arquivos": o conferidor compara o fecho calculado com a lista do doc. Ele tem autoteste: tirar um arquivo da lista faz a conferência falhar, e um consumidor indireto sintético é detectado. O autoteste inclui também uma carga dinâmica de alvo variável ao lado de uma string compatível na mesma função: casar pela string esconde a carga.

## Parsers e respostas de rede

Estas classes aparecem em todo leitor de formato textual vindo da rede. Aplique a mesma receita a cada leitor: recaptura literal da fonte, parser estrito, e teste que falha fechado.
- **Curingas em regex:** traduzidos para uma regex com `.*`, eles retrocedem exponencialmente. Case por segmentos, com cota de trabalho e teste adversarial com limite de tempo.
- **Branco genérico:** `strip()`, `split()` e `splitlines()` consomem espaços e quebras Unicode que a gramática trata como dado. Tire só o branco da gramática.
- **Resposta incompleta:** um 206, um Content-Length divergente, um chunked truncado ou um corpo sem enquadramento não vira regra nem entra no cache. O decoder do `http.client` tolera chunked truncado, então a prova sai dos bytes crus. Cancelamento ou prazo durante a leitura não publica nada, e o prazo conferido antes de cada leitura não limita o tempo dentro dela.
- **Norma contra recusa própria:** recusar o arquivo inteiro por uma linha que a norma manda ignorar contraria o MUST. O parser segue a norma; a recusa mais restrita do produto vem depois, declarada como escolha dele.
- **Fim dos cabeçalhos:** o `http.client` aceita EOF como fim dos cabeçalhos, então um cabeçalho truncado vira uma resposta completa. Exija a linha vazia final; um leitor estrito como o h11 só entrega a resposta depois dela.
- **Normalização silenciosa do leitor estrito:** o h11 junta obs-fold ao campo anterior sem erro. Liste o que a biblioteca normaliza e recuse antes o que o produto proíbe.
- **Prazo e cancelamento na rede:** um supervisor em outra thread perde o socket quando a resposta traz `Connection: close` e durante o handshake TLS. Mantenha o socket num laço de um só thread, não bloqueante, com `select` curto e a guarda antes e depois de cada espera. Declare e meça o que fica de fora: o resolvedor de DNS do sistema e a chamada TLS em curso.
- **Biblioteca estrita não é gramática estrita:** o h11 aceita octetos de controle (0x01) nos valores e na razão do status, e normaliza obs-fold também nos trailers. Valide os bytes crus da linha de status e de cada campo, inclusive os trailers, contra a gramática da RFC, sem depender da biblioteca.
- **Validação pulada por retorno antecipado:** um 100 que continua direto, um redirect ou 404 que retorna antes da conferência de `Transfer-Encoding` com `Content-Length`, ou uma permissão publicada antes dos trailers deixam passar o que a validação comum recusaria. Passe cada evento de resposta por uma única função de validação antes de qualquer decisão, e teste a matriz classe de status × violação, também depois de um salto.
- **Precedência do sinal no portão inteiro:** uma recusa já em cache não pode vencer o cancelamento ou o prazo que chegou durante a consulta. Envolva o portão num só ponto que confere o sinal na entrada, depois do lock, depois da leitura do cache e em toda saída, inclusive as exceções, fora dos blocos que convertem `OSError`. Teste o sinal sob o lock com cada decisão em cache.
- **Troque a classe de solução quando os furos se repetem:** se grills seguidos acham furos no mesmo leitor tolerante, compare as alternativas com um protótipo sobre os mesmos casos adversariais antes de endurecer de novo. Num leitor HTTP, o `http.client` endurecido passou em 12 de 20 casos, e o h11 com um laço de rede de um só thread em 20 de 20.

## Código portado

- **Achado no código portado vale para a origem.** Quando o grill acha um defeito numa lógica copiada de outro artefato (os scripts de uma medição, por exemplo), procure o mesmo padrão na origem e nos outros consumidores dela. Registre o achado no cartão de cada um antes do próximo uso.
- **Origem pinada:** se a origem é pinada, corrija no consumidor, trocando a função em memória e com teste diferencial contra a original, em vez de editar o arquivo pinado.
