#!/usr/bin/env python3
"""List, fetch, verify, extract, preflight, resolve and inspect Kynorbit datasets."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab.datasets import DatasetError, DatasetResolver  # noqa: E402


def _subset_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--subset", required=True)
    parser.add_argument("--version", default=None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=None, help="Override KYNORBIT_DATA_ROOT")
    parser.add_argument(
        "--extra-root",
        type=Path,
        action="append",
        default=[],
        help="Additional data root searched for existing archives/extracted trees (repeatable)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", help="List all registered dataset subsets")

    for command in ("fetch", "verify", "test", "extract", "preflight", "resolve", "status"):
        sub = subparsers.add_parser(command)
        _subset_arguments(sub)
        if command == "fetch":
            sub.add_argument(
                "--accept-noncommercial-terms",
                action="store_true",
                help="Explicitly acknowledge the manifest's user-confirmed non-commercial research scope",
            )
            sub.add_argument("--resume", action="store_true", help="Resume a .partial download using HTTP Range when supported")
        if command == "extract":
            sub.add_argument("--force", action="store_true", help="Back up an existing extracted directory before replacing it")
        if command == "preflight":
            sub.add_argument("--extracted-root", type=Path, default=None, help="Use an existing extracted directory directly")
            sub.add_argument("--no-write-reports", action="store_true")
            sub.add_argument("--no-update-manifest", action="store_true")
            sub.add_argument("--skip-archive-test", action="store_true")

    args = parser.parse_args()
    resolver = DatasetResolver(project_root=PROJECT_ROOT, data_root=args.data_root, extra_roots=args.extra_root)

    try:
        if args.command == "list":
            print(json.dumps(resolver.list_subsets(), ensure_ascii=False, indent=2))
            return 0

        subset = resolver.load_subset(args.dataset_id, args.subset, args.version)
        if args.command == "fetch":
            records = resolver.fetch_archives(
                subset,
                accept_noncommercial=args.accept_noncommercial_terms,
                resume=args.resume,
            )
            print(
                json.dumps(
                    {
                        "status": "FETCHED_PREFLIGHT_PENDING",
                        "dataset_id": subset.dataset_id,
                        "subset": subset.subset_id,
                        "archives": [
                            {
                                "file": item.file_name,
                                "bytes": item.size_bytes,
                                "sha256": item.sha256,
                                "checksum_source": item.checksum_source,
                            }
                            for item in records
                        ],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        if args.command == "verify":
            records = resolver.verify_archives(subset)
            print(
                json.dumps(
                    [
                        {
                            "file": item.file_name,
                            "path": str(item.path),
                            "bytes": item.size_bytes,
                            "sha256": item.sha256,
                            "checksum_source": item.checksum_source,
                        }
                        for item in records
                    ],
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        if args.command == "test":
            inventory = resolver.test_archives(subset)
            print(
                json.dumps(
                    [
                        {
                            "file": item["file"],
                            "bytes": item["bytes"],
                            "sha256": item["sha256"],
                            "member_count": len(item["members"]),
                            "archive_test": "PASSED",
                        }
                        for item in inventory
                    ],
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        if args.command == "extract":
            target = resolver.safe_extract(subset, force=args.force)
            print(
                json.dumps(
                    {
                        "status": "EXTRACTED_TREE_VERIFIED_PENDING",
                        "dataset_id": subset.dataset_id,
                        "subset": subset.subset_id,
                        "extracted_root": str(target),
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        if args.command == "preflight":
            result = resolver.preflight(
                subset,
                extracted_root=args.extracted_root,
                write_reports=not args.no_write_reports,
                update_manifest=not args.no_update_manifest,
                skip_archive_test=args.skip_archive_test,
            )
            print(
                json.dumps(
                    {
                        "ok": result["ok"],
                        "lifecycle_state": result["lifecycle_state"],
                        "extracted_root": result["extracted_root"],
                        "summary": result["summary"],
                        "checks": result["checks"],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0 if result["ok"] else 3

        if args.command == "resolve":
            resolved = resolver.resolve(subset)
            print(
                json.dumps(
                    {
                        "status": "RESOLVED",
                        "dataset_id": subset.dataset_id,
                        "subset": subset.subset_id,
                        "version": subset.version,
                        "path": str(resolved),
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        if args.command == "status":
            print(json.dumps(resolver.status(subset), ensure_ascii=False, indent=2))
            return 0

        raise DatasetError(f"Unsupported command: {args.command}")

    except DatasetError as exc:
        print(f"Dataset Manager error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
