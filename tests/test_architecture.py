"""Keeps the layers apart (ADR 004). Each layer may import only what is listed here."""
import ast
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent

# layer: (layers it may use, other modules it may use). Files, network and the SDK stay in infrastructure.
ALLOWED = {
    "domain": ((), {"random"}),
    "agents": (("domain",), {"json"}),
    "evaluation": (("domain", "agents"), {"collections", "concurrent", "json", "random", "statistics", "threading", "time"}),
    "infrastructure": (("domain", "agents", "evaluation"), {"anthropic", "json", "pathlib"}),
}


def imports(path, package):
    """Full names of everything a file imports, with relative imports worked out."""
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package.split(".")[:len(package.split(".")) - node.level + 1] if node.level else []
            base = ".".join(base + ([node.module] if node.module else []))
            yield from ("{}.{}".format(base, alias.name) for alias in node.names)


def problems(source, layer, package="tufty_lab"):
    layers, modules = ALLOWED[layer]
    for name in imports(source, "{}.{}".format(package, layer)):
        parts = name.split(".")
        if parts[0] == package:
            if parts[1] not in layers + (layer,):
                yield name
        elif parts[0] not in modules:
            yield name


@pytest.mark.parametrize("layer", ALLOWED)
def test_dependencies_point_inward(layer):
    files = list((ROOT / "tufty_lab" / layer).glob("*.py"))
    assert files
    assert {f.name: bad for f in files if (bad := list(problems(f, layer)))} == {}


def test_inner_layers_do_not_open_files_or_print():
    for layer in ("domain", "agents", "evaluation"):
        for path in (ROOT / "tufty_lab" / layer).glob("*.py"):
            called = {n.func.id for n in ast.walk(ast.parse(path.read_text()))
                      if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            assert not called & {"open", "print", "input"}, path


def test_the_check_itself_notices_a_wrong_import(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text("import anthropic\nfrom ..evaluation import match\nfrom .. import infrastructure\nfrom . import codebreaker\n")
    assert list(problems(bad, "domain")) == ["anthropic", "tufty_lab.evaluation.match", "tufty_lab.infrastructure"]


def test_badge_apps_use_only_the_domain():
    for path in (ROOT / "badge" / "apps").glob("*/*.py"):
        used = [n for n in imports(path, "") if n.startswith("tufty_lab")]
        assert all(n.startswith("tufty_lab.domain.") for n in used), path


def test_built_badge_app_is_complete(tmp_path):
    """Import everything the built app needs, with the repo itself out of reach."""
    sys.path.insert(0, str(ROOT / "badge"))
    try:
        from build import build
    finally:
        sys.path.pop(0)
    build(tmp_path)
    build(tmp_path)                                     # building twice is fine
    app = tmp_path / "codebreaker"
    assert (app / "icon.png").exists() and (tmp_path / "weather" / "forecast.py").exists()
    needed = {n.rsplit(".", 1)[0] for n in imports(app / "__init__.py", "") if n.startswith("tufty_lab")}
    code = "import sys; sys.path.insert(0, {!r}); ".format(str(app)) + "; ".join("import " + n for n in sorted(needed))
    subprocess.run([sys.executable, "-I", "-c", code], check=True, cwd=tmp_path)
