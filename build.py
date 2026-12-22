#!/usr/bin/env python3
"""셈터 정적 사이트 빌더.

사용법:  python3 build.py            -> dist/ 에 사이트 생성
설정:    config.json (도메인, 광고 ID, 사이트 인증 코드)
새 계산기 추가: pages.py 의 TOOLS 에 항목 하나 추가 + src/js/calc.js, ui.js 에 함수 추가
같은 틀로 다른 사이트를 만들 때: 이 폴더를 복사해 config.json 과 pages.py 만 바꾸면 됨
"""
import html
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from pages import TOOLS, STATIC_PAGES, INDEX  # noqa: E402

CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
DIST = os.path.join(ROOT, "dist")
BASE = CFG["base_url"].rstrip("/")
NAME = CFG["site_name"]
TAG = CFG["site_tagline"]
def _src_hash():
    import hashlib
    h = hashlib.sha1()
    for d, _, fs in sorted(os.walk(os.path.join(ROOT, "src"))):
        for f in sorted(fs):
            h.update(open(os.path.join(d, f), "rb").read())
    return h.hexdigest()[:8]


ICONS = {
    "loan-interest": "🏦", "deposit-interest": "💰", "savings-interest": "🐷", "vat": "🧾", "year-end-tax": "📑",
    "severance-pay": "💼", "hourly-wage": "⏱️", "unemployment-benefit": "🛟", "annual-leave": "🏖️", "weekly-holiday-pay": "🗓️",
    "age": "🎂", "date-calculator": "📅", "percent": "％", "text-counter": "✍️", "pyeong": "📐", "internet-speed": "📶",
}
POPULAR = ["year-end-tax", "unemployment-benefit", "severance-pay", "loan-interest", "internet-speed", "weekly-holiday-pay"]
SISTERS = [
    ("https://hibil202.github.io/car/", "🚗", "차셈 자동차 계산기",
     "자동차세·연납 할인·취득세·할부 이자·유류비를 바로 계산해요."),
    ("https://hibil202.github.io/random-picker/", "🎲", "골라줘 랜덤 뽑기",
     "구슬 레이스, 룰렛, 사다리타기, 점심 메뉴까지 고민될 때 공정하게 정해 줘요."),
    ("https://hibil202.github.io/welfare-calculator/", "♿", "복지계산기",
     "장애인 가구가 받을 수 있는 전기·가스·통신비·자동차세 감면을 한 번에 계산해요."),
    ("https://hibil202.github.io/creator-toolkit/", "🎬", "HookCraft 크리에이터 툴킷",
     "유튜브 썸네일 미리보기, 제목 점검, 쇼츠 대본 시간 계산을 무료로 해요."),
]


def icon(slug):
    return '<i class="ic" aria-hidden="true">%s</i>' % ICONS.get(slug, "🧮")


def tool_li(x):
    return ('<li data-k="%s"><a href="/%s/">%s<b>%s</b><small>%s</small></a></li>'
            % (e(x["name"] + " " + x["short"] + " " + x.get("title", "")), x["slug"], icon(x["slug"]), e(x["name"]), e(x["short"])))


def sisters_html():
    items = "".join('<li><a href="%s">%s<b>%s</b><small>%s</small></a></li>' % (u, '<i class="ic" aria-hidden="true">%s</i>' % ic, e(n), e(d))
                    for u, ic, n, d in SISTERS)
    return '<section class="sis"><h2>함께 쓰면 좋은 무료 도구</h2><ul class="tools">%s</ul></section>' % items


VER = _src_hash()  # 파일이 바뀌면 주소가 바뀌어 브라우저가 새 파일을 받음


def e(s):
    return html.escape(s, quote=True)


def head_extra():
    out = []
    if CFG.get("google_site_verification"):
        out.append('<meta name="google-site-verification" content="%s">' % e(CFG["google_site_verification"]))
    if CFG.get("naver_site_verification"):
        out.append('<meta name="naver-site-verification" content="%s">' % e(CFG["naver_site_verification"]))
    if CFG.get("adsense_client"):
        out.append('<meta name="google-adsense-account" content="%s">' % e(CFG["adsense_client"]))
        out.append('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=%s" crossorigin="anonymous"></script>' % e(CFG["adsense_client"]))
    return "\n".join(out)


def ga4_html():
    """구글 애널리틱스 4. config.json 의 google_analytics 값이 있으면 모든 페이지 <head> 맨 앞에 넣음."""
    ga = CFG.get("google_analytics")
    if not ga:
        return ""
    ga = e(ga)
    return ('<!-- Google tag (gtag.js) · GA4 %s -->\n'
            '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n'
            '<script>\nwindow.dataLayer = window.dataLayer || [];\nfunction gtag(){dataLayer.push(arguments);}\n'
            "gtag('js', new Date());\ngtag('config', '%s');\nwindow.__GA4_STATIC = true;\n</script>" % (ga, ga, ga))


def ad(slot):
    """광고 자리. 설정에 ID가 없으면 빈 칸(화면에 안 보임)."""
    client = CFG.get("adsense_client")
    sid = CFG.get("adsense_slots", {}).get(slot, "")
    if client and sid:
        return ('<div class="ad"><ins class="adsbygoogle" style="display:block" data-ad-client="%s" data-ad-slot="%s" '
                'data-ad-format="auto" data-full-width-responsive="true"></ins>'
                '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>') % (e(client), e(sid))
    if client:  # 자동 광고만 쓰는 경우: 자리 표시 없이 구글이 알아서 배치
        return '<div class="ad"></div>'
    unit = CFG.get("adfit_units", {}).get(slot, "")
    if unit:
        return ('<div class="ad"><ins class="kakao_ad_area" style="display:none;" data-ad-unit="%s" data-ad-width="320" data-ad-height="100"></ins>'
                '<script async src="https://t1.daumcdn.net/kas/static/ba.min.js"></script></div>') % e(unit)
    return '<div class="ad"></div>'


CP_DISCLOSURE = "이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."


# 쿠팡 배너가 있는 페이지 맨 위 문구 (2026-12-22 최종 승인 반려 사유: 최상단에 문구 없음)
TEXT = "이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
CP_TOP = ('<p class="cp-top" role="note" style="display:flex;align-items:center;justify-content:center;margin:0;padding:12px 16px;'
       'background:#fff3cd;color:#3d2f00;border-bottom:1px solid #f0d98a;font-size:15px;font-weight:700;line-height:1.5;'
       'text-align:center;word-break:keep-all">' + TEXT + '</p>')


def coupang_html():
    """쿠팡파트너스 다이나믹 배너 + 공정위 문구. config.json의 coupang.banner_id가 없으면 아무것도 안 넣음."""
    c = CFG.get("coupang") or {}
    if not c.get("banner_id"):
        return ""
    opts = {"id": int(c["banner_id"]), "template": "carousel", "trackingCode": c["tracking_code"],
            "height": "140", "tsource": ""}
    if c.get("sub_id"):
        opts["subId"] = c["sub_id"]  # 채널 아이디(유입 구분: webapp01)
    opts = json.dumps(opts)
    # 화면 폭에 맞춰 배너 너비를 정함(최대 680). 쿠팡 스크립트는 이 자리에 배너를 끼워 넣음.
    return ('<section class="cp" aria-label="쿠팡 상품"><p class="cp-t">%s</p><div class="cp-b">'
            '<script src="https://ads-partners.coupang.com/g.js"></script>'
            '<script>(function(o){var p=document.currentScript.parentNode;o.width=String(Math.min(680,p.clientWidth||340));'
            'new PartnersCoupang.G(o)})(%s)</script></div><p class="cp-d">%s</p></section>') % (e(c.get("title", "")), opts, CP_DISCLOSURE)


def layout(path, title, desc, body, jsonld=None, scripts=True, h_title=None, og=None):
    url = BASE + path
    full_title = h_title or ("%s | %s" % (title, NAME))
    # 공유 카드(OG·트위터) 메타. 도구에 og_image가 있으면 그 전용 이미지를 쓴다.
    og = og or {}
    og_image_url = BASE + "/" + (og.get("image") or "og.png").lstrip("/")
    og_w = int(og.get("width") or 1200)
    og_h = int(og.get("height") or 630)
    og_title = og.get("title") or full_title
    og_desc = og.get("desc") or desc
    og_alt = og.get("alt") or og_title
    ld = ""
    if jsonld:
        ld = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in jsonld)
    if scripts == "speed":
        js = '<script type="module" src="/js/speed.js?v=%s"></script>' % VER
    elif scripts:
        js = '<script src="/js/calc.js?v=%s" defer></script><script src="/js/ui.js?v=%s" defer></script>' % (VER, VER)
    else:
        js = ""
    return f"""<!doctype html>
<html lang="ko">
<head>
{ga4_html()}
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="object-src 'none'; base-uri 'self'; upgrade-insecure-requests">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(og_desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{e(og_image_url)}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(og_title)}">
<meta name="twitter:description" content="{e(og_desc)}">
<meta name="twitter:image" content="{e(og_image_url)}">
<meta name="theme-color" content="#f4f6fa">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="apple-mobile-web-app-title" content="{e(NAME)}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/style.css?v={VER}">
{head_extra()}
{ld}
</head>
<body>
<header class="top"><div class="in"><a class="logo" href="/">셈터<span>.</span></a>
<nav class="top"><a href="/">전체 계산기</a><a href="/about/">소개</a></nav></div></header>
<div class="trustbar"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.4l5.4 2.2v3.9c0 3.1-2.3 5.8-5.4 6.7-3.1-.9-5.4-3.6-5.4-6.7V3.6z" fill="currentColor" opacity=".18"/><path d="M8 1.4l5.4 2.2v3.9c0 3.1-2.3 5.8-5.4 6.7-3.1-.9-5.4-3.6-5.4-6.7V3.6z" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M6 7.6l1.4 1.4L10.2 6" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>입력한 값은 서버로 보내지 않고, 내 브라우저에서만 계산해요</div>
<main>
{body}
</main>
<footer class="bot"><div class="in">
<p><a href="/about/">사이트 소개</a><a href="/privacy/">개인정보처리방침</a><a href="/terms/">이용약관</a><a href="/contact/">문의</a></p>
<p class="sisl">다른 무료 도구: <a href="https://hibil202.github.io/">쓸모 전체 도구</a><a href="https://hibil202.github.io/car/">차셈 자동차 계산기</a><a href="https://hibil202.github.io/random-picker/">골라줘 랜덤 뽑기</a><a href="https://hibil202.github.io/welfare-calculator/">복지계산기</a><a href="https://hibil202.github.io/creator-toolkit/">HookCraft 크리에이터 툴킷</a></p>
<p>{e(NAME)} · {e(TAG)}. 계산 결과는 참고용이며 실제 금액은 금융사·기관 안내를 따릅니다.</p>
</div></footer>
{js}
<script src="/js/site.js?v={VER}" defer></script>
<script src="https://hibil202.github.io/pwa-hint.js" data-name="셈터" defer></script>
</body>
</html>
"""


def relativize(path, content):
    """사이트 안 링크를 상대 경로로 바꿈: 도메인 없이 github.io/저장소이름/ 아래에서도 동작하게."""
    import re
    if path == "/404.html":  # 404 페이지는 어느 주소에서든 열리므로 절대 주소 사용
        return re.sub(r'(href|src)="/(?!/)', lambda m: '%s="%s/' % (m.group(1), BASE), content)
    depth = path.strip("/").count("/") + (1 if path.endswith("/") and path != "/" else 0)
    pre = "../" * depth

    def rep(m):
        rest = m.group(2)
        target = pre + rest
        return '%s="%s"' % (m.group(1), target or "./")
    return re.sub(r'(href|src)="/(?!/)([^"]*)"', rep, content)


def write(path, content):
    if "PartnersCoupang" in content:
        content = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + CP_TOP, content, count=1)
    # 소개·정책·문의·404 는 검색·광고 대상이 아님 (공통 정책은 https://hibil202.github.io/privacy/ 등)
    if path in ("404.html", "/about/", "/privacy/", "/terms/", "/contact/"):
        content = re.sub(r'<script async src="https://pagead2[^>]*></script>\n?', "", content)
        content = re.sub(r'<meta name="robots"[^>]*>\n?', "", content)
        content = content.replace("</title>", '</title>\n<meta name="robots" content="noindex,follow">', 1)
    if path.endswith("/") or path.endswith(".html"):
        content = relativize(path if path.startswith("/") else "/" + path, content)
    full = os.path.join(DIST, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(DIST, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def tool_box(t):
    if t.get("custom"):  # 계산 버튼 없이 페이지가 직접 만든 화면 (예: 속도 측정)
        return t["form"]
    return f"""<div class="card">
<form class="calc" data-tool="{t['tool']}" onsubmit="return false">
{t['form']}
<button class="btn" type="submit">계산하기</button>
<div id="result" aria-live="polite" hidden></div>
</form>
</div>"""


def tool_page(t):
    path = "/%s/" % t["slug"]
    faq_html = "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), a) for q, a in t["faq"])
    related = [x for x in TOOLS if x["slug"] in t.get("related", [])]
    rel_html = "".join(tool_li(x) for x in related)
    body = f"""<p class="crumb"><a href="/">{e(NAME)}</a> › {e(t['name'])}</p>
<h1 data-recent="{t['slug']}">{e(t['h1'])}</h1>
<p class="lead">{e(t['lead'])}</p>
{ad('top')}
{tool_box(t)}
<div class="share" data-slug="{t['slug']}"><button type="button" class="btn-sub" data-share>📤 이 계산기 공유하기</button><span class="share-msg" aria-live="polite"></span></div>
{ad('middle')}
<article class="content">
{t['content']}
<h2>자주 묻는 질문</h2>
<div class="faq">{faq_html}</div>
</article>
{coupang_html()}
{ad('bottom')}
<h2>함께 쓰면 좋은 도구</h2>
<ul class="tools">{rel_html}</ul>
<p class="more"><a href="/">계산기 16개 전체 보기 →</a></p>
{sisters_html()}
<p class="small">최종 확인일: {e(CFG['updated'])}</p>
"""
    strip = lambda s: html.unescape(__import__("re").sub("<[^>]+>", "", s))
    jsonld = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": t["h1"], "url": BASE + path,
         "applicationCategory": t.get("category", "UtilitiesApplication"), "operatingSystem": "All", "inLanguage": "ko",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": t["desc"]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in t["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": NAME, "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": t["name"], "item": BASE + path}]},
    ]
    write(path, layout(path, t["title"], t["desc"], body, jsonld, scripts=t.get("scripts", True), og={
        "image": t.get("og_image"), "width": t.get("og_w", 1200), "height": t.get("og_h", 630),
        "title": t.get("og_title"), "desc": t.get("og_desc"), "alt": t.get("og_alt")}))


def index_page():
    by = {t["slug"]: t for t in TOOLS}
    groups = []
    for g in INDEX["groups"]:
        items = "".join(tool_li(x) for x in TOOLS if x["group"] == g)
        groups.append('<section class="grp"><h2>%s</h2><ul class="tools">%s</ul></section>' % (e(g), items))
    chips = "".join('<a class="chip" href="/%s/">%s %s</a>' % (s_, ICONS.get(s_, ""), e(by[s_]["name"].replace(" 계산기", "")))
                    for s_ in POPULAR if s_ in by)
    body = f"""<section class="hero">
<h1>{e(INDEX['h1'])}</h1>
<p class="lead">{e(INDEX['lead'])}</p>
<label class="search"><span class="sr">계산기 찾기</span><input id="q" type="search" placeholder="🔍 무엇을 계산할까요? 예: 연말정산, 이자, 퇴직금" autocomplete="off"></label>
<p class="pop-t">지금 많이 찾는 계산기</p>
<div class="chips">{chips}</div>
</section>
<section id="recent" class="grp" hidden><h2>최근 쓴 계산기</h2><ul class="tools"></ul></section>
{ad('top')}
{''.join(groups)}
<p id="noq" class="small" hidden>찾는 계산기가 없어요. 다른 말로 찾아보세요.</p>
{coupang_html()}
{ad('bottom')}
{sisters_html()}
<article class="content">{INDEX['content']}</article>
"""
    jsonld = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE + "/", "inLanguage": "ko",
               "description": INDEX["desc"]},
              {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "name": t["name"], "url": BASE + "/%s/" % t["slug"]}
                  for i, t in enumerate(TOOLS)]}]
    write("/", layout("/", NAME, INDEX["desc"], body, jsonld, scripts=False, h_title="%s - %s" % (NAME, INDEX["title"])))


def static_pages():
    for p in STATIC_PAGES:
        body = '<h1>%s</h1><article class="content">%s</article>' % (e(p["h1"]), p["content"](CFG))
        write("/%s/" % p["slug"], layout("/%s/" % p["slug"], p["h1"], p["desc"], body, scripts=False))


def extras():
    urls = ["/"] + ["/%s/" % t["slug"] for t in TOOLS]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (e(BASE + u), CFG["updated"]))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)
    if CFG.get("adsense_client"):
        pub = CFG["adsense_client"].replace("ca-pub-", "pub-")
        write("ads.txt", "google.com, %s, DIRECT, f08c47fec0942fa0\n" % pub)
    write("favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#2f6fed"/>'
          '<text x="32" y="44" font-size="34" text-anchor="middle" fill="#fff" font-family="sans-serif" font-weight="700">셈</text></svg>\n')
    app_icons()
    write("404.html", layout("/404.html", "페이지를 찾을 수 없어요", "요청한 페이지가 없습니다.",
                             '<h1>페이지를 찾을 수 없어요</h1><p><a href="/">전체 계산기 보기</a></p>', scripts=False))
    write(".nojekyll", "")
    og_image()
    domain = BASE.replace("https://", "").replace("http://", "").strip("/")
    if domain and "example.com" not in domain and "github.io" not in domain and "pages.dev" not in domain:
        write("CNAME", domain + "\n")


def app_icons():
    """홈 화면 추가용 아이콘(PNG)과 웹앱 매니페스트."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#2f6fed"/>'
           '<text x="32" y="43" font-size="30" text-anchor="middle" fill="#fff" font-family="WenQuanYi Zen Hei,sans-serif" font-weight="700">셈</text></svg>')
    try:
        import cairosvg
        for n, sz in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
            cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(DIST, n), output_width=sz, output_height=sz)
    except Exception as ex:
        print("아이콘 PNG 생략:", ex)
    man = {"name": "%s - %s" % (NAME, TAG), "short_name": NAME, "start_url": "./", "scope": "./", "display": "standalone",
           "background_color": "#ffffff", "theme_color": "#2f6fed", "lang": "ko",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}
    write("site.webmanifest", json.dumps(man, ensure_ascii=False, indent=1) + "\n")


def og_image():
    """공유할 때 보이는 대표 그림 (1200x630)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return
    fp = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
    if not os.path.exists(fp):
        return
    im = Image.new("RGB", (1200, 630), "#2f6fed")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 60, 1140, 570), 40, fill="#ffffff")
    big, mid, sm = (ImageFont.truetype(fp, n) for n in (120, 52, 36))
    d.text((120, 120), NAME + ".", font=big, fill="#1b1f24")
    d.text((120, 290), "자주 쓰는 생활 계산기, 한곳에", font=mid, fill="#1b1f24")
    d.text((120, 380), "연말정산 · 실업급여 · 퇴직금 · 대출 이자", font=sm, fill="#5b6573")
    d.text((120, 430), "주휴수당 · 연차 · 인터넷 속도 측정 등 16가지", font=sm, fill="#5b6573")
    d.text((120, 500), "무료 · 가입 없이 바로", font=sm, fill="#2f6fed")
    im.save(os.path.join(DIST, "og.png"), optimize=True)


def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(ROOT, "src", "js"), os.path.join(DIST, "js"))
    shutil.copy(os.path.join(ROOT, "src", "static", "style.css"), os.path.join(DIST, "style.css"))
    # 전용 OG 이미지 등 정적 그림(src/static/og/ 아래 구조 그대로 dist/로 복사)
    og_dir = os.path.join(ROOT, "src", "static", "og")
    if os.path.isdir(og_dir):
        for d, _, fs in os.walk(og_dir):
            rel = os.path.relpath(d, og_dir)
            out = DIST if rel == "." else os.path.join(DIST, rel)
            os.makedirs(out, exist_ok=True)
            for f in fs:
                shutil.copy(os.path.join(d, f), os.path.join(out, f))
    for t in TOOLS:
        tool_page(t)
    index_page()
    static_pages()
    extras()
    n = sum(len(f) for _, _, f in os.walk(DIST))
    print("완료: dist/ 에 파일 %d개 (계산기 %d개)" % (n, len(TOOLS)))


if __name__ == "__main__":
    main()
