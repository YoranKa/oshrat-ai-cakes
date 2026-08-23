"""Generate catalog images with gpt-image-1 and populate the public gallery.

Usage (from ``backend/`` with the venv active):

    python scripts/seed_gallery.py                # only entries missing an image
    python scripts/seed_gallery.py --force        # regenerate every entry
    python scripts/seed_gallery.py --only unicorn chocolate-classic

Every generated image costs money, so the default run skips entries whose
gallery row already points at the storage bucket.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas.cake import CakeSpecification  # noqa: E402
from scripts.catalog_items import CATALOG  # noqa: E402
from services import image_service, openai_service, supabase_service  # noqa: E402

STORAGE_PREFIX = "gallery"


def existing_rows() -> dict[str, dict]:
    """Map title -> gallery row, so re-runs update instead of duplicating."""
    result = supabase_service.table("gallery").select("*").execute()
    return {row["title"]: row for row in (result.data or [])}


def needs_image(row: dict | None) -> bool:
    return not row or STORAGE_PREFIX not in (row.get("image_url") or "")


def seed_entry(entry: dict, row: dict | None) -> str:
    spec = CakeSpecification(**entry["spec"])
    prompt = image_service.build_image_prompt(spec)

    image_bytes = openai_service.generate_image(prompt)
    storage_path = f"{STORAGE_PREFIX}/{entry['slug']}.png"
    image_url = supabase_service.upload_image(storage_path, image_bytes)

    payload = {
        "title": entry["title"],
        "description": entry["description"],
        "image_url": image_url,
        "cake_specification": spec.model_dump(exclude_none=True),
        "active": True,
    }

    table = supabase_service.table("gallery")
    if row:
        table.update(payload).eq("id", row["id"]).execute()
    else:
        table.insert(payload).execute()
    return image_url


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="regenerate even if an image exists")
    parser.add_argument("--only", nargs="*", default=None, help="limit to these slugs")
    args = parser.parse_args()

    rows = existing_rows()
    selected = [e for e in CATALOG if args.only is None or e["slug"] in args.only]

    generated, skipped, failed = 0, 0, 0
    for entry in selected:
        row = rows.get(entry["title"])
        if not args.force and not needs_image(row):
            print(f"skip     {entry['slug']} (image already in storage)")
            skipped += 1
            continue
        try:
            url = seed_entry(entry, row)
            print(f"seeded   {entry['slug']} -> {url}")
            generated += 1
        except Exception as error:  # noqa: BLE001 - report and continue the batch
            print(f"FAILED   {entry['slug']}: {error}")
            failed += 1

    print(f"\ngenerated={generated} skipped={skipped} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
