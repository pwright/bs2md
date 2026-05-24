import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "bs-md.py"
BUILD_DIR = ROOT / "build"


def canonicalize(value: Any) -> Any:
    if isinstance(value, dict):
        normalized = {}
        for key, item in value.items():
            normalized[key] = canonicalize(item)
        if normalized.get("deps") == []:
            normalized.pop("deps")
        return normalized
    if isinstance(value, list):
        return [canonicalize(item) for item in value]
    return value


class BsMdCliTest(unittest.TestCase):
    maxDiff = None

    def run_case(self, name: str, data: Any, reverse: bool = False) -> None:
        case_dir = BUILD_DIR / name
        shutil.rmtree(case_dir, ignore_errors=True)
        bs_to_md_dir = case_dir / "bs-to-md"
        md_to_bs_dir = case_dir / "md-to-bs"
        bs_to_md_dir.mkdir(parents=True, exist_ok=True)
        md_to_bs_dir.mkdir(parents=True, exist_ok=True)

        input_bs = bs_to_md_dir / "input.bs"
        output_md = bs_to_md_dir / "output.md"
        roundtrip_md = md_to_bs_dir / "input.md"
        roundtrip_bs = md_to_bs_dir / "output.bs"

        input_bs.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

        to_md_cmd = [sys.executable, str(SCRIPT), "to-md", str(input_bs), "-o", str(output_md)]
        to_json_cmd = [sys.executable, str(SCRIPT), "to-json", str(roundtrip_md), "-o", str(roundtrip_bs)]
        if reverse:
            to_md_cmd.append("--reverse")
            to_json_cmd.append("--reverse")

        subprocess.run(
            to_md_cmd,
            check=True,
            cwd=ROOT,
        )
        shutil.copyfile(output_md, roundtrip_md)
        subprocess.run(
            to_json_cmd,
            check=True,
            cwd=ROOT,
        )

        actual = json.loads(roundtrip_bs.read_text(encoding="utf-8"))
        self.assertEqual(canonicalize(data), canonicalize(actual))

    def test_single_model_fixture(self) -> None:
        fixture = json.loads((ROOT / "bs.bs").read_text(encoding="utf-8"))
        self.run_case("single_model_fixture", fixture)

    def test_series_fixture(self) -> None:
        fixture = json.loads((ROOT / "series.bs").read_text(encoding="utf-8"))
        self.run_case("series_fixture", fixture)

    def test_metadata_and_stage_fixture(self) -> None:
        fixture = {
            "id": "test-model",
            "title": "Test Model",
            "seriesId": "test-series",
            "backgroundUrl": "https://example.com/background.png",
            "abstract": "First line.\n\nSecond line.",
            "categories": [
                {
                    "id": "delivery",
                    "title": "Delivery",
                    "items": [
                        {
                            "id": "ship-it",
                            "name": "Ship It",
                            "stage": 3,
                            "logo": "https://example.com/logo.png",
                            "external": "https://example.com/docs",
                            "color": "#112233",
                            "deps": ["design-it", "test-it"],
                        },
                        {
                            "id": "design-it",
                            "name": "Design It",
                            "deps": [],
                        },
                        {
                            "id": "test-it",
                            "name": "Test It",
                            "deps": [],
                        },
                    ],
                }
            ],
        }
        self.run_case("metadata_and_stage_fixture", fixture)

    def test_reverse_item_order_fixture(self) -> None:
        fixture = {
            "id": "reverse-model",
            "title": "Reverse Model",
            "categories": [
                {
                    "id": "ordered-items",
                    "title": "Ordered Items",
                    "items": [
                        {"id": "first", "name": "First", "deps": []},
                        {"id": "second", "name": "Second", "deps": []},
                        {"id": "third", "name": "Third", "deps": []},
                    ],
                }
            ],
        }
        self.run_case("reverse_item_order_fixture", fixture, reverse=True)

    def test_to_md_merges_existing_item_definitions_by_default(self) -> None:
        case_dir = BUILD_DIR / "merge_existing_md_fixture" / "bs-to-md"
        shutil.rmtree(case_dir.parent, ignore_errors=True)
        case_dir.mkdir(parents=True, exist_ok=True)

        input_bs = case_dir / "input.bs"
        output_md = case_dir / "output.md"

        fixture = {
            "id": "merge-model",
            "title": "Merge Model",
            "categories": [
                {
                    "id": "items",
                    "title": "Items",
                    "items": [
                        {
                            "id": "kept-definition",
                            "name": "Kept definition",
                            "stage": 2,
                            "deps": ["dependency-a"],
                        },
                        {
                            "id": "dependency-a",
                            "name": "Dependency A",
                            "stage": 1,
                            "deps": [],
                        },
                    ],
                }
            ],
        }
        input_bs.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
        output_md.write_text(
            "\n".join(
                [
                    '<a id="merge-model"></a>',
                    "# Merge Model",
                    "",
                    '<a id="items"></a>',
                    "## Items",
                    "",
                    '<a id="kept-definition"></a>',
                    "### Kept definition",
                    "Stage: 1",
                    "",
                    "Existing definition text should survive.",
                    "",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        subprocess.run(
            [sys.executable, str(SCRIPT), "to-md", str(input_bs), "-o", str(output_md)],
            check=True,
            cwd=ROOT,
        )

        merged = output_md.read_text(encoding="utf-8")
        self.assertIn("Existing definition text should survive.", merged)
        self.assertIn("Stage: 2", merged)
        self.assertIn("Depends On: [dependency-a](#dependency-a)", merged)

    def test_to_md_refuses_to_drop_markdown_only_items_by_default(self) -> None:
        case_dir = BUILD_DIR / "merge_conflict_fixture" / "bs-to-md"
        shutil.rmtree(case_dir.parent, ignore_errors=True)
        case_dir.mkdir(parents=True, exist_ok=True)

        input_bs = case_dir / "input.bs"
        output_md = case_dir / "output.md"

        fixture = {
            "id": "merge-model",
            "title": "Merge Model",
            "categories": [
                {
                    "id": "items",
                    "title": "Items",
                    "items": [
                        {"id": "kept-definition", "name": "Kept definition", "deps": []},
                    ],
                }
            ],
        }
        input_bs.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
        output_md.write_text(
            "\n".join(
                [
                    '<a id="merge-model"></a>',
                    "# Merge Model",
                    "",
                    '<a id="items"></a>',
                    "## Items",
                    "",
                    '<a id="kept-definition"></a>',
                    "### Kept definition",
                    "",
                    "Definition to keep.",
                    "",
                    '<a id="only-in-md"></a>',
                    "### Only in md",
                    "",
                    "This would be deleted.",
                    "",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        result = subprocess.run(
            [sys.executable, str(SCRIPT), "to-md", str(input_bs), "-o", str(output_md)],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Merge would delete Markdown-only item definitions", result.stderr)
        self.assertIn("only-in-md", result.stderr)

    def test_to_md_can_delete_markdown_only_items_when_explicitly_allowed(self) -> None:
        case_dir = BUILD_DIR / "merge_conflict_override_fixture" / "bs-to-md"
        shutil.rmtree(case_dir.parent, ignore_errors=True)
        case_dir.mkdir(parents=True, exist_ok=True)

        input_bs = case_dir / "input.bs"
        output_md = case_dir / "output.md"

        fixture = {
            "id": "merge-model",
            "title": "Merge Model",
            "categories": [
                {
                    "id": "items",
                    "title": "Items",
                    "items": [
                        {"id": "kept-definition", "name": "Kept definition", "deps": []},
                    ],
                }
            ],
        }
        input_bs.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
        output_md.write_text(
            "\n".join(
                [
                    '<a id="merge-model"></a>',
                    "# Merge Model",
                    "",
                    '<a id="items"></a>',
                    "## Items",
                    "",
                    '<a id="kept-definition"></a>',
                    "### Kept definition",
                    "",
                    "Definition to keep.",
                    "",
                    '<a id="only-in-md"></a>',
                    "### Only in md",
                    "",
                    "This would be deleted.",
                    "",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "to-md",
                str(input_bs),
                "-o",
                str(output_md),
                "--allow-delete-missing-items",
            ],
            check=True,
            cwd=ROOT,
        )

        merged = output_md.read_text(encoding="utf-8")
        self.assertIn("Definition to keep.", merged)
        self.assertNotIn("Only in md", merged)

    def test_to_md_offers_replace_for_one_for_one_item_mismatch(self) -> None:
        case_dir = BUILD_DIR / "merge_replace_suggestion_fixture" / "bs-to-md"
        shutil.rmtree(case_dir.parent, ignore_errors=True)
        case_dir.mkdir(parents=True, exist_ok=True)

        input_bs = case_dir / "input.bs"
        output_md = case_dir / "output.md"

        fixture = {
            "id": "merge-model",
            "title": "Merge Model",
            "categories": [
                {
                    "id": "items",
                    "title": "Items",
                    "items": [
                        {"id": "replacement-item", "name": "Replacement item", "deps": []},
                    ],
                }
            ],
        }
        input_bs.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
        output_md.write_text(
            "\n".join(
                [
                    '<a id="merge-model"></a>',
                    "# Merge Model",
                    "",
                    '<a id="items"></a>',
                    "## Items",
                    "",
                    '<a id="only-in-md"></a>',
                    "### Only in md",
                    "",
                    "This should be offered for replacement.",
                    "",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        result = subprocess.run(
            [sys.executable, str(SCRIPT), "to-md", str(input_bs), "-o", str(output_md)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            input="n\n",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            "Replace the existing Markdown definition with the new item id? [y/N]:",
            result.stdout,
        )
        self.assertIn("Replacement was declined", result.stderr)

    def test_to_md_can_replace_item_definition(self) -> None:
        case_dir = BUILD_DIR / "merge_replace_apply_fixture" / "bs-to-md"
        shutil.rmtree(case_dir.parent, ignore_errors=True)
        case_dir.mkdir(parents=True, exist_ok=True)

        input_bs = case_dir / "input.bs"
        output_md = case_dir / "output.md"

        fixture = {
            "id": "merge-model",
            "title": "Merge Model",
            "categories": [
                {
                    "id": "items",
                    "title": "Items",
                    "items": [
                        {
                            "id": "replacement-item",
                            "name": "Replacement item",
                            "stage": 2,
                            "deps": [],
                        }
                    ],
                }
            ],
        }
        input_bs.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
        output_md.write_text(
            "\n".join(
                [
                    '<a id="merge-model"></a>',
                    "# Merge Model",
                    "",
                    '<a id="items"></a>',
                    "## Items",
                    "",
                    '<a id="only-in-md"></a>',
                    "### Only in md",
                    "",
                    "This definition should move to the replacement item.",
                    "",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "to-md",
                str(input_bs),
                "-o",
                str(output_md),
            ],
            input="y\n",
            text=True,
            check=True,
            cwd=ROOT,
        )

        merged = output_md.read_text(encoding="utf-8")
        self.assertIn('<a id="replacement-item"></a>', merged)
        self.assertIn("This definition should move to the replacement item.", merged)
        self.assertIn("Stage: 2", merged)
        self.assertNotIn("Only in md", merged)


if __name__ == "__main__":
    unittest.main()
