"""Checks for the directory edition in directory/venturine/.

The rules come from the Source-step report on the owner's submission
(claude.ai/directory/manage, finding "Files outside the allowed list or
over the size limit accepted only from Verified organizations", plus
"Image or font file that the plugin's code could run") and from the
public checklist at
https://claude.com/docs/plugins/pre-submission-checklist.

The original plugin stays at the repository root. This test only
accepts or rejects the bundle folder.
"""

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "directory" / "venturine"

ALLOWED_EXTENSIONS = {
    ".md", ".txt", ".json", ".yaml", ".yml",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
}
# The Source-step text allows a license, a readme, .gitignore, and the
# plugin icon to stay even when the name has no allowed extension.
BARE_NAMES = {"LICENSE", "README", "README.md", ".gitignore"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg"}
FONT_EXTENSIONS = {".ttf", ".otf", ".woff", ".woff2"}

# 500 KiB is the Source-step cap discussed for files other than images.
# 256 KiB is the checklist's reviewer hold for every non-image, non-font file.
KIB = 1024
NON_IMAGE_REVIEW_LIMIT = 256 * KIB
NON_IMAGE_SOURCE_LIMIT = 500 * KIB
IMAGE_SOURCE_LIMIT = 500 * KIB
SVG_LIMIT = 256 * KIB
JSON_OBJECT_LIMIT = 1 * KIB * KIB
GIF_MAX_HEIGHT = 10240

PACKAGE_MANAGER_NAMES = {
    "package.json", "package-lock.json", "pnpm-lock.yaml",
    "pnpm-workspace.yaml", "yarn.lock", "requirements.txt", "pipfile",
    "pipfile.lock", "pyproject.toml", "setup.py", "uv.lock",
    "bun.lock", "bun.lockb", "npm-shrinkwrap.json", ".npmrc",
    "bunfig.toml", "uv.toml", "cargo.toml", "cargo.lock", "go.mod",
    "go.sum", "gemfile", "gemfile.lock", "composer.json", "composer.lock",
    "cmakelists.txt", "taskfile.yml", "compose.yaml", "compose.yml",
    "docker-compose.yml", "dockerfile",
}
FORBIDDEN_FILENAMES = {
    "claude.md", "claude.local.md", "agents.md",
    ".mcp.json", "hooks.json", ".lsp.json", "monitors.json",
    ".claude-directory-proof.json", ".claude.json",
}
SETTINGS_KEYS = {"hooks", "mcpservers", "permissions", "env"}
WINDOWS_DEVICES = {
    "con", "prn", "aux", "nul",
    *(f"com{n}" for n in range(1, 10)),
    *(f"lpt{n}" for n in range(1, 10)),
}
SHELL_LINE = re.compile(
    r"(?im)^(?:python3?\b|bash\b|sh\b|node\b|npm\b|npx\b|uv\b|pip3?\b|ruby\b)"
)
SCRIPT_MENTION = re.compile(
    r"python3|python -c|python -m|CLAUDE_PLUGIN_ROOT\}/scripts|"
    r"scripts/(?:calculate|calculator|forecast|validate_handoff)\.py"
)
LINK = re.compile(r"\]\(([^)\s]+)\)")
IMG = re.compile(r"<img[^>]+src=\"([^\"]+)\"")
FRONT_MATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def bundle_files():
    return sorted(p for p in BUNDLE.rglob("*") if p.is_file())


def rel(path):
    return path.relative_to(BUNDLE).as_posix()


def is_image(path):
    return path.suffix.lower() in IMAGE_EXTENSIONS


def is_font(path):
    return path.suffix.lower() in FONT_EXTENSIONS


def gif_height(data):
    """Return the tallest frame, or None when the bytes are not a GIF."""
    if data[:6] not in (b"GIF87a", b"GIF89a") or len(data) < 13:
        return None
    packed = data[10]
    gct = 3 * (2 ** ((packed & 7) + 1)) if packed & 0x80 else 0
    index = 13 + gct
    tallest = struct.unpack("<H", data[8:10])[0]
    while index < len(data):
        kind = data[index]
        if kind == 0x3B:
            break
        if kind == 0x21:
            index += 2
            while index < len(data):
                size = data[index]
                index += 1 + size
                if size == 0:
                    break
            continue
        if kind != 0x2C or index + 10 > len(data):
            return None
        tallest = max(tallest, struct.unpack("<H", data[index + 7:index + 9])[0])
        ipacked = data[index + 9]
        index += 10
        if ipacked & 0x80:
            index += 3 * (2 ** ((ipacked & 7) + 1))
        if index >= len(data):
            return None
        index += 1
        while index < len(data):
            size = data[index]
            index += 1 + size
            if size == 0:
                break
    return tallest


class TestDirectoryBundleAllowlist(unittest.TestCase):

    def test_bundle_exists(self):
        self.assertTrue(BUNDLE.is_dir(), BUNDLE)
        self.assertTrue(bundle_files())

    def test_every_file_is_an_allowed_type(self):
        for path in bundle_files():
            name = path.name
            suffix = path.suffix.lower()
            with self.subTest(file=rel(path)):
                if name in BARE_NAMES or suffix == ".svg":
                    continue
                self.assertIn(
                    suffix, ALLOWED_EXTENSIONS,
                    f"{rel(path)} is not Markdown, text, JSON, YAML, "
                    "or an allowed image",
                )

    def test_no_shebang_or_nul_and_text_is_utf8(self):
        for path in bundle_files():
            data = path.read_bytes()
            with self.subTest(file=rel(path)):
                self.assertFalse(data.startswith(b"#!"), rel(path))
                if is_image(path) or is_font(path):
                    continue
                self.assertNotIn(b"\x00", data, rel(path))
                data.decode("utf-8")

    def test_names_are_portable_and_not_forbidden(self):
        for path in bundle_files():
            with self.subTest(file=rel(path)):
                lowered = path.name.lower()
                self.assertNotIn(lowered, FORBIDDEN_FILENAMES, rel(path))
                self.assertNotIn(lowered, PACKAGE_MANAGER_NAMES, rel(path))
                for part in path.relative_to(BUNDLE).parts:
                    self.assertTrue(part.isascii(), part)
                    self.assertNotRegex(part, r"[:\\ ]")
                    self.assertFalse(part.endswith(".") or part.endswith(" "))
                    stem = part.split(".", 1)[0].lower()
                    self.assertNotIn(stem, WINDOWS_DEVICES, part)
        for directory in [BUNDLE, *BUNDLE.rglob("*")]:
            if not directory.is_dir():
                continue
            folded = {}
            for child in directory.iterdir():
                key = child.name.casefold()
                self.assertNotIn(key, folded, f"case clash: {child.name}")
                folded[key] = child.name

    def test_requirements_txt_and_build_trees_are_absent(self):
        for path in bundle_files():
            parts = {part.lower() for part in path.relative_to(BUNDLE).parts}
            with self.subTest(file=rel(path)):
                if "requirements" in parts and path.suffix.lower() == ".txt":
                    self.fail(f"{rel(path)} is a .txt file in requirements/")
                self.assertNotIn("node_modules", parts)
                self.assertNotIn("output-styles", parts)
                self.assertNotIn("egress", parts)
                if ".claude" in parts:
                    self.assertNotIn(path.suffix.lower(), {".json", ".yml", ".yaml"})

    def test_claude_plugin_folder_is_only_the_manifest(self):
        plugin_dirs = [
            p for p in BUNDLE.rglob("*")
            if p.is_dir() and p.name == ".claude-plugin"
        ]
        self.assertEqual(plugin_dirs, [BUNDLE / ".claude-plugin"])
        for path in (BUNDLE / ".claude-plugin").iterdir():
            allowed = path.name == "plugin.json" or path.name == "marketplace.json"
            allowed = allowed or path.suffix.lower() in IMAGE_EXTENSIONS
            self.assertTrue(allowed, rel(path))

    def test_json_is_not_plugin_settings_and_stays_small(self):
        for path in bundle_files():
            if path.suffix.lower() != ".json":
                continue
            with self.subTest(file=rel(path)):
                self.assertLess(path.stat().st_size, JSON_OBJECT_LIMIT, rel(path))
                document = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(document, dict):
                    keys = {key.lower() for key in document}
                    self.assertFalse(keys & SETTINGS_KEYS, rel(path))

    def test_non_image_files_stay_under_the_size_caps(self):
        for path in bundle_files():
            if is_image(path) or is_font(path):
                continue
            size = path.stat().st_size
            with self.subTest(file=rel(path)):
                self.assertLessEqual(size, NON_IMAGE_SOURCE_LIMIT, rel(path))
                self.assertLessEqual(size, NON_IMAGE_REVIEW_LIMIT, rel(path))

    def test_images_meet_the_source_step_limits(self):
        for path in bundle_files():
            if not is_image(path) and not is_font(path):
                continue
            data = path.read_bytes()
            with self.subTest(file=rel(path)):
                self.assertNotIn(b"PK\x03\x04", data, rel(path))
                if path.suffix.lower() == ".svg":
                    self.assertLessEqual(len(data), SVG_LIMIT)
                    text = data.decode("utf-8")
                    for banned in (
                        "<script", "<style", "<animate", "<foreignObject",
                        "<image", "<!DOCTYPE", "xlink:href",
                    ):
                        self.assertNotIn(banned.lower(), text.lower(), banned)
                else:
                    self.assertLessEqual(len(data), IMAGE_SOURCE_LIMIT)
                if path.suffix.lower() == ".gif":
                    height = gif_height(data)
                    self.assertIsNotNone(height, rel(path))
                    self.assertLess(height, GIF_MAX_HEIGHT, rel(path))

    def test_text_does_not_name_a_bundled_image_or_a_shell_command(self):
        names = [
            path.name for path in bundle_files()
            if is_image(path) or is_font(path)
        ]
        for path in bundle_files():
            if is_image(path) or is_font(path):
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=rel(path)):
                for name in names:
                    self.assertNotIn(name, text, rel(path))
                self.assertIsNone(SHELL_LINE.search(text), rel(path))
                self.assertIsNone(SCRIPT_MENTION.search(text), rel(path))
                self.assertNotIn("#!", text, rel(path))

    def test_relative_links_stay_inside_the_bundle(self):
        for path in bundle_files():
            if path.suffix.lower() != ".md":
                continue
            text = path.read_text(encoding="utf-8")
            targets = LINK.findall(text) + IMG.findall(text)
            for target in targets:
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                clean = target.split("#", 1)[0]
                if not clean:
                    continue
                resolved = (path.parent / clean).resolve()
                with self.subTest(file=rel(path), target=target):
                    self.assertTrue(resolved.exists(), f"{rel(path)} -> {target}")
                    try:
                        resolved.relative_to(BUNDLE.resolve())
                    except ValueError:
                        self.fail(f"{rel(path)} links outside the bundle: {target}")


class TestDirectoryBundleManifest(unittest.TestCase):

    def test_plugin_json_is_the_directory_edition(self):
        plugin = json.loads(
            (BUNDLE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertRegex(plugin["name"], r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
        self.assertEqual(plugin["name"], "venturine")
        self.assertTrue(plugin["description"])
        self.assertTrue(plugin["author"]["name"])
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(plugin["license"], "Apache-2.0")
        self.assertNotIn("hooks", plugin)
        self.assertNotIn("mcpServers", plugin)
        encoded = json.dumps(plugin)
        self.assertNotIn("..", encoded)

    def test_readme_is_long_enough_and_states_the_manual_label(self):
        text = (BUNDLE / "README.md").read_text(encoding="utf-8")
        prose = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
        words = re.findall(r"[A-Za-z0-9']+", prose)
        self.assertGreaterEqual(len(words), 40)
        self.assertIn("manual calculation, not engine-validated", text)
        self.assertIn("https://github.com/maddyzohadi/venturine", text)

    def test_skills_and_formulas_are_present(self):
        skills = sorted(p for p in (BUNDLE / "skills").iterdir() if p.is_dir())
        self.assertEqual(len(skills), 12)
        for directory in skills:
            skill = directory / "SKILL.md"
            self.assertTrue(skill.is_file(), directory.name)
            match = FRONT_MATTER.match(skill.read_text(encoding="utf-8"))
            self.assertIsNotNone(match, directory.name)
            self.assertIn(f"name: {directory.name}", match.group(1))
            self.assertIn("description:", match.group(1))
        formulas = (BUNDLE / "docs" / "calculations.md").read_text(encoding="utf-8")
        self.assertIn("manual calculation, not engine-validated", formulas)
        self.assertIn("Revenue = units", formulas)
        self.assertIn("smallest whole number", formulas)
        self.assertIn("venturine-forecast/v1", formulas)

    def test_agents_do_not_grant_bash(self):
        agents = sorted((BUNDLE / "agents").glob("*.md"))
        self.assertEqual(len(agents), 6)
        for path in agents:
            text = path.read_text(encoding="utf-8")
            match = FRONT_MATTER.match(text)
            self.assertIsNotNone(match, path.name)
            # tools: is the ordinary agent tool list. A grant of Bash is not.
            # disallowedTools may name Bash; that is a denial, not a grant.
            current = None
            for line in match.group(1).splitlines():
                key = re.match(r"^([A-Za-z][\w-]*):", line)
                item = re.match(r"^\s+-\s+(\S+)", line)
                if key:
                    current = key.group(1)
                elif item and current == "tools":
                    self.assertFalse(
                        item.group(1).lower().startswith("bash"), path.name
                    )

    def test_bundle_has_no_programs_hooks_or_servers(self):
        self.assertFalse((BUNDLE / "hooks").exists())
        self.assertFalse((BUNDLE / ".mcp.json").exists())
        self.assertFalse(list(BUNDLE.rglob("*.py")))
        self.assertFalse((BUNDLE / "scripts").exists())


class TestOriginalPluginUnchanged(unittest.TestCase):

    def test_root_calculators_and_marketplace_remain(self):
        for relative in (
            "scripts/calculate.py",
            "scripts/calculator.py",
            "scripts/forecast.py",
            "scripts/validate_handoff.py",
            "skills/unit-economics/SKILL.md",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)
        market = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        sources = [item["source"] for item in market["plugins"]]
        self.assertEqual(sources, ["./"])
        root_skill = (ROOT / "skills" / "unit-economics" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("scripts/calculate.py", root_skill)


if __name__ == "__main__":
    unittest.main()
