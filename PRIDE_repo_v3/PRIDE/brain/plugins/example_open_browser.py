"""
example_open_browser.py
Contoh plugin bawaan: buka browser. Ini pola yang dipakai baik untuk
plugin manual maupun plugin hasil self-modify (auto-generated).
"""

import webbrowser


def action_open_browser(url: str = "https://google.com", **kwargs) -> dict:
    webbrowser.open(url)
    return {"ok": True, "opened": url}


def register(action_registry) -> None:
    action_registry.register("open_browser", action_open_browser, "Buka URL di browser default.")
