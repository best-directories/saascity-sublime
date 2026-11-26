# SaaSCity Launch Readiness for Sublime Text

Sublime Text 4 plugin for **[SaaSCity](https://saascity.io)** — audit any SaaS or AI homepage across 16 technical, Open Graph, and SEO launch readiness checks, browse verified free/dofollow launch directories by Ahrefs Domain Rating (DR), and verify your Featured on SaaSCity badge directly from the Command Palette.

Powered by SaaSCity's keyless Streamable HTTP **Model Context Protocol (MCP)** endpoint ([saascity.io/mcp](https://saascity.io/mcp)) using only Python's standard library (`urllib.request`) — zero external dependencies and no API key required.

- **Homepage:** [https://saascity.io](https://saascity.io)
- **MCP API Documentation:** [https://saascity.io/mcp](https://saascity.io/mcp)
- **Free Web Launch & SEO Tools:** [https://saascity.io/free-tools](https://saascity.io/free-tools)
- **Best SaaS Directories Benchmark:** [https://saascity.io/best-saas-directories](https://saascity.io/best-saas-directories)

## Commands (Command Palette)

Open the Command Palette (`Cmd+Shift+P` on macOS / `Ctrl+Shift+P` on Windows & Linux) and type `SaaSCity`:

1. **`SaaSCity: Check Homepage Launch Readiness`** — Runs a 16-point pre-launch audit (HTTPS, `noindex`, `<title>`, meta description, `og:image`, X card, canonical, viewport, `<h1>`, JSON-LD, `robots.txt`, sitemap, response time, and SSR HTML) and opens a clean Markdown report tab.
2. **`SaaSCity: Recommend Free & Dofollow Launch Directories`** — Queries SaaSCity's 1,600+ startup, SaaS, and AI launch directory dataset filtered for free/freemium verified `dofollow` directories.
3. **`SaaSCity: Verify Featured Badge on URL`** — Checks whether the Featured on SaaSCity badge is live on a URL and provides the HTML snippet if missing.

## Configuration

Customize `api_base_url`, `default_url`, or `timeout_seconds` via **Preferences → Package Settings → SaaSCity Launch Readiness → Settings** (or `Preferences: SaaSCity Settings` in the Command Palette).

## License

MIT — see [LICENSE](LICENSE).
