"""Build the standalone app (index.html) from the shared source (src/app.html).

src/app.html is the one place the app is edited. It also runs as a claude.ai artifact,
which uses Google Fonts and CDN libraries. This script turns it into a normal web page
that uses the bundled fonts and libraries, adds the install manifest and offline worker.

    python3 tools/build.py
"""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / "src" / "app.html").read_text(encoding="utf-8")

reset = re.search(r"<head>(.*?)</head><body>", s, re.S).group(1)
body = s[s.index("<body>") + 6:]
body = re.sub(r"\s*<title>[^<]*</title>\n", "\n", body, count=1)
body = body.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
body = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\n<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2[^"]+">\n', "", body)
a = body.index("<style>"); b = body.index("</style>", a) + len("</style>")
app_style, body = body[a:b], body[:a] + body[b:]
reset = re.sub(r"<meta[^>]*>", "", reset).strip()

head = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>필기 노트</title>
<meta name="theme-color" content="#f1f3f5" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#14171b" media="(prefers-color-scheme: dark)">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="필기 노트">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="stylesheet" href="fonts.css">
{reset}
{app_style}
</head>
<body>"""
out = head + body

# libraries come only from the bundled copies
out, n = re.subn(r'\s*,\s*"https://cdnjs\.cloudflare\.com/[^"]+"', "", out)
out = out.replace("인터넷 연결을 확인하고 다시 시도해 주세요.", "잠시 후 다시 시도해 주세요.")
# offline worker, when served over http(s)
tail = "\nboot();\n"
assert tail in out
out = out.replace(tail, '\nboot();\nif ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(() => {}));\n', 1)
leftover = sorted(set(re.findall(r"https?://[A-Za-z0-9.-]+", out)) - {"http://www.w3.org"})
assert not leftover, f"outside links left in index.html: {leftover}"
(root / "index.html").write_text(out, encoding="utf-8")
print("index.html built,", len(out), "bytes")
