# Adicionar um projeto novo

Um projeto novo é: **um toml + três perfis + um board + um checkout + um cofre**. Nenhuma infraestrutura nova.

## Antes do primeiro cartão: o que já existe pronto

1. **Projetos parecidos.** Abra de 3 a 5 e anote o que fazem bem, o que falta e a licença. Aproveite ideias, não código.
2. **Partes prontas.** Liste cada parte da primeira versão e a solução madura escolhida para ela, incluindo frameworks e soluções completas: kit de interface e estilo, tabelas, formulários, gráficos, login, leitura de arquivos, templates. Anote versão, licença, última atualização e o que ainda será escrito à mão, com o motivo.
3. **Ferramentas achadas no estudo.** Toda ferramenta útil, inclusive as que os agentes usam (linhas de comando, servidores MCP), entra no plano com um destino: usada (diga em qual cartão), recusada (com o motivo) ou depois. Sem isso, o estudo lista a ferramenta, o plano a deixa de fora sem dizer por quê e nenhum cartão a cita.
4. **Só então o plano e os cartões.** A linha `Library:` de cada cartão sai dessa lista.

Escolher biblioteca cartão por cartão, uma tela de cada vez, tende a terminar em muito CSS próprio e qualidade irregular. A regra para as telas (kit pronto por padrão, código próprio só como exceção) é a TR12 das [regras da equipe](../skills/devops/regras-da-equipe/SKILL.md).

## Passo a passo

1. **Escolha a chave** (`minuscula-com-hifens`, ex. `meu-app`). Ela vira o board e o sufixo dos perfis.
2. **Gere o toml.** Ensaio (não grava): `python team/ferramentas/onboarding.py meu-app --dry-run`. Ele valida o nome, confere colisões (só leitura: `hermes profile list`, `hermes kanban boards list`), imprime o toml e os passos. Para gravar num clone: `--write-clone <pasta>`. O toml vem de `team/papeis/projeto_modelo.toml` (as linhas `#@` são ativadas e `@CHAVE@`, `@NOME@`, `@LIDER@`, `@EXECUTOR@`, `@REVISOR@`, `@CHECKOUT@`, `@STAGING@` são trocados). Ou copie `team/projetos/projeto-a.toml` à mão.
3. **Preencha o toml**: `[repositorio]` (checkout, branch de integração, `fluxo_integracao = "pr"` só se o repo está no GitHub, nada é publicado a partir da branch e o revisor tem login do `gh`), `[validacao]`, `[contexto]` (cofre), `[permissoes]`, `[verificacao]`, `[papeis.*]`, skills e o `[[elenco.papel]]` ativo. Em `[revisao].r2_caminhos` ponha os caminhos onde um bug silencioso sai caro.
4. **Crie os perfis e o board** (sem `--clone`, para não copiar `.env`):
   ```bash
   hermes profile create lider-meu-app
   hermes profile create executor-meu-app
   hermes profile create revisor-meu-app
   hermes kanban boards create meu-app
   ```
   Faça o login de cada perfil (provedor) à mão. Coloque os três perfis em `kanban.dispatch_profiles` do config raiz.
5. **Renderize** (ensaio, depois aplique):
   ```bash
   python team/ferramentas/catalogo_por_papel.py --tudo --projeto meu-app --diff
   python team/ferramentas/catalogo_por_papel.py --tudo --projeto meu-app --aplicar
   ```
   Desfazer: `--tudo --desfazer <AAAAMMDD_HHMM>`. A saída lista `ERRO` se uma skill do elenco não carrega no perfil (ausente ou desabilitada): instale-a ou tire do elenco.
6. **SOUL.** Parta dos templates `hermes/templates/SOUL.*.md` (ou dos exemplos renderizados). O bloco `elenco:inicio/fim` é do renderizador; o resto é seu e fica intacto.
7. **Cofre e abas.** Crie `Estado.md`, `Registro.md`, `PENDENCIAS.md` no cofre indicado no toml e abra as abas do `[[orca.aba]]` com `abrir_perfil.cmd/.sh`.
8. **Primeiro cartão.** Peça ao líder a menor coisa que liga e passa no CI, num cartão que anda de ponta a ponta (impl → revisão → integração) e entra sozinho. Os outros vêm depois, pequenos e lado a lado.

## Ferramentas de `team/ferramentas/`

| Ferramenta | Para quê |
|---|---|
| `catalogo_por_papel.py`, `render_papel.py` | Gera config e bloco de SOUL dos perfis a partir dos tomls. |
| `onboarding.py` | Gera o toml de um projeto novo e imprime os passos. |
| `oc_run.py` | Envelope do OpenCode (timeout, laço, recibo). |
| `retorno_oc.py` | Cron sem agente: devolve cartões estacionados a `ready`. |
| `base_do_cartao.py` | Plugin do líder: branch do cartão no `## BASE`. |
| `avisar_sessao.py`, `avisar_coordenador.py` | Recado entre sessões por cartão Kanban. |
| `religar_inscricoes.py` | Religa assinaturas de acordar ao trocar de sessão. |
| `registrar.py` | Linha datada ao fim do registro do cofre. |
| `pausas.py` | Lê `pausado` dos tomls. |
| `abrir_perfil.cmd` / `.sh` | Abre um perfil numa aba com board e variáveis Orca. |
| `caminhos.py` | Resolve caminhos por variáveis de ambiente (`ORCH_TEAM`, `ORCH_LAB`, `ORCH_PROJECTS`, `HERMES_HOME`). |

Várias ferramentas e skills citam o perfil **`workshop`** (o nosso coordenador). Crie o board do coordenador (`infra` por padrão; troque com `ORCH_INFRA_BOARD`) e ajuste o nome do perfil nas referências.

## Reconstruir o PC (a ideia, sem o snapshot)

Mantemos um `reconstruir/` privado que refaz a infra num PC formatado. Ele **não** está aqui (tem estado e perfis). A ideia, em fases, cada uma com um "confere":

1. Sistema: caminhos longos, Git, GitHub CLI, Python, Node, Docker, Obsidian, Orca.
2. Repositórios: o núcleo da equipe e os cofres (Git privado).
3. Hermes, patches locais (se houver) e CLIs; só então o provedor.
4. Dados vivos: restaurar do backup nativo (`hermes backup/import`), do snapshot diário do restic ou, no pior caso, só do Git (perde conversas, cartões e memórias).
5. Segredos: sempre com o responsável, do gerenciador de senhas; nenhum agente digita senha.

Regras que valem durante a reconstrução: o responsável decide dinheiro, contas, push e operação real; não copiar credenciais, homes ou históricos entre perfis; board explícito em toda chamada Kanban.
