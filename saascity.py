import sublime
import sublime_plugin

from .mcp_client import SaaSCityMCPError, call_mcp_tool, format_readiness_report


def _settings():
    return sublime.load_settings("SaaSCity.sublime-settings")


def _show_report(window, title, content):
    def _render():
        view = window.new_file()
        view.set_name(title)
        view.set_scratch(True)
        view.assign_syntax("Packages/Markdown/Markdown.sublime-syntax")
        view.run_command("append", {"characters": content, "force": True})

    sublime.set_timeout(_render, 0)


class SaascityCheckLaunchReadinessCommand(sublime_plugin.WindowCommand):
    """Audits any homepage across 16 technical, SEO, and Open Graph checks via SaaSCity MCP."""

    def run(self):
        default_url = _settings().get("default_url", "https://")
        self.window.show_input_panel(
            "Homepage URL to audit:",
            default_url,
            self._on_done,
            None,
            None,
        )

    def _on_done(self, url):
        target = (url or "").strip()
        if not target or target == "https://":
            return
        sublime.status_message("SaaSCity: Auditing {}...".format(target))
        sublime.set_timeout_async(lambda: self._fetch(target), 0)

    def _fetch(self, target):
        s = _settings()
        base_url = s.get("api_base_url", "https://saascity.io")
        timeout = int(s.get("timeout_seconds", 30))
        try:
            res = call_mcp_tool(base_url, "check_launch_readiness", {"url": target}, timeout=timeout)
            report_md = format_readiness_report(res.get("structured"), res.get("text", ""))
            _show_report(self.window, "SaaSCity Audit: {}".format(target), report_md)
        except SaaSCityMCPError as exc:
            sublime.error_message("SaaSCity Launch Readiness failed:\n{}".format(exc))


class SaascityRecommendDirectoriesCommand(sublime_plugin.WindowCommand):
    """Fetches curated free & dofollow SaaS, AI, and Developer launch directories."""

    PRODUCT_TYPES = [
        ["saas", "SaaS Tools & B2B Web Apps"],
        ["ai", "AI Products, Agents & LLM Tools"],
        ["devtools", "Developer Tools, APIs & Open Source"],
        ["any", "All Startup & Software Categories"],
    ]

    def run(self):
        self.window.show_quick_panel(self.PRODUCT_TYPES, self._on_select)

    def _on_select(self, index):
        if index < 0:
            return
        product_type = self.PRODUCT_TYPES[index][0]
        sublime.status_message("SaaSCity: Loading {} launch directories...".format(product_type))
        sublime.set_timeout_async(lambda: self._fetch(product_type), 0)

    def _fetch(self, product_type):
        s = _settings()
        base_url = s.get("api_base_url", "https://saascity.io")
        timeout = int(s.get("timeout_seconds", 30))
        try:
            res = call_mcp_tool(
                base_url,
                "find_launch_directories",
                {
                    "link_type": "dofollow",
                    "pricing": "free_or_freemium",
                    "min_dr": 30,
                    "limit": 25,
                },
                timeout=timeout,
            )
            structured = res.get("structured") or {}
            dirs = structured.get("directories") or []
            if not dirs:
                body = res.get("text") or "No directories returned."
            else:
                lines = [
                    "# SaaSCity Verified Free/Freemium Dofollow Launch Directories",
                    "",
                    "Dataset source: https://saascity.io/best-saas-directories ({} matches)".format(
                        structured.get("total", len(dirs))
                    ),
                    "",
                ]
                for d in dirs:
                    lines.append(
                        "- **{}** (`{}`) — DR {} · {} · {}  \n  Submit: {}".format(
                            d.get("name", ""),
                            d.get("domain", ""),
                            d.get("dr", "?"),
                            d.get("linkType", ""),
                            d.get("pricing", ""),
                            d.get("submitUrl", ""),
                        )
                    )
                body = "\n".join(lines)
            _show_report(self.window, "SaaSCity Directories ({})".format(product_type), body)
        except SaaSCityMCPError as exc:
            sublime.error_message("SaaSCity directory lookup failed:\n{}".format(exc))


class SaascityCheckBadgeCommand(sublime_plugin.WindowCommand):
    """Checks whether the Featured on SaaSCity badge is live on a URL."""

    def run(self):
        default_url = _settings().get("default_url", "https://")
        self.window.show_input_panel(
            "URL to verify SaaSCity badge:",
            default_url,
            self._on_done,
            None,
            None,
        )

    def _on_done(self, url):
        target = (url or "").strip()
        if not target or target == "https://":
            return
        sublime.status_message("SaaSCity: Checking badge on {}...".format(target))
        sublime.set_timeout_async(lambda: self._fetch(target), 0)

    def _fetch(self, target):
        s = _settings()
        base_url = s.get("api_base_url", "https://saascity.io")
        timeout = int(s.get("timeout_seconds", 30))
        try:
            res = call_mcp_tool(base_url, "check_badge", {"url": target}, timeout=timeout)
            structured = res.get("structured") or {}
            lines = [
                "# SaaSCity Badge Verification",
                "",
                "- URL: {}".format(target),
                "- Badge Detected: {}".format("Yes" if structured.get("found") else "No"),
                "- Details: {}".format(structured.get("message") or res.get("text") or ""),
            ]
            if structured.get("badgeSnippet"):
                lines.extend(["", "## Embed Snippet", "", "```html", structured["badgeSnippet"], "```"])
            _show_report(self.window, "SaaSCity Badge: {}".format(target), "\n".join(lines))
        except SaaSCityMCPError as exc:
            sublime.error_message("SaaSCity badge verification failed:\n{}".format(exc))
