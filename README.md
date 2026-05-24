# bs-md

`bs-md.py` converts Blockscape-style `.bs` JSON data to Markdown and back again.

## Reference `.bs`

This tool is shaped around the Blockscape `.bs` format. A concrete upstream reference file is:

- `https://raw.githubusercontent.com/pwright/blockscape/main/svelte/public/planets.bs`

The local fixtures in this repo are:

- [bs.bs](/Users/paulwright/repos/bs-md/bs.bs)
- [series.bs](/Users/paulwright/repos/bs-md/series.bs)

## Usage

Convert `.bs` or JSON to Markdown:

```bash
python3 bs-md.py to-md series.bs -o series.md
```

By default, `to-md` preserves existing item definitions if it can find an existing Markdown file to merge from. It checks the output path first, then a sibling Markdown file with the same basename as the input.

If the existing Markdown contains item definitions whose ids are not present in the input `.bs`/JSON, `to-md` stops with an error by default instead of silently deleting them.
If there is a one-for-one mismatch, where Markdown has one old item id and `.bs` has one new item id, `to-md` offers an in-process replacement prompt so the existing definition can move to the new id.

If you want to force a specific merge source:

```bash
python3 bs-md.py to-md vms.bs -o vms.md --merge-from vms.md
```

If you want a fresh render with no preserved definitions:

```bash
python3 bs-md.py to-md vms.bs -o vms.md --no-merge
```

If you want to allow Markdown-only item definitions to be removed during merge:

```bash
python3 bs-md.py to-md vms.bs -o vms.md --allow-delete-missing-items
```

Reverse item order within each category when writing Markdown:

```bash
python3 bs-md.py to-md series.bs -o series.md --reverse
```

Convert Markdown back to `.bs`/JSON:

```bash
python3 bs-md.py to-json series.md -o roundtrip.bs
```

If the Markdown represents item order in reverse, restore canonical JSON order on import:

```bash
python3 bs-md.py to-json series.md -o roundtrip.bs --reverse
```

## Markdown Schema

The converter preserves these fields:

- Model: `id`, `title`, `abstract`, `seriesId`, `backgroundUrl`, `categories`
- Category: `id`, `title`, `items`
- Item: `id`, `name`, `stage`, `deps`, `logo`, `external`, `color`

Single-model inputs are marked in the generated Markdown with a hidden comment so `to-json` can restore an object instead of a one-element array.

When `to-md` merges into an existing Markdown file, item body text under `###` headings is preserved by item id while stage/dependency/ordering metadata is refreshed from the `.bs` input.
If merge would remove item definitions that exist only in Markdown, the command fails unless `--allow-delete-missing-items` is provided.
If the mismatch is a one-for-one rename, `to-md` offers to move the existing definition body to the new item id during the same run.

## Merge Behavior

Identity rules:

- Item identity is based on item `id` only.
- Category identity is based on category `id` only for structure and heading generation.
- Item `name`, category `title`, and model `title` are treated as metadata, not identity.

What `to-md` takes from `.bs`:

- model order
- category order
- item order
- item `name`
- category `title`
- model `title`
- model `abstract`
- model metadata such as `seriesId` and `backgroundUrl`
- item metadata such as `stage`, `deps`, `logo`, `external`, and `color`

What `to-md` preserves from existing Markdown:

- item body text under `###` headings, matched by item `id`

What is not preserved from existing Markdown:

- category body text
- category-local prose outside item bodies
- item definitions for ids that are no longer present in `.bs`, unless they are explicitly moved through the interactive one-for-one replacement prompt

Same id, changed metadata:

- If an item keeps the same `id` but its `name` changes in `.bs`, the `###` heading is updated to the new `.bs` name and the existing item definition body is kept.
- If a category keeps the same `id` but its `title` changes in `.bs`, the `##` heading is updated to the new `.bs` title.
- If an item keeps the same `id` but moves to a different category in `.bs`, it moves to that category and keeps its existing item definition body.

Conflict handling:

- If `.bs` has extra items not present in Markdown, they are added to the generated Markdown.
- If Markdown has extra items not present in `.bs`, `to-md` stops by default before deleting them.
- If there is exactly one Markdown-only item id and one `.bs`-only item id, `to-md` offers an interactive replacement prompt during the same run.
- If you decline that prompt, the command stops and does not rewrite the file.
- If you really want Markdown-only item definitions removed, use `--allow-delete-missing-items`.

## Prompting An LLM

If you want an LLM to generate Markdown that `bs-md.py to-json` can parse cleanly, ask it to produce the exact structural format used by this tool.

Required structure:

- each model starts with `<a id="model-id"></a>` followed by `# Model Title`
- each category starts with `<a id="category-id"></a>` followed by `## Category Title`
- each item starts with `<a id="item-id"></a>` followed by `### Item Name`
- optional dependencies go on a single line as:
  `Depends On: [item-a](#item-a), [item-b](#item-b)`
- item definition text goes below the metadata lines as normal paragraphs
- use blank lines between sections as in the examples in this repo

Fields to include:

- model `id`
- model `title`
- optional model `abstract`
- category `id`
- category `title`
- item `id`
- item `name`
- optional item `deps`
- optional item definition text

Fields to ignore:

- `Stage`

Suggested prompt:

```text
Produce Markdown in a strict schema format.

Requirements:
- For each model, write an HTML anchor line exactly like: <a id="model-id"></a>
- Then write a level-1 heading exactly like: # Model Title
- If there is an abstract, place it as plain prose under the model heading.
- For each category, write an anchor line exactly like: <a id="category-id"></a>
- Then write a level-2 heading exactly like: ## Category Title
- For each item, write an anchor line exactly like: <a id="item-id"></a>
- Then write a level-3 heading exactly like: ### Item Name
- If the item has dependencies, write one line exactly like:
  Depends On: [dep-one](#dep-one), [dep-two](#dep-two)
- Do not include Stage lines.
- After the dependency line, include a short definition paragraph for the item when available.
- Do not use bullet lists for items instead of headings.
- Do not invent extra wrapper sections.
- Preserve ids exactly.
- Output only the Markdown.
```

Minimal example:

```md
<a id="example-model"></a>
# Example Model

Short abstract for the model.

<a id="example-category"></a>
## Example Category

<a id="example-item"></a>
### Example Item
Depends On: [another-item](#another-item)

Definition text for the item.
```

## Tests

Run the suite with:

```bash
python3 -m unittest discover -s tests -v
```

The tests are in [tests/test_bs_md.py](/Users/paulwright/repos/bs-md/tests/test_bs_md.py:1). They are end-to-end CLI tests, not just function tests, so they validate the real files the script writes.

Each test creates a directory under `build/<test>/` containing:

- `bs-to-md/input.bs`: the source fixture written for that test
- `bs-to-md/output.md`: Markdown generated by `to-md`
- `md-to-bs/input.md`: the Markdown fed into `to-json`
- `md-to-bs/output.bs`: JSON generated by `to-json`

The directory names make the exercised direction explicit: the current suite validates `.bs -> .md -> .bs` round-trips. It does not yet include separate hand-authored Markdown fixtures as primary inputs.

Current test cases:

- `single_model_fixture`: verifies a single Blockscape model round-trips as an object
- `series_fixture`: verifies a series file round-trips as an array
- `metadata_and_stage_fixture`: verifies `abstract`, `seriesId`, `backgroundUrl`, `stage`, `deps`, `logo`, `external`, and `color`
- `reverse_item_order_fixture`: verifies `--reverse` on both `to-md` and `to-json`
- `merge_existing_md_fixture`: verifies `to-md` preserves existing item definitions by default
- `merge_conflict_fixture`: verifies `to-md` refuses to drop Markdown-only item definitions by default
- `merge_conflict_override_fixture`: verifies `--allow-delete-missing-items` permits that deletion
- `merge_replace_suggestion_fixture`: verifies one-for-one mismatch offers an in-process replacement prompt
- `merge_replace_apply_fixture`: verifies accepting that prompt moves the existing definition to the new item id
