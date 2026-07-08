#!/usr/bin/env python3
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


DEFAULT_NDJSON = Path(__file__).with_name("passenger-detection.ndjson")
DEFAULT_OUTPUT_DIR = Path(__file__).with_name("Data-oms-Unlabelled")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Download image files referenced by an Ultralytics NDJSON dataset."
    )
    parser.add_argument(
        "--ndjson",
        type=Path,
        default=DEFAULT_NDJSON,
        help=f"Path to the NDJSON file. Default: {DEFAULT_NDJSON}",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directory where images will be saved. Default: {DEFAULT_OUTPUT_DIR}",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        help="Number of concurrent downloads. Default: 8",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=3,
        help="Retries per image. Default: 3",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="Request timeout in seconds. Default: 60",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Download again even if the target file already exists.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only parse and report how many images would be downloaded.",
    )
    return parser.parse_args()


def load_image_items(ndjson_path):
    items = []
    with ndjson_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc

            if record.get("type") != "image":
                continue

            file_name = record.get("file")
            url = record.get("url")
            if not file_name or not url:
                continue

            items.append({"file": Path(file_name).name, "url": url})
    return items


def download_one(item, output_dir, retries, timeout, overwrite):
    target = output_dir / item["file"]
    part = target.with_suffix(target.suffix + ".part")

    if target.exists() and target.stat().st_size > 0 and not overwrite:
        return "skipped", item["file"], None

    last_error = None
    request = urllib.request.Request(
        item["url"],
        headers={"User-Agent": "Mozilla/5.0 image-downloader"},
    )

    for attempt in range(1, retries + 1):
        try:
            if part.exists():
                part.unlink()

            with urllib.request.urlopen(request, timeout=timeout) as response:
                with part.open("wb") as handle:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        handle.write(chunk)

            if not part.exists() or part.stat().st_size == 0:
                raise RuntimeError("downloaded file is empty")

            os.replace(part, target)
            return "downloaded", item["file"], None
        except (urllib.error.URLError, TimeoutError, OSError, RuntimeError) as exc:
            last_error = str(exc)
            try:
                if part.exists():
                    part.unlink()
            except OSError:
                pass
            if attempt < retries:
                time.sleep(min(2 * attempt, 10))

    return "failed", item["file"], last_error


def write_failures(output_dir, failures):
    failed_path = output_dir / "_download_failed.txt"
    if failures:
        with failed_path.open("w", encoding="utf-8") as handle:
            for file_name, error in failures:
                handle.write(f"{file_name}\t{error}\n")
        return failed_path

    if failed_path.exists():
        failed_path.unlink()
    return None


def main():
    args = parse_args()

    if args.workers < 1:
        print("--workers must be at least 1", file=sys.stderr)
        return 2
    if args.retries < 1:
        print("--retries must be at least 1", file=sys.stderr)
        return 2

    ndjson_path = args.ndjson.resolve()
    output_dir = args.output_dir.resolve()

    if not ndjson_path.exists():
        print(f"NDJSON file not found: {ndjson_path}", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)
    items = load_image_items(ndjson_path)

    print(f"NDJSON: {ndjson_path}")
    print(f"Output: {output_dir}")
    print(f"Images: {len(items)}")

    if args.dry_run:
        return 0

    counts = {"downloaded": 0, "skipped": 0, "failed": 0}
    failures = []
    total = len(items)
    completed = 0

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [
            executor.submit(
                download_one,
                item,
                output_dir,
                args.retries,
                args.timeout,
                args.overwrite,
            )
            for item in items
        ]

        for future in as_completed(futures):
            status, file_name, error = future.result()
            counts[status] += 1
            completed += 1

            if status == "failed":
                failures.append((file_name, error))

            if completed == total or completed % 50 == 0:
                print(
                    "Progress: "
                    f"{completed}/{total} "
                    f"downloaded={counts['downloaded']} "
                    f"skipped={counts['skipped']} "
                    f"failed={counts['failed']}",
                    flush=True,
                )

    failed_path = write_failures(output_dir, failures)

    print(
        "Done: "
        f"downloaded={counts['downloaded']} "
        f"skipped={counts['skipped']} "
        f"failed={counts['failed']}"
    )
    if failed_path:
        print(f"Failed list: {failed_path}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
