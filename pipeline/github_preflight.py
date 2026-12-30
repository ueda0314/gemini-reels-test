"""Verify GitHub access and optionally create the actual production branch.
Usage: python3 pipeline/github_preflight.py OWNER/REPO [reel/SLUG]
Requires authenticated GitHub CLI. Never prints credentials.
"""
import json
import re
import subprocess
import sys


def api(*args):
    result = subprocess.run(["gh", "api", *args], text=True, capture_output=True)
    if result.returncode:
        match = re.search(r"HTTP (\d+)", result.stderr)
        code = match.group(1) if match else "unknown"
        sys.exit("GitHub API failed (" + code + "). See docs/github-workflow.md; no browser retry.")
    return json.loads(result.stdout)


def main():
    if len(sys.argv) not in (2, 3) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", sys.argv[1]):
        sys.exit(__doc__)
    repo = sys.argv[1]
    branch = sys.argv[2] if len(sys.argv) == 3 else None
    if branch and not re.fullmatch(r"reel/[a-z0-9_-]+", branch):
        sys.exit("動画用ブランチは reel/<slug> にしてください")
    info = api("repos/" + repo)
    if info.get("archived") or info.get("permissions", {}).get("push") is False:
        sys.exit("対象のリポジトリは書き込みできません。docs/github-workflow.md を確認してください")
    base = api(f"repos/{repo}/git/ref/heads/{info['default_branch']}")
    if branch:
        api(f"repos/{repo}/git/refs", "-f", "ref=refs/heads/" + branch, "-f", "sha=" + base["object"]["sha"])
        print("制作ブランチ作成成功。既存ブランチの再利用は対象を確認して行ってください。")
    else:
        print("読み取り成功。書き込みは実際の制作ブランチ作成で確認します。")
    print("PR・Actions・Issue の権限と通知は docs/github-workflow.md を確認してください")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        sys.exit("gh が見つかりません。GitHub コネクタまたはクラウドの gh を利用してください")
