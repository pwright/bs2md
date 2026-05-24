#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional

ANCHOR_RE = re.compile(r'<a\s+id="([^"]+)"></a>')
TOP_LEVEL_RE = re.compile(r"^<!--\s*bs-md-top-level:\s*(object|array)\s*-->\s*$")
HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$")
STAGE_RE = re.compile(r"^Stage:\s*(\d+)\s*$")
DEPENDS_RE = re.compile(r"^Depends On:\s*(.+)$")
SERIES_ID_RE = re.compile(r"^Series ID:\s*(.+)\s*$")
BACKGROUND_URL_RE = re.compile(r"^Background URL:\s*(.+)\s*$")
LOGO_RE = re.compile(r"^Logo:\s*(.+)\s*$")
EXTERNAL_RE = re.compile(r"^External:\s*(.+)\s*$")
COLOR_RE = re.compile(r"^Color:\s*(.+)\s*$")
LINK_RE = re.compile(r"\[[^]]*\]\(#([^)]+)\)")


def load_json(path: str) -> Any:
    if path == "-":
        return json.load(sys.stdin)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_text(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def normalize_models(data: Any) -> List[Dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    raise ValueError("Expected a JSON object or array at the top level")


def reverse_item_order(data: Any) -> Any:
    if isinstance(data, list):
        return [
            {
                **model,
                "categories": [
                    {
                        **category,
                        "items": list(reversed(category.get("items", []))),
                    }
                    for category in model.get("categories", [])
                ],
            }
            for model in data
        ]
    return {
        **data,
        "categories": [
            {
                **category,
                "items": list(reversed(category.get("items", []))),
            }
            for category in data.get("categories", [])
        ],
    }


def find_default_merge_source(input_path: str, output_path: str) -> Optional[str]:
    if output_path != "-":
        output_candidate = Path(output_path)
        if output_candidate.exists():
            return str(output_candidate)

    if input_path != "-":
        input_candidate = Path(input_path).with_suffix(".md")
        if input_candidate.exists():
            return str(input_candidate)

    return None


def collect_item_ids(data: Any) -> List[str]:
    models = normalize_models(data)
    item_ids: List[str] = []
    for model in models:
        for category in model.get("categories", []):
            for item in category.get("items", []):
                item_ids.append(item["id"])
    return item_ids


def prompt_for_item_replacement(old_item_id: str, new_item_id: str) -> bool:
    prompt = (
        f"Markdown has item '{old_item_id}' not present in the input, and the input "
        f"has new item '{new_item_id}' not present in Markdown.\n"
        f"Replace the existing Markdown definition with the new item id? [y/N]: "
    )
    try:
        answer = input(prompt)
    except EOFError as exc:
        raise ValueError(
            "Merge found a one-for-one item mismatch but could not prompt for a "
            "replacement decision. Re-run interactively or use "
            "--allow-delete-missing-items."
        ) from exc
    return answer.strip().lower() in {"y", "yes"}


def extract_item_bodies(text: str) -> Dict[str, str]:
    bodies: Dict[str, str] = {}
    current_item_id: Optional[str] = None
    current_body_lines: List[str] = []
    pending_anchor: Optional[str] = None

    def flush_item() -> None:
        nonlocal current_item_id, current_body_lines
        if current_item_id is not None:
            body = "\n".join(current_body_lines).strip()
            if body:
                bodies[current_item_id] = body
        current_item_id = None
        current_body_lines = []

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\n")
        stripped = line.strip()

        m = ANCHOR_RE.match(stripped)
        if m:
            flush_item()
            pending_anchor = m.group(1)
            continue

        m = HEADING_RE.match(line)
        if m:
            flush_item()
            level = len(m.group(1))
            if level == 3 and pending_anchor is not None:
                current_item_id = pending_anchor
            pending_anchor = None
            continue

        if current_item_id is None:
            continue

        if (
            STAGE_RE.match(stripped)
            or DEPENDS_RE.match(stripped)
            or LOGO_RE.match(stripped)
            or EXTERNAL_RE.match(stripped)
            or COLOR_RE.match(stripped)
        ):
            continue

        current_body_lines.append(line)

    flush_item()
    return bodies


def render_metadata_line(text: str) -> str:
    return f"{text}  "


def json_to_markdown(
    models: List[Dict[str, Any]],
    top_level_kind: str = "array",
    item_bodies: Optional[Dict[str, str]] = None,
) -> str:
    lines: List[str] = []
    item_bodies = item_bodies or {}

    if top_level_kind == "object":
        lines.append("<!-- bs-md-top-level: object -->")
        lines.append("")

    for model in models:
        mid = model["id"]
        title = model["title"]

        lines.append(f'<a id="{mid}"></a>')
        lines.append(f"# {title}")
        if "seriesId" in model:
            lines.append(render_metadata_line(f"Series ID: {model['seriesId']}"))
        if "backgroundUrl" in model:
            lines.append(render_metadata_line(f"Background URL: {model['backgroundUrl']}"))
        abstract = model.get("abstract")
        if "seriesId" in model or "backgroundUrl" in model or abstract:
            lines.append("")
        if abstract:
            lines.append(abstract)
            lines.append("")

        for category in model.get("categories", []):
            cid = category["id"]
            ctitle = category["title"]

            lines.append(f'<a id="{cid}"></a>')
            lines.append(f"## {ctitle}")
            lines.append("")

            for item in category.get("items", []):
                iid = item["id"]
                iname = item["name"]

                lines.append(f'<a id="{iid}"></a>')
                lines.append(f"### {iname}")

                if "stage" in item:
                    lines.append(render_metadata_line(f"Stage: {item['stage']}"))
                if "logo" in item:
                    lines.append(render_metadata_line(f"Logo: {item['logo']}"))
                if "external" in item:
                    lines.append(render_metadata_line(f"External: {item['external']}"))
                if "color" in item:
                    lines.append(render_metadata_line(f"Color: {item['color']}"))

                deps = item.get("deps") or []
                if deps:
                    dep_links = ", ".join(f"[{d}](#{d})" for d in deps)
                    lines.append(render_metadata_line(f"Depends On: {dep_links}"))

                body = item_bodies.get(iid)
                if body:
                    lines.append("")
                    lines.extend(body.split("\n"))

                lines.append("")  # blank line after each item

            # optional blank line after category block
            lines.append("")

        # blank line between models
        lines.append("")

    # strip trailing blank lines, then add single newline
    text = "\n".join(lines).rstrip() + "\n"
    return text


def markdown_to_json(text: str) -> Any:
    models: List[Dict[str, Any]] = []
    top_level_kind = "array"

    current_model: Optional[Dict[str, Any]] = None
    current_category: Optional[Dict[str, Any]] = None
    current_item: Optional[Dict[str, Any]] = None
    pending_anchor: Optional[str] = None
    abstract_lines: List[str] = []

    def flush_abstract() -> None:
        if current_model is None or current_category is not None or current_item is not None:
            abstract_lines.clear()
            return
        abstract = "\n".join(abstract_lines).strip()
        abstract_lines.clear()
        if abstract:
            current_model["abstract"] = abstract

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\n")

        m = TOP_LEVEL_RE.match(line.strip())
        if m:
            top_level_kind = m.group(1)
            continue

        # Anchor lines: <a id="..."></a>
        m = ANCHOR_RE.match(line.strip())
        if m:
            pending_anchor = m.group(1)
            continue

        # Headings: #, ##, ###
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()

            if level in (1, 2):
                flush_abstract()

            if pending_anchor is None:
                raise ValueError(
                    f"Heading '{title}' has no preceding <a id=\"...\"></a>"
                )

            if level == 1:
                current_model = {
                    "id": pending_anchor,
                    "title": title,
                    "categories": [],
                }
                models.append(current_model)
                current_category = None
                current_item = None

            elif level == 2:
                if current_model is None:
                    raise ValueError(
                        f"Category heading '{title}' before any model heading"
                    )
                current_category = {
                    "id": pending_anchor,
                    "title": title,
                    "items": [],
                }
                current_model["categories"].append(current_category)
                current_item = None

            elif level == 3:
                if current_category is None:
                    raise ValueError(
                        f"Item heading '{title}' before any category heading"
                    )
                current_item = {
                    "id": pending_anchor,
                    "name": title,
                }
                current_category["items"].append(current_item)

            pending_anchor = None
            continue

        # Stage line: Stage: N
        m = STAGE_RE.match(line.strip())
        if m and current_item is not None:
            current_item["stage"] = int(m.group(1))
            continue

        m = SERIES_ID_RE.match(line.strip())
        if m and current_model is not None and current_category is None and current_item is None:
            current_model["seriesId"] = m.group(1)
            continue

        m = BACKGROUND_URL_RE.match(line.strip())
        if m and current_model is not None and current_category is None and current_item is None:
            current_model["backgroundUrl"] = m.group(1)
            continue

        m = LOGO_RE.match(line.strip())
        if m and current_item is not None:
            current_item["logo"] = m.group(1)
            continue

        m = EXTERNAL_RE.match(line.strip())
        if m and current_item is not None:
            current_item["external"] = m.group(1)
            continue

        m = COLOR_RE.match(line.strip())
        if m and current_item is not None:
            current_item["color"] = m.group(1)
            continue

        # Depends On line: Depends On: [x](#x), [y](#y)
        m = DEPENDS_RE.match(line.strip())
        if m and current_item is not None:
            deps_text = m.group(1)
            deps = LINK_RE.findall(deps_text)
            # Only add the field if there were any deps
            if deps:
                current_item["deps"] = deps
            continue

        if current_model is not None and current_category is None and current_item is None:
            abstract_lines.append(line)

    flush_abstract()

    # If a model has no categories, we still emit categories: [] per schema
    for model in models:
        if "categories" not in model:
            model["categories"] = []

        for category in model["categories"]:
            if "items" not in category:
                category["items"] = []

    if top_level_kind == "object":
        if len(models) != 1:
            raise ValueError(
                "Markdown marked as single-object input but produced multiple models"
            )
        return models[0]

    return models


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Round-trip converter between .bs/JSON model data and Markdown."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    to_md = subparsers.add_parser("to-md", help="Convert .bs/JSON → Markdown")
    to_md.add_argument(
        "input",
        metavar="BS_OR_JSON_IN",
        help="Input .bs or JSON file (or '-' for stdin)",
    )
    to_md.add_argument(
        "-o",
        "--output",
        metavar="MD_OUT",
        default="-",
        help="Output Markdown file (default: stdout)",
    )
    to_md.add_argument(
        "--reverse",
        action="store_true",
        help="Write items in reverse order within each category",
    )
    to_md.add_argument(
        "--merge-from",
        metavar="EXISTING_MD",
        help="Preserve item definitions from this Markdown file while updating structure and metadata",
    )
    to_md.add_argument(
        "--no-merge",
        action="store_true",
        help="Do not preserve item definitions from an existing Markdown file",
    )
    to_md.add_argument(
        "--allow-delete-missing-items",
        action="store_true",
        help="Allow merge to drop item definitions that exist in Markdown but not in the input .bs/JSON",
    )

    to_json = subparsers.add_parser("to-json", help="Convert Markdown → JSON")
    to_json.add_argument(
        "input",
        metavar="MD_IN",
        help="Input Markdown file (or '-' for stdin)",
    )
    to_json.add_argument(
        "-o",
        "--output",
        metavar="JSON_OUT",
        default="-",
        help="Output JSON file (default: stdout)",
    )
    to_json.add_argument(
        "--reverse",
        action="store_true",
        help="Reverse parsed item order within each category before writing JSON",
    )

    args = parser.parse_args(argv)

    if args.command == "to-md":
        data = load_json(args.input)
        if args.reverse:
            data = reverse_item_order(data)
        item_bodies: Dict[str, str] = {}
        if not args.no_merge:
            merge_source = args.merge_from or find_default_merge_source(
                args.input,
                args.output,
            )
            if merge_source is not None:
                existing_md = load_text(merge_source)
                item_bodies = extract_item_bodies(existing_md)
                bs_item_ids = set(collect_item_ids(data))
                md_item_ids = set(item_bodies.keys())
                missing_item_ids = sorted(md_item_ids - bs_item_ids)
                extra_item_ids = sorted(bs_item_ids - md_item_ids)
                if missing_item_ids and not args.allow_delete_missing_items:
                    if len(missing_item_ids) == 1 and len(extra_item_ids) == 1:
                        should_replace = prompt_for_item_replacement(
                            missing_item_ids[0],
                            extra_item_ids[0],
                        )
                        if should_replace:
                            item_bodies[extra_item_ids[0]] = item_bodies.pop(
                                missing_item_ids[0]
                            )
                            missing_item_ids = []
                        else:
                            raise ValueError(
                                "Merge would delete Markdown-only item definitions: "
                                + ", ".join(missing_item_ids)
                                + ". Replacement was declined. Re-run with "
                                "--allow-delete-missing-items to continue anyway."
                            )
                    if missing_item_ids:
                        raise ValueError(
                            "Merge would delete Markdown-only item definitions: "
                            + ", ".join(missing_item_ids)
                            + ". Re-run with --allow-delete-missing-items to continue."
                        )
        models = normalize_models(data)
        top_level_kind = "array" if isinstance(data, list) else "object"
        md = json_to_markdown(
            models,
            top_level_kind=top_level_kind,
            item_bodies=item_bodies,
        )
        if args.output == "-":
            sys.stdout.write(md)
        else:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(md)

    elif args.command == "to-json":
        text = load_text(args.input)
        models = markdown_to_json(text)
        if args.reverse:
            models = reverse_item_order(models)
        out = json.dumps(models, indent=2)
        if args.output == "-":
            sys.stdout.write(out + "\n")
        else:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(out + "\n")


if __name__ == "__main__":
    main()
