#!/usr/bin/env python3
"""Check the flat skill tree and client manifests. Use --sync to regenerate manifests."""
import argparse
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
PLUGIN_FIELDS = {
    "$schema", "name", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "extensions",
}


def frontmatter(path: Path) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    if not m:
        raise ValueError("missing YAML frontmatter (--- ... ---)")
    data = yaml.safe_load(m.group(1))
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a YAML mapping")
    return data


def client_manifests(plugin: dict) -> dict:
    name = plugin["name"]
    description = plugin["description"]
    base = {key: plugin[key] for key in ("name", "version", "description")}
    native = {k: v for k, v in plugin.items() if k not in ("$schema", "extensions")}
    catalog = {"name": name, "owner": plugin["author"], "metadata": {"description": description}}
    entry = {"name": name, "source": "./", "description": description}
    marketplace = {**catalog, "plugins": [entry]}
    git = {"source": "url", "url": plugin["repository"].removesuffix(".git") + ".git"}
    return {
        ".claude-plugin/plugin.json": native,
        ".claude-plugin/marketplace.json": marketplace,
        ".cursor-plugin/plugin.json": native,
        ".cursor-plugin/marketplace.json": marketplace,
        ".grok-plugin/marketplace.json": {**catalog, "plugins": [{**entry, "source": git}]},
        ".codex-plugin/plugin.json": {**native, "skills": "./skills/"},
        ".agents/plugins/marketplace.json": {
            "name": name,
            "interface": {"displayName": name},
            "plugins": [{
                "name": name,
                "source": {"source": "local", "path": "./"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }],
        },
        "gemini-extension.json": base,
    }


def check_manifests(sync: bool) -> list[str]:
    plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    if not isinstance(plugin, dict) or plugin.get("$schema") != SCHEMA:
        raise ValueError("unexpected Agent Plugins schema")
    unknown = plugin.keys() - PLUGIN_FIELDS
    if unknown:
        raise ValueError(f"unknown fields: {', '.join(sorted(unknown))}")
    if not NAME_RE.fullmatch(plugin["name"]) or len(plugin["name"]) > 64:
        raise ValueError("invalid plugin name")
    if not re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"]):
        raise ValueError("expected version X.Y.Z")
    for key in ("description", "repository", "license"):
        if not isinstance(plugin.get(key), str) or not plugin[key].strip():
            raise ValueError(f"missing or invalid {key}")
    if not isinstance(plugin["author"]["name"], str) or not plugin["author"]["name"].strip():
        raise ValueError("missing author name")
    errors = []
    for filename, manifest in client_manifests(plugin).items():
        path = ROOT / filename
        expected = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
        if path.is_file() and path.read_text(encoding="utf-8") == expected:
            continue
        if sync:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8")
            print(f"Updated {filename}")
        else:
            errors.append(f"{filename}: run python3 scripts/validate_skills.py --sync")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="write client manifests from plugin.json")
    args = parser.parse_args()
    errors = []
    skills = ROOT / "skills"
    dirs = sorted(d for d in skills.glob("*") if d.is_dir())
    if not dirs:
        errors.append("expected skills/<name>/SKILL.md")
    for path in skills.rglob("SKILL.md"):
        if path.parent.parent != skills:
            errors.append(f"{path.relative_to(ROOT)}: expected skills/<name>/SKILL.md")
    for d in dirs:
        path = d / "SKILL.md"
        if not path.is_file():
            errors.append(f"{d.relative_to(ROOT)}: missing SKILL.md")
            continue
        try:
            fm = frontmatter(path)
        except (ValueError, yaml.YAMLError) as e:
            errors.append(f"{d.name}: {e}")
            continue
        name, desc = fm.get("name"), fm.get("description")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name) or len(name) > 64:
            errors.append(f"{d.name}: invalid name ({name!r})")
        elif name != d.name:
            errors.append(f"{d.name}: name {name!r} does not match folder")
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f"{d.name}: missing description")
        elif len(desc) > 1024:
            errors.append(f"{d.name}: description over 1024 characters ({len(desc)})")

    try:
        errors.extend(check_manifests(args.sync))
    except (OSError, ValueError, KeyError, TypeError) as e:
        errors.append(f"plugin.json: {e}")

    for error in errors:
        print(f"✗ {error}")
    print(f"{'✗' if errors else '✓'} {len(dirs)} skills checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
