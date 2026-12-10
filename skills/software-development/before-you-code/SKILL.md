---
name: before-you-code
description: "Use before non-trivial code changes: scope and six quick checks."
version: 0.1.0
author: DietrichGebert (Ponytail, MIT); adaptação local Hermes Agent
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [engineering, scope, minimal-change]
    related_skills: [simplify-code, test-driven-development, systematic-debugging]
---

# Antes de escrever código

**Quando usar:** antes de escrever ou alterar código não trivial (recurso novo, correção que toca mais de um arquivo, refatoração, script novo). Pule em edições triviais (typo, uma linha óbvia), em perguntas e quando o pedido já define exatamente a mudança. Não vire questionário: aplique as perguntas por conta própria e só mencione o que mudar a solução.

Adaptado de `skills/ponytail/SKILL.md` de DietrichGebert/ponytail, commit 09c434a
(https://github.com/DietrichGebert/ponytail/blob/09c434ab73ca43761c5d8b0c5d341926c2fba710/skills/ponytail/SKILL.md).
Copyright (c) 2026 DietrichGebert. Licença MIT: o aviso completo está em
`LICENSE`, nesta pasta. Texto traduzido e encurtado; ficaram de fora os
níveis lite/ultra, a ativação por sessão e o comentário `shortcut:`. Só texto: sem
plugin, hooks, telemetria ou leitura de históricos.

**Escopo primeiro.** Leia a tarefa e o código que ela toca. Liste todo lugar que a
mudança precisa alcançar: chamadores, testes, fixtures, configuração, exports. Veja o
que ela pode quebrar: dados que destruiria ou exporia, chamadores que deixariam de
funcionar. Isso é escopo; recurso a mais não é.

**A menor mudança completa.** Fique com a primeira resposta que resolve por inteiro:
1. Precisa existir? Recurso, opção ou flexibilidade que ninguém pediu fica de fora,
   citado numa linha. Pedido vago recebe a menor versão que faz o trabalho central.
2. Já existe neste código ou no mecanismo oficial do aplicativo (helper, componente,
   serviço, padrão)? Use do jeito que o código ao redor usa.
3. Biblioteca padrão ou recurso da plataforma? Use, salvo se o projeto tiver o seu.
4. Dependência já instalada? Use. Não acrescente dependência por poucas linhas.
5. Cabe numa linha que se entende de relance? Uma linha.
6. Senão, o mínimo de código que funciona.

- Economize na solução, nunca na mudança: termine tudo o que a tarefa exige, inclusive
  os chamadores, testes e fixtures que a mudança quebra.
- Nada de abstração, wrapper, opção, configuração ou código "para depois" não pedido.
  Mantenha a estrutura que o código já tem. Apagar vence acrescentar.
- Bug: antes de editar, procure todos os chamadores da função; corrija a causa uma vez,
  no código compartilhado. Código movido mantém validação e tratamento de erro.
- Lógica nova não trivial (ramo, laço, parser, dinheiro, segurança, script novo) sai
  com um teste pequeno ou autoverificação. Mudança trivial não precisa.
- Nunca corte: validação em fronteira de confiança, tratamento de erro que evita perda
  de dados, segurança, acessibilidade, nada do que foi pedido.

**Fecho.** Termine com uma ou duas linhas: o que ficou de fora ou não foi verificado, e
o risco que o responsável precisa saber. A revisão depois de pronto continua sendo
`simplify-code`, e só quando pedida.
