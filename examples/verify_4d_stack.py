"""Read-only check of the ST10010 ZDC12 near and near-mid time stacks."""
import argparse
import hashlib
from pathlib import Path
import sys

NAMES = tuple(
    f"ST10010ZDC12-PZ-PSDM-KIRCH-{band}-T.MIG_FIN.POST_STACK.3D.JS-017534.segy"
    for band in ("NEAR", "NEAR-MID")
)
EXPECTED = "557d333508b9e2680010d76d0de9fbc7f81d561b8e9306e06d0bf1a3a6dbc8dc"


def compare(first, second):
    """Compare through EOF, retaining both full digests even on a mismatch."""
    if first.samefile(second):
        raise ValueError("Both paths resolve to the same file. Check separate copies.")
    hashes = [hashlib.sha256(), hashlib.sha256()]
    sizes = [0, 0]
    identical = True
    with first.open("rb") as a, second.open("rb") as b:
        while True:
            blocks = a.read(1024 * 1024), b.read(1024 * 1024)
            if not any(blocks):
                break
            if blocks[0] != blocks[1]:
                identical = False
            for i, block in enumerate(blocks):
                hashes[i].update(block)
                sizes[i] += len(block)
    return identical, [(size, h.hexdigest()) for size, h in zip(sizes, hashes)]


def main(directory):
    try:
        identical, results = compare(*(directory / name for name in NAMES))
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    for name, (size, digest) in zip(NAMES, results):
        print(f"{name}  {size} bytes  SHA256 {digest}")
    if not identical:
        print("Files differ. Review the version and headers.")
        return 1
    if results[0][1] != EXPECTED:
        print("Identical files with an unfamiliar digest. Review before use.")
        return 1
    print("Byte-identical. Both match the documented near-stack digest.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local 4D Stacks directory")
    sys.exit(main(parser.parse_args().directory))
