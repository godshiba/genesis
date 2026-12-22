# Contributing to GENESIS

Thanks for helping. There are two plugins here, [`genesis`](./plugins/genesis) and
[`genesis-usage`](./plugins/genesis-usage): Markdown and a few small scripts, so
anybody can read and fix them.

## Reporting a bug or an idea

- [Report a bug](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
- [Request a feature](https://github.com/godshiba/genesis/issues/new?template=feature_request.yml)

Most useful: which plugin and version (`/plugin` shows it), `claude --version`, the
exact steps, and the output. Take out API keys, tokens and other secrets first.

A hook that spoke when it should not have, or stayed silent when it should have
spoken, is a bug, also when nothing broke. Tell us the situation.

## Submitting a change

1. Fork the repository and create a branch.
2. Keep it small. GENESIS is meant to be thin: before you add a rule, name the
   mistake it would have prevented; before you add a hook, read
   [when a hook may speak](./plugins/genesis/MASTER.md#5-when-a-hook-may-speak).
3. Run the tests. They take a few seconds:

   ```bash
   bash tests/run.sh
   ```

   If you changed what a hook prints, also run `bash tests/live.sh`. It asks a real
   session whether the text arrives and costs a few cents.
4. A bug in a hook gets a test with the situation it happened in.
5. Update the README and the changelog in the same change. The Russian and Chinese
   pages follow the English one; say so if you cannot translate.

## License

By contributing you agree your work is licensed under the [MIT License](./LICENSE).
