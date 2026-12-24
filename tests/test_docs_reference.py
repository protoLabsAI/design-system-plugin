"""The docs must describe the plugin that exists: every tool, config key, route and link.

Coverage only. Whether a description is right is still a human's job.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SRC = (ROOT / "__init__.py").read_text()


def _rows(page: str) -> set[str]:
    """The backticked first cell of every table row."""
    return set(re.findall(r"^\| `([a-z_]+)[ `]", (DOCS / page).read_text(), re.M))


def test_tools_page_lists_exactly_the_registered_tools():
    listed = SRC.split("def register(")[1].split("tools = [")[1].split("]")[0]
    registered = set(re.findall(r"\w+", listed))
    text = (DOCS / "tools.md").read_text()
    documented = set(re.findall(r"`((?:ds|theme)_[a-z_]+)[^`]*`", "\n".join(
        line.split("|")[1] for line in text.splitlines() if line.startswith("| `"))))
    assert documented == registered


def test_configuration_page_lists_exactly_the_config_keys():
    defaults = set(re.findall(r'^    "([a-z_]+)":', SRC.split("_DEFAULTS = {")[1].split("\n}")[0], re.M))
    manifest = yaml.safe_load((ROOT / "protoagent.plugin.yaml").read_text())
    keys = defaults | set(manifest["config"]) | {s["key"] for s in manifest["settings"]}
    assert _rows("configuration.md") == keys


def test_development_page_lists_exactly_the_routes():
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("ds_docs", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)])
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ds_docs"] = mod
    spec.loader.exec_module(mod)
    live = {
        (method, prefix + route.path)
        for prefix, router in (("/plugins/design-system", mod._build_view_router()),
                               ("/api/plugins/design-system", mod._build_data_router()))
        for route in router.routes
        for method in route.methods
    }
    doc = (DOCS / "development.md").read_text()
    assert set(re.findall(r"^\| `(GET|POST)` \| `([^`]+)`", doc, re.M)) == live


def test_layout_table_names_real_files():
    layout = (DOCS / "development.md").read_text().split("## Layout")[1].split("\n## ")[0]
    named = re.findall(r"^\| `([\w./]+)` \|", layout, re.M)
    assert named and not [n for n in named if not (ROOT / n).exists()]
    assert {p.name for p in ROOT.glob("*.py")} <= set(named)


def test_every_page_is_indexed_and_every_relative_link_resolves():
    pages = {p.name for p in DOCS.glob("*.md")} - {"README.md"}
    for index, prefix in ((ROOT / "README.md", "docs/"), (DOCS / "README.md", "")):
        assert not [p for p in pages if f"]({prefix}{p})" not in index.read_text()], index
    broken = []
    for page in [ROOT / "README.md", *DOCS.glob("*.md")]:
        for target in re.findall(r'(?:\]\(|src=")(?!https?:|#)([^)#"]+)(?:#[^)]*)?[)"]', page.read_text()):
            if not (page.parent / target).exists():
                broken.append(f"{page.name}: {target}")
    assert not broken
