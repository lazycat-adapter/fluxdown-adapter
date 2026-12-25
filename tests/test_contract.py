"""Contract tests for fluxdown-adapter (cloud.lazycat.app.fluxdown)."""

from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class AdapterContractTest(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = ['package.yml', 'lzc-manifest.yml', 'lzc-build.yml', 'lazycat-action.yml', 'icon.png', 'content/lazycat-injects/lzc-file-chooser-inject.js', 'resources/skills/fluxdown/SKILL.md']
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_package_and_action_config(self) -> None:
        pkg = yaml.safe_load((ROOT / "package.yml").read_text(encoding="utf-8"))
        self.assertEqual(pkg.get("package"), 'cloud.lazycat.app.fluxdown')
        self.assertTrue(pkg.get("version"))

        cfg = yaml.safe_load((ROOT / "lazycat-action.yml").read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("version"), 2)
        self.assertEqual(cfg["build"]["compat_check"], "strict")
        self.assertEqual(cfg["images"][0]["service"], 'fluxdown')
        self.assertEqual(cfg["images"][0]["delivery"]["mode"], "lazycat")
        self.assertFalse(cfg["stores"]["official"]["create_if_missing"])

    def test_manifest_upgrade_compatibility(self) -> None:
        mf = yaml.safe_load((ROOT / "lzc-manifest.yml").read_text(encoding="utf-8"))
        app = mf.get("application", {})
        self.assertEqual(app.get("subdomain"), 'fluxdown')
        self.assertEqual(bool(app.get("multi_instance", False)), False)
        svc = mf.get("services", {}).get('fluxdown')
        self.assertIsNotNone(svc, "expected service fluxdown")
        self.assertEqual(svc.get("binds") or [], ['/lzcapp/var/data:/lzcapp/var/data'])
        self.assertEqual(svc.get("network_mode"), "host")
        injects = app.get("injects") or []
        self.assertTrue(len(injects) >= 3, "expected token, login autofill, and file chooser injects")


if __name__ == "__main__":
    unittest.main()
