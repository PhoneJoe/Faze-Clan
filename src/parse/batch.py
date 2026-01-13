import argparse
import os
import glob
import json
from .parser import parse

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in_dir", default="data/samples")
    ap.add_argument("--out_dir", default="sample_outputs")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    imgs = sorted(glob.glob(os.path.join(args.in_dir, "*.*")))
    if not imgs:
        print("[WARN] no images found in", args.in_dir)
        return

    for p in imgs:
        base = os.path.splitext(os.path.basename(p))[0]
        out = os.path.join(args.out_dir, f"{base}.receipt.json")
        receipt = parse(p)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(receipt, f, ensure_ascii=False, indent=2)
        print("[OK]", out)

if __name__ == "__main__":
    main()
