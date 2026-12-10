# team/: o núcleo da equipe

Esta pasta é o "núcleo" que rodamos como um repositório Git só de texto (sem segredos). Em uso real, ela é a raiz do seu clone (`nucleo/`, `papeis/`, `projetos/`, `ferramentas/` lado a lado).

| Pasta | Conteúdo |
|---|---|
| `nucleo/` | Regras do time. Leia nesta ordem: `papeis.md` → `contrato_cartao.md` (+ `_detalhe`) → `estados.md` → `revisao_integracao.md` → `retomada.md` → `glossario.md`. `rubrica_visual.md` e `testes.md` são auxiliares; `skills_por_tipo.json` guarda os pins por tipo de cartão. |
| `papeis/` | `padrao.toml` (config por papel), `elenco_padrao.toml` (cast padrão), `projeto_modelo.toml` (template de projeto) e `soul/{lider,executor,revisor}.md` (blocos base de SOUL). |
| `projetos/` | O registro: um toml por projeto. Exemplos: `projeto-a.toml`, `projeto-b.toml`. |
| `ferramentas/` | Renderizador de perfis, onboarding, `oc_run.py` (exige um `preparar_oc.py` que **não está incluído**: você fornece), retorno por cron, avisos, registro no cofre. Lista em [../docs/novo-projeto.md](../docs/novo-projeto.md). |

Visão geral do funcionamento: [../docs/modelo-da-equipe.md](../docs/modelo-da-equipe.md). Diagrama: [../docs/arquitetura.png](../docs/arquitetura.png).

Notas:
- Muitos arquivos de `nucleo/` mantêm o português original (marcadores como `ESTADO VIGENTE`, `Pendências vigentes`, `RETOMAR`). O que é lido por agentes (cartões, SOULs, skills) está em inglês.
- Referências a arquivos que não publicamos aparecem como `[private evidence, not published]` ou "(not published in this repo)".
- Ferramentas que citam um painel de equipe local ou um rastreador externo foram adaptadas: o campo `tracker` do toml é só um prefixo de título.
- `ferramentas/pre_revisao.py`, `portoes.py` e o painel não foram publicados (estavam ligados a projetos privados).
