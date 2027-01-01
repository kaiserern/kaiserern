<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.webp">
    <img src="assets/hero-light.webp" alt="A compact matte-black appliance on a dark plinth in studio light, with a single amber status LED — Muhammad Ghufroon, @kaiserern." width="880">
  </picture>
</p>

I build systems that are supposed to keep working when nobody is watching them. Right now that means a Solana execution bot with real users, a container orchestrator in Go, and bank payment integrations where one wrong byte is one wrong balance.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/status-dark.svg">
    <img src="assets/status-light.svg" alt="Live GitHub statistics for @kaiserern: public repositories, stars, forks and contributions from the last 12 months. Rebuilt daily from the API." width="880">
  </picture>
</p>

Five repositories are public, this profile included. Most of the work stays private — payment rails, internal tooling, and the rest of the Shoal platform.

## Selected systems

### Kaiser.charon
`JavaScript` · [github.com/kaiserern/Kaiser.charon](https://github.com/kaiserern/Kaiser.charon)

Telegram-driven pump.fun execution bot on Solana. Signals pass through a route allowlist, enrichment, scoring and filters before they can become a position; an LLM sits in the loop only when enabled. Three modes: `dry_run`, `confirm`, `live`. Paper fills use executable Jupiter quotes in both directions, so the PnL it prints is what execution would have given you.

A fork of [yunus-0x/charon](https://github.com/yunus-0x/charon) — reshaped in production until it needed its own home. Offline tests; no keys and no network required.

### Shoal
`Go` · [github.com/Shoal-Technology/shoal](https://github.com/Shoal-Technology/shoal)

Container orchestrator built on containerd: declarative workloads, an embedded web portal, and no Kubernetes tax for a fleet that fits on one box.

### radar-loker
`Python` · live at [radarloker.my.id](https://radarloker.my.id)

Catches fake job-interview invitations before someone travels to the address on them. Pattern detection on the letter itself, an open blacklist of broker ("calo") storefront addresses and their fake company names, and SQLite FTS5 search by street or block. Text extraction runs in the browser.

### Also public
- **[sidik](https://github.com/kaiserern/sidik)** — find out which worker failed a transaction without opening Loki.
- **[alderson-monitor](https://github.com/kaiserern/alderson-monitor)** — self-hosted SOC monitoring layer for the Alderson ONNX telemetry classifier.

## Stack

Orchestration in Go, containerd and Docker. Product in TypeScript, React, Node and PostgreSQL. Data and bots in Python, SQLite, Solana web3 and Jupiter. Payments with SNAP-style signing, HMAC-SHA512, RSA callbacks and VA lifecycle.

## How I work

- **Paper first.** No strategy number gets posted until it survives executable quotes and fees, not mark prices.
- **Tests offline.** Anything that touches a network gets a test double, so a red build means broken logic, not a bad RPC day.
- **The log wins.** When a live run loses money, the log says so in the same voice it says everything else.

---

[Kaiser.charon](https://github.com/kaiserern/Kaiser.charon) · [Shoal](https://github.com/Shoal-Technology) · [X](https://x.com/kaiserrern) · [radarloker.my.id](https://radarloker.my.id)
