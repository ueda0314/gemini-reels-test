"""台本の自動チェック（動画を作る前）。形・型の順番・出典・数字を確かめる。
usage: python3 pipeline/check_script.py videos/<slug>/script.json     ✗ があれば終了コード 1

数字の確かめ方: 台本に出てくる数字は、videos/<slug>/sources.json の引用（原文）の中に無ければならない。
  sources.json: [{"claim": "台本の主張", "quote": "資料の原文そのまま", "url": "https://..."}]
同梱の見本3本だけは、出典サイトと数字の照合をしない。
"""
import json, os, re, sys, unicodedata
from site_policy import allowed
from check_review import SAMPLES

NG = ["必ず治", "絶対に治", "必ず痩せ", "必ずもうか", "必ず儲か", "絶対に儲", "誰でも稼", "100%治"]
NUM = re.compile(r"\d+(?:\.\d+)?")


def nums(t):
    return [n for n in NUM.findall(unicodedata.normalize("NFKC", t).replace(",", ""))]


def check(path):
    bad = []
    slug = os.path.basename(os.path.dirname(os.path.abspath(path)))
    try:
        sp = json.load(open(path, encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"JSON の書き方がまちがっています: {e.lineno}行目 {e.msg}"]
    if not re.fullmatch(r"[a-z0-9_-]+", slug):
        bad.append("フォルダ名は英小文字・数字・ハイフンだけにする")
    for k in ("scenes", "citation", "caption", "template"):
        if not sp.get(k):
            bad.append(f"「{k}」がありません")
    if bad:
        return bad
    sc = sp["scenes"]; ids = [s.get("id") for s in sc]
    if len(set(ids)) != len(ids):
        bad.append("場面の id が重複しています")
    if ids[0] != "hook":
        bad.append("最初の場面の id は hook にする（最初の3秒で引きつける場面）")
    for s in sc:
        n = f"場面「{s.get('id')}」"
        if not s.get("say"):
            bad.append(f"{n}: say（ナレーション）がありません"); continue
        if len(s["say"]) > 62:
            bad.append(f"{n}: ナレーションが {len(s['say'])}文字です（62文字まで。2つの場面に分ける）")
        if len(s.get("head", [])) > 2:
            bad.append(f"{n}: 見出しは2行まで")
        bad += [f"{n}: 見出し「{h}」が長すぎます（13文字まで）" for h in s.get("head", []) if len(h) > 13]
        if not s.get("acts"):
            bad.append(f"{n}: 動き（acts）がありません")
        if slug not in SAMPLES and (sp["template"] == "journey" or any(a.get("do") in ("show", "reveal", "grid", "bars") for a in s.get("acts", []))):
            if not isinstance(s.get("focus"), str) or not s["focus"].strip():
                bad.append(f"{n}: 見せたい主役のIDを focus に指定する")
        bad += [f"{n}: 言い切りの表現「{w}」は使わない" for w in NG if w in s["say"]]
    if len(sc[0]["say"]) > 34:
        bad.append(f"最初の場面が長すぎます（{len(sc[0]['say'])}文字。34文字まで）")
    acts = {s["id"]: [a.get("do") for a in s.get("acts", [])] for s in sc}
    ans = sp.get("answer")
    if sp["template"] == "quiz":
        cnt = [i for i, x in enumerate(ids) if "count" in acts[x]]; rev = [i for i, x in enumerate(ids) if "reveal" in acts[x]]
        if not ans: bad.append("クイズには answer（答え）が必要です")
        if not cnt or not rev or rev[0] != cnt[-1] + 1: bad.append("クイズは「考える時間（count）」のすぐ次の場面で答え（reveal）を出す")
        if ans and ans in sp["caption"] + sp["citation"].get("note", "") + " ".join(sp.get("hashtags", [])):
            bad.append(f"投稿文・注意書き・ハッシュタグに、答え「{ans}」が出ています")
        if ans: bad += [f"場面「{s['id']}」: 答え「{ans}」を先に言っています" for s in sc[: rev[0] if rev else 0] if ans in s["say"] + "".join(s.get("head", []))]
    elif sp["template"] == "explain":
        if "predict" not in ids or "result" not in ids or ids.index("result") != ids.index("predict") + 1:
            bad.append("解説は「予想（predict）」のすぐ次に「結果（result）」を置く")
    elif sp["template"] == "ranking":
        r = [x for x in ids if re.fullmatch(r"rank\d", x)]
        if len(r) < 3 or r != sorted(r, reverse=True) or r[-1] != "rank1": bad.append("ランキングは rank3 → rank2 → rank1 の順に並べる")
    elif sp["template"] == "journey":
        # Each historical attempt follows the same causal order. At least one cycle.
        cycles = [x for x in ids if re.fullmatch(r"try[1-9]\d*", x)]
        expected = ["hook", "start"]
        for n in range(1, len(cycles) + 1):
            expected.extend(f"{phase}{n}" for phase in ("try", "problem", "improve", "why"))
        expected.extend(("result", "end"))
        if not cycles or ids != expected:
            bad.append("試行錯誤型は hook → start → try1 → problem1 → improve1 → why1（必要なら続く試行）→ result → end の順にする")
    elif sp["template"] != "welcome" or slug != "sample-welcome":
        bad.append("template は quiz / explain / ranking / journey のどれか")
    urls = sp["citation"].get("urls", [])
    if not urls and slug != "sample-welcome":
        bad.append("citation.urls（出典の URL）がありません")
    if slug not in SAMPLES:
        for u in urls:
            if not allowed(u):
                bad.append("citation.urls に許可一覧の外のURLがあります")
        sp_ = os.path.join(os.path.dirname(path), "sources.json")
        q = json.load(open(sp_, encoding="utf-8")) if os.path.exists(sp_) else []
        if not q:
            bad.append("sources.json（資料の原文の引用）がありません")
        for source in q:
            if not source.get("claim") or not source.get("quote") or not allowed(source.get("url", "")):
                bad.append("sources.json の主張・原文・許可済みURLを確認してください")
            elif source["url"] not in urls:
                bad.append("sources.json のURLを citation.urls にも記録してください")
        have = set(nums(" ".join(x.get("quote", "") for x in q)))
        for s in sc:
            t = s["say"] + " " + " ".join(s.get("head", [])) + " " + " ".join(str(b.get("value", "")) + " " + str(b.get("text", "")) for a in s.get("acts", []) for b in a.get("bars", [])) + " " + " ".join(str(a.get("text", "")) for a in s.get("acts", []))
            t = re.sub(r"(第|その|材料|ヒント|No\.?)\s*\d+|\d+\s*(つ|位|番目)", " ", unicodedata.normalize("NFKC", t))
            miss = sorted({x for x in nums(t) if x not in have})
            if miss:
                bad.append(f"場面「{s['id']}」: 数字 {'・'.join(miss)} が sources.json の引用に見つかりません")
    return bad


if __name__ == "__main__":
    b = check(sys.argv[1])
    print("## 📝 台本の自動チェック: " + (f"✗ 直すところが {len(b)} 件" if b else "✓ 問題なし"))
    print("\n".join("- ✗ " + x for x in b))
    sys.exit(1 if b else 0)
