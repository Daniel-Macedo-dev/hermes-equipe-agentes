# Checklist de qualidade dos requisitos: <UNIDADE>

<!-- Adaptado do comando `checklist` do GitHub Spec Kit (MIT): "testes unitários do texto da spec". Para entregas da faixa grande, este checklist já existe dentro da `design-doc` (passo 2, "feche o que o grill acharia de graça"); use aquele e não repita. -->

**Spec:** <link e versão>  ·  **Revisor (sem contexto):** <subagente / rodada>  ·  **Data:** AAAA-MM-DD

**Regra de dono:** quem escreveu a spec **não marca**. O revisor sem contexto marca `[x]` só quando o critério de qualidade do **texto** está satisfeito. `[x]` não diz que o código está pronto. Item que depende de decisão ainda aberta fica `[ ]` com a razão ao lado. Exceção aceita pelo líder: escreva `[~]` e o motivo.

**O que este checklist não é:** não confere se o sistema funciona ("verifique que a tela abre", "teste o clique"). Cada item pergunta se o **requisito está bem escrito**: "Está definido…?", "Dá para medir…?", "É coerente com…?".

## Completude
- [ ] CHK001 Cada comportamento citado na seção 1 tem pelo menos um RF? [Completude]
- [ ] CHK002 Estão descritos os estados de erro, vazio e em andamento do que a entrega mostra ou grava? [Cobertura]
- [ ] CHK003 Há RF para o que acontece quando a operação falha no meio (desfazer, repetir, avisar)? [Borda]
- [ ] CHK004 O fora de escopo lista o que alguém razoável esperaria dentro? [Completude]

## Clareza e medida
- [ ] CHK005 Todo RF tem verbo, objeto e número ou condição observável? [Medida]
- [ ] CHK006 Nenhum adjetivo ("rápido", "simples", "seguro", "claro") ficou sem critério? [Ambiguidade]
- [ ] CHK007 Dá para dizer, só com a spec, se o RF-nn passou ou falhou? (por amostragem de pelo menos 3 RF) [Medida]
- [ ] CHK008 Os textos que o usuário lê estão escritos por extenso ou têm regra para serem escritos? [Clareza]

## Consistência
- [ ] CHK009 O mesmo conceito tem o mesmo nome em toda a spec? [Consistência]
- [ ] CHK010 Nenhum RF contradiz outro RF, uma premissa ou o fora de escopo? [Conflito]
- [ ] CHK011 Os números (limites, prazos, contagens) são os mesmos em todas as seções? [Consistência]

## Cobertura e rastreio
- [ ] CHK012 Os cenários cobrem o caminho principal, uma alternativa, um erro e uma recuperação? [Cobertura]
- [ ] CHK013 As dependências e suposições estão nomeadas (módulos, dados, decisões do responsável já tomadas), com fonte? [Dependência]
- [ ] CHK014 Pelo menos 80% dos itens acima apontam para uma seção ou RF da spec? [Rastreio]
- [ ] CHK015 Não sobrou `[PERGUNTA]`, TODO nem "a definir"? [Marcas soltas]

## Fronteira com o "como"
- [ ] CHK016 A spec não prescreve tecnologia, classe, SQL nem arquitetura (isso é do design doc)? [Altura]
- [ ] CHK017 Nenhum RF está tão genérico que o implementador teria de escolher o comportamento? [Decisão deixada ao implementador]

## Resultado

| Itens | Marcados `[x]` | `[~]` | `[ ]` |
|---|---|---|---|
| 17 | | | |

**Itens `[ ]` e ação:** <item → corrigir RF-nn | pergunta nova | pendência com dono>
