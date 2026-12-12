"""Shared test helpers for C header generator snapshot and compile verification."""

from difflib import unified_diff
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest import TestCase

EXPECTED_ROOT = Path(__file__).resolve().parent / "expected"


class GeneratorTestCase(TestCase):
    """Base test case providing snapshot comparison and C99 syntax checking."""

    maxDiff = None

    def assert_generated_dir(self, output_dir: str | Path, scenario: str) -> None:
        """Compare all files generated in output_dir against tests/generator/expected/<scenario>/."""
        expected_dir = EXPECTED_ROOT / scenario
        generated_dir = Path(output_dir)
        generated_files = {
            path.name: path for path in generated_dir.iterdir() if path.is_file()
        }

        if os.environ.get("UPDATE_SNAPSHOTS") == "1":
            expected_dir.mkdir(parents=True, exist_ok=True)
            for existing in expected_dir.iterdir():
                if existing.is_file() and existing.name not in generated_files:
                    existing.unlink()
            for name, src_path in sorted(generated_files.items()):
                content = src_path.read_text(encoding="utf-8").replace("\r\n", "\n")
                (expected_dir / name).write_text(content, encoding="utf-8", newline="\n")
            return

        if not expected_dir.is_dir():
            self.fail(
                f"Expected snapshot directory does not exist: {expected_dir}\n"
                f"Run with UPDATE_SNAPSHOTS=1 to create snapshots."
            )

        expected_files = {
            path.name: path for path in expected_dir.iterdir() if path.is_file()
        }

        missing = sorted(expected_files.keys() - generated_files.keys())
        unexpected = sorted(generated_files.keys() - expected_files.keys())
        if missing or unexpected:
            parts = [f"Generated file set mismatch for scenario '{scenario}':"]
            if missing:
                parts.append(f"  Missing files: {', '.join(missing)}")
            if unexpected:
                parts.append(f"  Unexpected files: {', '.join(unexpected)}")
            self.fail("\n".join(parts))

        diffs: list[str] = []
        for name in sorted(expected_files.keys()):
            expected_text = expected_files[name].read_text(encoding="utf-8").replace("\r\n", "\n")
            actual_text = generated_files[name].read_text(encoding="utf-8").replace("\r\n", "\n")
            if actual_text != expected_text:
                diff_lines = list(unified_diff(
                    expected_text.splitlines(),
                    actual_text.splitlines(),
                    fromfile=str(expected_files[name]),
                    tofile=str(generated_files[name]),
                    lineterm="",
                ))
                diffs.append("\n".join(diff_lines))

        if diffs:
            self.fail("Generated output differs from expected snapshots:\n\n" + "\n\n".join(diffs))

    def assert_compiles_c(
        self,
        include_dir: str | Path,
        headers: list[str] | None = None,
        c_body: str = "",
    ) -> None:
        """Verify generated headers compile cleanly as strict C99 when gcc is available."""
        compiler = shutil.which("gcc")
        if compiler is None:
            return

        lines: list[str] = []
        for header in headers or []:
            lines.append(f'#include "{header}"')
        if c_body:
            lines.append("")
            lines.append(c_body)
        else:
            lines.append("")
            lines.append("int autosar_test_dummy_symbol(void);")
        source_text = "\n".join(lines) + "\n"

        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = Path(tmpdir) / "check.c"
            src_path.write_text(source_text, encoding="utf-8")
            result = subprocess.run(
                [
                    compiler,
                    "-std=c99",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-pedantic",
                    "-fsyntax-only",
                    f"-I{include_dir}",
                    str(src_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode != 0:
                self.fail(
                    f"C99 compilation failed (exit {result.returncode}):\n"
                    f"{result.stderr}\n"
                    f"--- Source ---\n{source_text}"
                )

    def assert_compiles_c_object(
        self,
        include_dir: str | Path,
        headers: list[str] | None = None,
        c_body: str = "",
    ) -> None:
        """Compile generated headers + C source to a real .o object file under strict C99."""
        compiler = shutil.which("gcc")
        if compiler is None:
            return

        lines: list[str] = [f'#include "{header}"' for header in (headers or [])]
        if c_body:
            lines.append("")
            lines.append(c_body)
        source_text = "\n".join(lines) + "\n"

        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = Path(tmpdir) / "swc.c"
            obj_path = Path(tmpdir) / "swc.o"
            src_path.write_text(source_text, encoding="utf-8")
            result = subprocess.run(
                [
                    compiler,
                    "-std=c99",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-pedantic",
                    "-c",
                    f"-I{include_dir}",
                    "-o",
                    str(obj_path),
                    str(src_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode != 0:
                self.fail(
                    f"C99 object compilation failed (exit {result.returncode}):\n"
                    f"{result.stderr}\n"
                    f"--- Source ---\n{source_text}"
                )
            self.assertTrue(obj_path.is_file() and obj_path.stat().st_size > 0)
