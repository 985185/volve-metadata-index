"""Compare well labels in a Volve CSV export against the frozen catalog."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path


def read_labels(path):
    """Keep the exact dataset path as the key, including any URI prefix."""
    labels = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        header = rows.fieldnames or []
        if not {"well", "path"} <= set(header) or len(set(header)) != len(header):
            raise ValueError(f"{path}: expected unique columns including well and path")
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{rows.line_num}: wrong field count")
            key = row["path"]
            if not key.strip() or key in labels:
                raise ValueError(f"{path}:{rows.line_num}: empty or duplicate path")
            labels[key] = row["well"]
    return labels


def classify(reference, exported):
    """Compare spellings only. Never infer a wellbore ID from a path."""
    if reference is None:
        return "path_not_in_catalog"
    if not reference.strip() and not exported.strip():
        return "both_blank"
    if "&" in reference or "&" in exported:
        return "grouped"
    if not reference.strip() or not exported.strip():
        return "one_blank"
    if reference == exported:
        return "same_label"
    # Only the block separator varies in e.g. 15_9-F-1A and 15/9-F-1A.
    # Do not collapse branches, or expand a 19_S spelling to 19 SR.
    pattern = r"15[/_]9-((?:F-\d+|19)[A-Z0-9]*)"
    left = re.fullmatch(pattern, reference)
    right = re.fullmatch(pattern, exported)
    if left and right and left.group(1) == right.group(1):
        return "separator_only"
    return "different_label"


def compare(catalog, export, details=False):
    """One outcome per export path. Catalog-only paths are expected in a subset."""
    counts = Counter()
    for path, label in export.items():
        original = catalog.get(path)
        status = classify(original, label)
        counts[status] += 1
        if details and status not in {"same_label", "both_blank", "separator_only"}:
            print(json.dumps(dict(status=status, path=path, catalog=original, export=label)))
    return dict(export_rows=len(export), counts=dict(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="extracted volve_catalog_v1.csv")
    parser.add_argument("export", type=Path, help="one extracted CSV subset")
    parser.add_argument("--details", action="store_true",
                        help="print one JSON line per review item before the summary")
    args = parser.parse_args()
    try:
        result = compare(read_labels(args.catalog), read_labels(args.export), args.details)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
