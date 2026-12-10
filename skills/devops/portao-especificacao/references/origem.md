# Origem, atribuição e licenças

Rascunho de (unidade U-SPEC do lote de posts). Nada foi instalado e nenhum código externo foi executado. Rótulos: **[LIDO]** = arquivo aberto na cópia em quarentena; **[INFERIDO]** = conclusão desta unidade.

Quarentena (clones rasos, só leitura): `<LAB_ROOT>/lab/lote-<stamp>/U-SPEC/`.

## 1. GitHub Spec Kit

- **Pin:** tag `v1.2.5`, commit `4572a67fe0e72a6837e2d7bb0fda875bc41482e5` (`git rev-parse HEAD` confirmado na quarentena). [LIDO]
- **Repositório:** https://github.com/github/spec-kit
- **Licença:** MIT, "Copyright GitHub, Inc." (`LICENSE` da cópia lida). [LIDO]
- **O que foi aproveitado (ideias e estruturas, reescritas em português e para esta oficina):**
  - `templates/commands/specify.md` e `templates/spec-template.md`: seções obrigatórias (cenários, requisitos testáveis `FR-nnn`, critérios de sucesso mensuráveis, premissas), regra "o quê, não o como", máximo de 3 marcas de dúvida e "dúvida de escopo pesa mais que dúvida técnica". Virou `templates/spec.md`.
  - `templates/commands/clarify.md`: taxonomia de lacunas, teto de 5 perguntas, prioridade por impacto x incerteza, pergunta como frase completa com recomendação, respostas gravadas na spec e RF corrigido no lugar. Virou `templates/perguntas-clarify.md`.
  - `templates/commands/checklist.md` e `templates/checklist-template.md`: "testes unitários do texto da spec", dimensões (completude, clareza, consistência, cobertura, mensurabilidade), proibição de itens que testam o código, rastreio mínimo de 80%, e regra de que `[x]` é do revisor. Virou `templates/checklist-requisitos.md`.
  - `templates/commands/analyze.md`: passadas de cobertura (requisito sem tarefa, tarefa sem requisito) e de deriva de termos. Virou `templates/matriz-cobertura.md`, com o **cartão** no lugar da "tarefa".
  - Ideia de "cerimônia proporcional ao tamanho" (classificador por arquivos, contrato novo e ambiguidade) vem do `orch-pipeline` do ECC, não do Spec Kit (parte ECC). [LIDO]
- **O que não foi aproveitado, de propósito:**
  - `constitution`: o papel é do `AGENTS.md`, do SOUL e do toml do projeto.
  - `plan`, `research.md`, `data-model.md`, `contracts/`: é a `design-doc`.
  - `tasks`, `tasks.md`, `taskstoissues`: seriam um segundo sistema de tarefas (o plano é do tracker; a fila, do Kanban).
  - `implement` e `converge`: o executor e o revisor de outra família já existem no ciclo do líder.
  - O CLI `specify`, as integrações (a do Hermes grava skills globais `speckit-*`, e o uninstall apaga todas), `.specify/`, `specs/` e os hooks de extensão.
- **Ressalva de método** (parecer interno, §2): os portões do Spec Kit são instruções de prompt, não verificação mecânica. O valor para nós está nas listas de perguntas e nas passadas, não na execução automática. [LIDO]

### Texto da licença MIT (a manter junto das partes adaptadas)

```
MIT License

Copyright GitHub, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 2. Google Elephant-Goldfish Model (EGM)

- **Pin:** tag `v0.1.1`, objeto da tag `0c00c16fcae1c0985c2faeaaf4f651ac529f2ddf` (: comprehension, style e synthesizer copiados sem alteração; o 9º revisor `inventive_catalyst.md` não entrou, fica como decisão em aberto). Antes: v0.1.0 `b3a35956…`. [LIDO]
- **Repositório:** https://github.com/google/elephant-goldfish-model
- **Licença:** Apache-2.0 (`LICENSE` da cópia lida, texto padrão; a pasta não tem arquivo `NOTICE`). O README diz "This is not an officially supported Google product". [LIDO]
- **O que foi aproveitado (ideia, sem copiar arquivo):**
  - **Elefante e peixe-dourado:** quem tem o contexto escreve; revisores **sem o histórico da conversa** leem só o documento e o material que ele cita (`README.md` e `skills/egm_review/SKILL.md`, seção Delegation). Se o ambiente não cria subagente novo, "a review in the same context is not a Goldfish review" (mesma seção). Virou o passo 5 ("explique de volta"), com `delegate_task`.
  - **Persona de compreensão** (`agents/comprehension.md`): leitor ingênuo que sinaliza termo não definido, pré-requisito suposto e explicação vaga, com gravidade Blocker, Major ou Nit.
  - **Persona de prontidão** (`agents/implementation_readiness.md`) e `resources/document_standards/implementation-readiness-standard.md`: a "regra de zero decisão". O plano **falha** se o implementador precisa escolher comportamento ou desenho; passa se um engenheiro competente, sem contexto, produz o resultado certo de primeira. Virou o critério de passagem do passo 5.
  - `resources/document_standards/re-implementation-standard.md`: "regra de zero suposição" (valores padrão, tratamento de erro e formatos explícitos).
  - **Postura:** critique primeiro, sem elogio por padrão (`skills/egm_review/SKILL.md`, restrições de execução). Está no prompt do passo 5.
  - **Limite de re-auditoria** (`egm_review`: "no máximo 1 re-auditoria por estágio"): aqui são 2 rodadas, para casar com o teto de `max_rodadas_correcao = 2` do toml do projeto.
- **O que não foi aproveitado:**
  - O plugin em si (`claude plugin install`, `codex plugin add`, `agy plugin install`), os comandos `/egm-*` e os 9 agentes: não foi instalado nada.
  - A cadeia completa de 5 estágios de revisão, o `egm-synthesizer` e os relatórios `*_report.md`. Três lentes de prosa e seis relatórios por spec são pesados para uma unidade de cartão.
  - A regra "o responsável decide a arquitetura sem recomendação" do `egm-draft`: aqui o consultor orienta e o líder decide (`grill-me`).
- **Observação:** não há critério chamado "go/no-go" no repositório (busca por `go/no-go` e `no-go`, sem resultado). O critério equivalente é o dos "standards": passa se um leitor sem contexto produz o resultado certo sem adivinhar. [LIDO]
- **Se um dia texto do EGM for copiado** (e não só a ideia), a Apache-2.0 exige: cópia da licença, aviso de que o arquivo foi modificado, manutenção dos avisos de copyright e do `NOTICE`, se houver. Hoje nada disso se aplica porque os textos foram escritos aqui.

## 3. O que já existia na oficina e não foi copiado

Ponteiros em vez de cópia:
- `design-doc` (skills compartilhadas): já incorporou ideias de `clarify`, `checklist` e `analyze` em (passo 2, "feche o que o grill acharia de graça"), mais o protótipo `conferir_cobertura_dd.py`.
- `grill-me`: regras de quem responde (responsável x consultor), filtro de perguntas e o grill por consultor.
- `kanban-leader-cycle` (equipe/skills-base): onde o portão entra, antes do grafo de cartões.
- `nucleo/contrato_cartao.md`: o corpo do cartão e os ids de Aceite (I-, D-, J-) que a matriz alimenta.

## Revisores do Elephant-Goldfish copiados sem alteração

- **Origem:** `google/elephant-goldfish-model` v0.1.1 (tag `0c00c16f…`; de 3 arquivos em; os demais iguais à v0.1.0 `b3a35956…`), pasta `agents/`.
- **Arquivos:** os 8 de `references/egm-revisores/` (comprehension, design_critic, structural, style, implementation_readiness, codebase_details, zoom_out e synthesizer), iguais ao original. Não entrou o `bootstrap_orchestrator.md`, que serve a outro fluxo.
- **Licença:** Apache-2.0. O texto completo está em `references/egm-revisores/LICENSE-Apache-2.0.txt`.
- **Adaptação:** fica só no `SKILL.md`, que diz como chamá-los pelo `delegate_task` do Hermes no lugar do plugin.

## Acréscimos da avaliação completa do Spec Kit

- **Decisão:** usar só o método, sem o CLI `specify`. Ver `[private evidence, not published]` §6–7.
- **`references/speckit/analyze.md`:** o comando `analyze` do Spec Kit v1.2.5, commit `4572a67fe0e72a6837e2d7bb0fda875bc41482e5`, como o CLI o gera para o OpenCode, sem alterações. Licença MIT em `references/speckit/LICENSE-MIT.txt`.
- **O que entrou na skill:**
  - as seis passadas com gravidade;
  - a regra de nenhum cartão sem RF e nenhum RF sem cartão;
  - o prefixo da unidade nos IDs (issues #4065 e #4164);
  - a checagem de "concluído sem código", que é só a ideia da extensão `verify-tasks`, sem o código dela.
- **O CLI v1.2.5** fica só no laboratório (`lab/lote-<stamp>/U-SPECKIT`), para comparar os templates quando sair versão nova.
