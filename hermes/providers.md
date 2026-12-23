# Providers: what we run and the standard alternative

## What our configs show

Our real configs use `provider: claude-subscription-directsdk-experimental` for every Claude role. That is a **local Hermes plugin** (a "route")
that drives the installed Claude Code CLI on an existing Claude subscription instead of calling the Anthropic API with a key.
It is **optional**, it is **not shipped in this repo**, and nothing here depends on it. Without that plugin the profile opens with "Unknown provider".

The same idea exists for OpenAI: `provider: openai-codex` uses a ChatGPT subscription login (`hermes auth`), no API key in the file.

## What you should use first (standard, documented providers)

| You have | In `config.yaml` | Secret goes to |
|---|---|---|
| Anthropic API key | `provider: anthropic`, `model: claude-opus-5-6` | `ANTHROPIC_API_KEY` in the profile's `.env` |
| OpenAI-compatible API (OpenAI, a gateway, a self-hosted server) | `provider: custom` + `base_url` (check the docs for your endpoint) | the key variable your endpoint expects, in `.env` |
| ChatGPT subscription | `provider: openai-codex` | OAuth stored by `hermes auth` (never in a file you commit) |
| Several vendors behind one key | `provider: openrouter` | `OPENROUTER_API_KEY` |
| Local model (LM Studio, Ollama, vLLM) | `provider: lmstudio` or `custom` + `base_url` | none |

The full, current list of provider ids is in the comments of the stock `config.yaml` and in the Hermes docs ("AI Providers").
Run `hermes model` to pick one interactively; it writes the right keys for you.

## Janela de contexto de 1 milhão

On a Claude Code subscription route, appending `[1m]` to the model id (`claude-opus-5-6[1m]`, `claude-sonnet-5-6[1m]`) asks for the 1M-token window. Put it in `model.default` of the leader, the executor and the Claude reviewer; a session that gets the smaller window summarises itself in the middle of a long card and re-reads what it already had. With a plain API provider, follow that provider's own way of enabling the window. After a model change, confirm in a new session which window it really got (`/status`).

## Swapping providers in the templates

Every template in `hermes/` uses `provider: anthropic` (Claude role) or `provider: openai-codex` (other family). To change:

1. Decide the **family split first**: writer family (executor + OpenCode) and the family of the second reviewer on risky diffs (R2) must differ; the ordinary reviewer is at least a fresh session. Which vendors fill the two slots is yours.
2. Replace `provider:` and `model:` in `model`, `delegation`, `auxiliary.*` and `model_aliases`. Keep the *role* of each slot (see the comments).
3. If a slot cannot be filled, leave `fallback_chain: []` and let it fail loudly. We never configure a paid fallback.

## Rules we keep whatever the provider

- No API key in `config.yaml`, SOUL, skills or the repo. Keys live in `.env` / the OAuth store of each profile and are never copied between profiles.
- No paid "extra usage" or pay-as-you-go fallback unless a person turns it on by hand.
- A model name in a config is a claim, not a fact: check the active session with `/status`.
