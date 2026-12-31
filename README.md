# FOX Runtime

FOX Runtime is a NOVA runtime project. This repository currently contains the source snapshot fox-runtime.zip; it is not yet represented as a conventional source tree or a verified installable release.

## Current status

- Source archive: [fox-runtime.zip](./fox-runtime.zip)
- Build/install status: not yet verified from a reproducible clean checkout.
- Release artifacts: no versioned release is asserted by this repository.
- Fleet integration: Fleet should link to the product page and this repository until a tested release is published.

## What this repository is for

The runtime archive is the authoritative input for the next source review. The archive inspection workflow lists every member and publishes a review artifact without executing its contents. After review, maintainers should promote the actual source files into a documented source tree, identify the supported runtime and platforms, add dependency manifests, define a stable CLI/API contract, and provide smoke tests.

## Validation workflow

Open a pull request or push an archive change to run **Inspect and package source archive**. The workflow validates the ZIP, rejects absolute paths and parent-directory traversal, extracts files into a temporary inspection directory, uploads the inventory and extracted snapshot as an Actions artifact, and never executes archive contents.

## Planned source layout

Once the archive has been reviewed, use a conventional layout appropriate to the discovered implementation: src/ for maintained runtime source, tests/ for unit and integration tests, docs/ for architecture/API/configuration/operations, examples/ for runnable examples, and pyproject.toml or an equivalent dependency manifest. Do not create empty placeholders or claim a CLI exists until the implementation is confirmed.

## Security and release requirements

Review licenses and third-party dependencies before promotion. Never commit secrets, tokens, kubeconfigs, or customer data. Pin dependencies and run static analysis plus tests in CI. Publish checksummed, versioned assets only after clean-build and smoke-test success. Keep the NOVA Fleet catalog honest about prototype/source/build/release status.

## Related NOVA resources

- [NOVA Fleet](https://fleet.novacode.win/)
- [NOVA Systems catalog](https://fleet.novacode.win/systems/)
- [NOVA resource library](https://github.com/ebk1996/stackBlitz)
- [FOX Runtime source repository](https://github.com/ebk1996/fox_runtime)
