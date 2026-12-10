# Checking whether an Orca marketplace plugin copies a local one

Use when the user asks if an official/community Orca plugin (theme etc.) duplicates a locally built one, or wants authorship claimed.

1. Local plugin: find its folder (`orca plugin list` shows `local.<id>` / dev). Read `orca-plugin.json` and the theme JSON; file mtimes give the creation date.
2. Marketplace metadata is offline in `%APPDATA%/Orca/plugins-data/marketplaces/`: `sources.json` lists catalogs (stablyai/orca-plugins = official, stablyai/orca-community-plugins = community); `snapshots/*.v2.json` hold entries (id, description, releases, repository, updatedAt). Parse with `py -3.12 -I` and search by keyword; do not print whole files.
3. Publication date of an official plugin: `gh api "repos/stablyai/orca-plugins/commits?path=plugins/<name>&per_page=100" --jq '.[-1] ...'` (last item = first commit). Compare with the local creation date: whoever came first wins; a later upstream copy is not derived from an unpublished local plugin.
4. Content: fetch the upstream theme with `gh api repos/<owner>/<repo>/contents/<path> --jq .content | base64 -d` and compare token values against the local theme. Shared token names and #000000 backgrounds are expected for any OLED theme; compare the differing values (foreground, popover, border) before concluding copy.
5. "Unverified author" in the UI usually belongs to community-catalog entries (e.g. mirrors of the official theme, whose description says so), not to the official one.
6. Official plugins cannot be claimed; options are publishing the local one to the community catalog, switching to the official one, or keeping local.
