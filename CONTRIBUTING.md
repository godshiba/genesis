# Contributing to GENESIS

Thanks for helping improve GENESIS. There are three plugins in this repo —
[`genesis`](./plugins/genesis), [`genesis-usage`](./plugins/genesis-usage) and
[`genesis-pace`](./plugins/genesis-pace) — all of them plain markdown and small
scripts, so anyone can read and fix them.

## Reporting a bug or requesting a feature

Open an issue — both forms are pre-filled to ask for what a fix actually needs:

- [Report a bug](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
- [Request a feature](https://github.com/godshiba/genesis/issues/new?template=feature_request.yml)

Please include:

- **Which plugin** — `genesis`, `genesis-usage` or `genesis-pace`.
- **Claude Code version** — output of `claude --version`.
- **Plugin version** — from the relevant `plugin.json` (e.g. genesis 1.7.1).
- **Exact steps** — the commands or skills you ran, in order.
- **Logs** — relevant output, with any secrets (API keys, tokens) redacted.

> Note: this is for bugs in **GENESIS itself**. The in-product `/genesis:issue`
> skill is different — it logs issues into *your own project's*
> `docs/registry/ISSUES.md`, not here.

## Submitting a change

1. Fork the repo and create a branch.
2. Keep changes small and focused; GENESIS is intentionally thin.
3. Run the hook test suite before opening a PR:
   ```bash
   bash tests/run.sh
   ```
4. Update the relevant `README.md` / `CHANGELOG.md` in the same change.
5. Open a PR describing the problem it solves and what you changed.

## License

By contributing you agree your work is licensed under the [MIT License](./LICENSE).
