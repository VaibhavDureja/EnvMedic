import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from envmedic import diagnose, main, read_keys


class DiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def put(self, name, content=""):
        (self.root / name).write_text(content, encoding="utf-8")

    def check(self, **kwargs):
        return diagnose(self.root, environ={}, which=lambda _: None, **kwargs)

    def test_missing_tools_and_lock(self):
        self.put("package.json", "{}")
        checks = {x["check"]: x for x in self.check()}
        self.assertEqual(checks["tool:node"]["status"], "warn")
        self.assertEqual(checks["node:lockfile"]["status"], "warn")

    def test_multiple_lockfiles(self):
        for name in ("package.json", "yarn.lock", "package-lock.json"):
            self.put(name)
        self.assertIn("multiple lockfiles found", str(self.check()))

    def test_keys_and_values_never_leak_by_default(self):
        self.put(".env.example", "export TOKEN=placeholder\nDB_URL=demo\n")
        self.put(".env", "TOKEN=super-secret-123\n")
        report = str(self.check())
        for hidden in ("TOKEN", "DB_URL", "super-secret-123", "placeholder", "demo"):
            self.assertNotIn(hidden, report)
        self.assertIn("1 expected key(s)", report)
        self.assertIn("DB_URL", str(self.check(show_keys=True)))

    def test_process_environment_satisfies_key(self):
        self.put(".env.example", "TOKEN=example\n")
        r = diagnose(self.root, environ={"TOKEN": "hidden"}, which=lambda _: "yes")
        self.assertEqual(r[-1]["status"], "ok")
        self.assertNotIn("hidden", str(r))

    def test_invalid_utf8(self):
        (self.root / ".env").write_bytes(b"\xff")
        self.assertIsNone(read_keys(self.root / ".env"))

    def test_oversized_input(self):
        (self.root / ".env").write_bytes(b"x" * (1024 * 1024 + 1))
        self.assertIsNone(read_keys(self.root / ".env"))

    def test_json_and_strict(self):
        self.put(".env.example", "ENVMEDIC_UNLIKELY_MISSING_KEY_48290=example\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["check", "--path", str(self.root), "--json", "--strict"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(buf.getvalue())["schema_version"], 1)
        self.assertNotIn(str(self.root), buf.getvalue())


if __name__ == "__main__":
    unittest.main()
