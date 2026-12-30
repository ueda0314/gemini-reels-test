"""Verify production review evidence before rendering, or print draft digests."""
import hashlib
import json
from pathlib import Path
import sys

SAMPLES = {"sample-welcome", "sample-quiz", "sample-explain"}


def digest(path):
    content = json.loads(path.read_text(encoding="utf-8"))
    canonical = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def check(folder):
    if folder.name in SAMPLES:
        return []
    try:
        record = json.loads((folder / "review.json").read_text(encoding="utf-8"))
        errors = []
        for name in ("script", "sources"):
            if record.get(name + "_sha256") != digest(folder / (name + ".json")):
                errors.append(name + ".json がレビュー後に変更されています")
        review = record.get("beginner_review", {})
        if review.get("result") != "pass" or not all(filled(review.get(k)) for k in ("reviewer", "understood", "changes")):
            errors.append("初心者レビューの合格結果、理解内容、改善記録が必要です")
        if record.get("fact_check") != "pass":
            errors.append("裏取りが未完了です")
        approval = record.get("owner_approval", {})
        if approval.get("status") != "approved" or not filled(approval.get("reference")):
            errors.append("持ち主の台本承認の記録が必要です")
        return errors
    except (OSError, ValueError, AttributeError, TypeError):
        return ["review.json と script.json・sources.json の記録を確認してください"]


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if "--digests" in sys.argv:
        print(json.dumps({name + "_sha256": digest(folder / (name + ".json")) for name in ("script", "sources")}, indent=2))
    else:
        errors = check(folder)
        print("初心者レビュー・裏取り・台本承認: " + ("✗ " + " / ".join(errors) if errors else "✓ 確認済み"))
        sys.exit(bool(errors))
