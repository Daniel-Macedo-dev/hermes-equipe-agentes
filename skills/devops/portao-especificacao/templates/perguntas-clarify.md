# Perguntas de esclarecimento: <UNIDADE>

<!-- Adaptado do comando `clarify` do GitHub Spec Kit (MIT): taxonomia de lacunas, teto de 5 perguntas e prioridade por impacto x incerteza. Aqui o líder responde com o consultor; só o reservado ao responsável vai a ele. -->

## 1. Varredura (use como lista, não precisa entregar a tabela)

Para cada categoria, marque Claro, Parcial ou Faltando na spec. Cada Parcial ou Faltando é candidata a pergunta, **exceto** se a resposta não mudaria a implementação nem a prova, ou se for escolha de como programar (isso é do design doc).

- **Escopo e comportamento:** objetivo de quem usa; o que está fora; papéis diferentes.
- **Dados:** entidades, identidade, estados e transições, volume.
- **Fluxo e interface:** jornadas principais; estados de erro, vazio e carregando; acessibilidade e idioma.
- **Não funcional:** desempenho, limites, recuperação, o que se registra no log, segurança e privacidade.
- **Integração:** serviços ou módulos vizinhos e o que acontece quando falham; formatos.
- **Bordas e falhas:** cenários negativos, repetição, ação já em andamento, conflito.
- **Restrições e alternativas rejeitadas.**
- **Termos:** o mesmo conceito com dois nomes; termo que ninguém definiu.
- **Sinal de conclusão:** critério que não dá para testar; "pronto" sem medida.
- **Marcas soltas:** TODO, `[PERGUNTA]`, adjetivo sem número.

## 2. Fila (no máximo 5; 3 na faixa média)

Ordene por impacto x incerteza. Antes de incluir, confira se a nota de rumo, o plano, o design doc ou o código já respondem; se respondem, registre a resposta com a fonte e **não** pergunte.

| # | Pergunta (frase completa, termina em `?`) | Por que importa (1 frase) | Recomendação | Quem decide | Estado |
|---|---|---|---|---|---|
| Q1 | | | | D = responsável · L = líder + consultor | aberta / respondida |

**Quem decide:**
- **D:** gasto ou cobrança; contas e dados pessoais; publicação ou push; operação real; mudança de rumo ou de uma decisão já tomada. Mensagem curta, em português simples, recomendação em primeiro lugar, uma ação por resposta.
- **L (líder + consultor):** todo o resto (comportamento, escopo técnico, limites, textos). Decida, registre o motivo e mostre na entrega para o responsável vetar.

Passou de 5? A sexta em diante vira **premissa** (se a escolha é segura) ou **pendência com dono e prazo**. Nunca fica em silêncio.

## 3. Registro (cole na seção "Esclarecimentos" da spec)

```markdown
### Sessão AAAA-MM-DD
- Q1: <pergunta>? → R: <resposta literal> (por: o responsável | líder + consultor; fonte: <citação ou arquivo:linha>) → afeta <UN>:RF-xx
```

Resposta do responsável em texto livre: cite literalmente, não resuma.

## 4. Depois de cada resposta

- [ ] O RF afetado foi **reescrito no lugar**, sem sobrar a frase antiga.
- [ ] O termo é o mesmo em todas as seções (se mudou: `(antes: "<termo>")` uma vez).
- [ ] Há uma linha de registro por resposta, e no máximo 5 no total.
- [ ] Nenhuma pergunta feita ao responsável já estava respondida nas fontes.
- [ ] O que sobrou das categorias Parcial/Faltando está declarado: premissa, pendência ou "não muda a prova".
