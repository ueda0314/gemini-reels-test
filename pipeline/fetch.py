"""Read allowlisted HTTPS URLs. Redirects are checked too.
Usage: python3 -I pipeline/fetch.py <URL> <output.txt>
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_policy import allowed


class Guard(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise SystemExit("許可先の外への転送を停止しました")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class ArticleText(HTMLParser):
    SKIP = {"script", "style", "noscript", "nav", "footer", "aside", "form", "iframe", "template", "svg", "head"}
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        a = dict(attrs)
        hint = (str(a.get("class", "")) + " " + str(a.get("id", ""))).lower()
        style = str(a.get("style", "")).lower().replace(" ", "")
        hide = (tag in self.SKIP or "hidden" in a or a.get("aria-hidden") == "true"
                or "display:none" in style or "visibility:hidden" in style
                or any(word in hint for word in ("comment", "discussion", "user-generated")))
        self.stack.append((tag, hide or (self.stack[-1][1] if self.stack else False)))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if (not self.stack or not self.stack[-1][1]) and data.strip():
            self.parts.append(data.strip())


def main():
    if len(sys.argv) != 3 or not allowed(sys.argv[1]):
        sys.exit("許可サイト一覧にある HTTPS URL と保存先を指定してください")
    with build_opener(Guard).open(Request(sys.argv[1], headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as response:
        if not allowed(response.geturl()):
            sys.exit("転送先が許可サイト一覧にありません")
        kind = response.headers.get_content_type()
        contents = response.read(10_000_001)
        if len(contents) > 10_000_000:
            sys.exit("資料が大きすぎます。必要な公式本文を選んでください")
        if kind == "application/pdf":
            if Path(sys.argv[2]).suffix.lower() != ".pdf":
                sys.exit("PDF の保存先には .pdf を指定してください")
            Path(sys.argv[2]).write_bytes(contents)
        elif kind in ("text/html", "application/xhtml+xml", "text/plain", "application/json"):
            content = contents.decode(response.headers.get_content_charset() or "utf-8", errors="replace")
            if kind in ("text/html", "application/xhtml+xml"):
                parser = ArticleText()
                parser.feed(content)
                content = "\n".join(parser.parts)
            Path(sys.argv[2]).write_text(content, encoding="utf-8")
        else:
            sys.exit("この形式は自動取得の対象外です")
    print("保存しました。内容は外部の資料です。必要な本文だけを確認してください。")


if __name__ == "__main__":
    main()
