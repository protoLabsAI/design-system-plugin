"""ds_check declares the npm packages it covers on its LangChain tool metadata.

The host's Preview pick reads ``ds_check.metadata["packages"]`` and only calls ds_check for a
project whose package.json depends on one of them. These tests pin the resolution rule and that
register() recomputes it on every (re)load. No network: register() only touches the fake registry."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("design_system_plugin_packages", _ROOT / "__init__.py")
ds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ds)

DEFAULTS = ["@protolabsai/ui", "@protolabsai/ui-css", "@protolabsai/design", "@protolabsai/vitepress-theme"]


class _FakeRegistry:
    def __init__(self, config):
        self.config = config
        self.plugin_id = "design-system"
        self.emit = None
        self.routers, self.tools, self.subagents = [], [], []
        self.metadata_at_register = None

    def register_router(self, router, prefix=""):
        self.routers.append((router, prefix))

    def register_tools(self, tools):
        # Snapshot what the host would see at registration time.
        self.metadata_at_register = dict(ds.ds_check.metadata or {})
        self.tools.extend(tools)

    def register_subagent(self, cfg):
        self.subagents.append(cfg)


@pytest.fixture(autouse=True)
def _isolate(monkeypatch, tmp_path):
    monkeypatch.setenv("DESIGN_SYSTEM_DIR", str(tmp_path / "ds"))
    monkeypatch.delenv("PROTOAGENT_INSTANCE", raising=False)
    monkeypatch.setattr(ds, "_CFG", dict(ds._DEFAULTS))
    monkeypatch.setattr(ds.ds_check, "metadata", None)


def _packages_after(config):
    reg = _FakeRegistry(config)
    ds.register(reg)
    assert reg.metadata_at_register is not None
    assert reg.metadata_at_register["packages"] == ds.ds_check.metadata["packages"]  # set BEFORE register_tools
    return ds.ds_check.metadata["packages"]


def test_default_config_declares_protolabs_packages():
    assert _packages_after({}) == DEFAULTS
    assert ds._DEFAULTS["repo"] == "protoLabsAI/protoContent"


def test_explicit_default_repo_declares_protolabs_packages():
    assert _packages_after({"repo": "protoLabsAI/protoContent"}) == DEFAULTS


@pytest.mark.parametrize("value", [
    ["@acme/ui", "@acme/tokens"],
    "@acme/ui, @acme/tokens",
    "@acme/ui\n@acme/tokens\n",
    ["@acme/ui", "  ", "@acme/tokens"],
])
@pytest.mark.parametrize("repo", [None, "protoLabsAI/protoContent", "acme/design"])
def test_explicit_packages_win_regardless_of_repo(value, repo):
    cfg = {"packages": value}
    if repo is not None:
        cfg["repo"] = repo
    assert _packages_after(cfg) == ["@acme/ui", "@acme/tokens"]


def test_changed_repo_without_packages_declares_none():
    assert _packages_after({"repo": "acme/design"}) == []


def test_blank_repo_without_packages_declares_none():
    assert _packages_after({"repo": ""}) == []


def test_repo_match_is_case_and_whitespace_insensitive():
    assert _packages_after({"repo": "PROTOLABSAI/protoContent "}) == DEFAULTS


def test_none_packages_falls_through_to_repo_rule():
    assert _packages_after({"packages": None}) == DEFAULTS
    assert _packages_after({"packages": None, "repo": "acme/design"}) == []


@pytest.mark.parametrize("blank", [[], "", "  \n , ", ["", "  "]])
def test_empty_or_blank_packages_is_treated_as_unset(blank):
    assert _packages_after({"packages": blank}) == DEFAULTS
    assert _packages_after({"packages": blank, "repo": "protoLabsAI/protoContent"}) == DEFAULTS
    assert _packages_after({"packages": blank, "repo": "acme/design"}) == []


def test_reload_recomputes_and_preserves_other_metadata(monkeypatch):
    monkeypatch.setattr(ds.ds_check, "metadata", {"owner": "design-system", "packages": ["stale"]})
    assert _packages_after({}) == DEFAULTS
    assert ds.ds_check.metadata["owner"] == "design-system"
    # A reload that repoints the repo must drop protoLabs' names.
    assert _packages_after({"repo": "acme/design"}) == []
    assert ds.ds_check.metadata["owner"] == "design-system"


def test_resolved_list_is_a_fresh_copy():
    assert _packages_after({}) == DEFAULTS
    ds.ds_check.metadata["packages"].append("@evil/x")
    assert list(ds._DEFAULT_PACKAGES) == DEFAULTS
    assert ds._resolve_packages({}) == DEFAULTS


def test_only_ds_check_gets_packages_metadata():
    reg = _FakeRegistry({})
    ds.register(reg)
    others = [t for t in reg.tools if t is not ds.ds_check]
    assert others and all("packages" not in (t.metadata or {}) for t in others)


def test_manifest_declares_setting_but_not_config_default():
    yaml = pytest.importorskip("yaml")
    m = yaml.safe_load((_ROOT / "protoagent.plugin.yaml").read_text())
    assert "packages" not in (m.get("config") or {})
    setting = next(s for s in m["settings"] if s["key"] == "packages")
    assert setting["type"] == "string_list"
    assert m["version"] == "0.17.0"
    assert str(m["min_protoagent_version"]) == "0.202.0"
