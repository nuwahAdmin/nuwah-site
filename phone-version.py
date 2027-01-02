"""The phone version with photos first (820px and below). Computers see no difference.
   python phone-version.py   writes unlisted preview pages, /preview/phone/home/ and /preview/phone/packages/, from the live pages.
   The live pages are not changed. The previews sit three folders deep so build-pages.py and minify.py leave them alone;
   they are noindex, not in the sitemap, and load no Google tag, no track.js and no visits.js."""
import os, re, datetime
root = os.path.dirname(os.path.abspath(__file__))
def rd(p): return open(os.path.join(root, p), encoding="utf-8", newline="").read().replace("\r\n", "\n")
def wr(p, s):
    p = os.path.join(root, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="").write(s)
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)

# Homepage size tiles. Each photo is a home of that size; no 4 bedroom photo is known yet, so that tile has none.
TILES = {"studio": ("work-94", "16,000"), "b1": ("case-the-edge-sofa-wall", "22,000"),
         "b2": ("case-lawnz-by-danube-living-dining", "35,000"), "b3": ("work-42", "55,000"), "b4": (None, "65,000")}
HERO = ("work-20", "Bright living room with a cream sofa, sage cushions and a round table, open to the kitchen, furnished by Nuwah Interiors")

def home(h):
    h, n = re.subn(r'<img class="hero-bg"[^>]*>', '<img class="hero-bg" src="/assets/web/%s-800.webp" srcset="/assets/web/%s-800.webp 600w, /assets/web/%s.webp 960w" sizes="100vw" fetchpriority="high" width="960" height="1280" alt="%s" />' % (HERO[0], HERO[0], HERO[0], HERO[1]), h)
    assert n == 1
    h = one(h, '<link rel="preload" as="image" href="/assets/web/work-96.webp" media="(max-width: 820px)"', '<link rel="preload" as="image" href="/assets/web/' + HERO[0] + '.webp" imagesrcset="/assets/web/' + HERO[0] + '-800.webp 600w, /assets/web/' + HERO[0] + '.webp 960w" imagesizes="100vw" media="(max-width: 820px)"')
    h = one(h, 'on Google, 11 reviews</a>', 'on Google, 11 reviews</a><p class="ph hero-units">400+ units furnished in four years</p>')
    def tile(m):
        pic, price = TILES[m[2]]
        img = '<img class="ph" src="/assets/web/%s.webp" alt="" loading="lazy" />' % (pic + "-800" if os.path.exists(os.path.join(root, "assets/web", pic + "-800.webp")) else pic) if pic else ""
        return m[1] + img + "<span>" + m[3] + '</span><small class="ph">from AED ' + price + "</small></button>"
    h, n = re.subn(r'(<button type="button" data-p="(\w+)" data-prices[^>]*>)([^<]+)</button>', tile, h); assert n == 5
    h = one(h, '<div class="stairs">', '<h3 class="ph size-now" id="sizeNow">1 bedroom packages</h3>\n    <div class="stairs">')
    return one(h, "</body>", """<script>
/* Phones: choosing a size on its photo moves down to that size's prices. */
document.querySelectorAll('.size-tabs button').forEach(function (b) { b.addEventListener('click', function () {
  var t = document.getElementById('sizeNow'); t.textContent = b.querySelector('span').textContent + ' packages';
  if (matchMedia('(max-width: 820px)').matches) t.scrollIntoView({ block: 'start', behavior: 'instant' });
}); });
</script>
</body>""")

def packages(h):
    h = one(h, '<section class="section">\n  <div class="wrap">\n    <p class="eyebrow">Furniture packages', '<section class="section pk-top">\n  <div class="wrap">\n    <p class="eyebrow">Furniture packages')
    h, n = re.subn(r'(<button data-p="b\d">\d Bed)room</button>', r'\1<span class="pc">room</span></button>', h); assert n == 4
    return one(h, "</body>", """<script>
/* Phones: the sizes stay under the menu; changing size further down starts again at the first package. */
document.querySelectorAll('#tabs button').forEach(function (b) { b.addEventListener('click', function () {
  var p = document.querySelector('.panel.on');
  if (matchMedia('(max-width: 820px)').matches && p.getBoundingClientRect().top < 100) p.scrollIntoView({ block: 'start', behavior: 'instant' });
}); });
</script>
</body>""")

def phone_css(h, v): return one(h, "</head>", '<link rel="stylesheet" href="/phone.css?v=%s" />\n</head>' % v)

def preview(h):
    h = re.sub(r'<script[^>]*src="[^"]*(?:googletagmanager|site\.min\.js|track\.js|visits\.js)[^"]*"[^>]*></script>', "", h)
    h = re.sub(r"<script>window\.dataLayer.*?</script>", "", h, flags=re.S)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    h = re.sub(r'<link rel="canonical"[^>]*>|<meta name="(?:robots|facebook-domain-verification)"[^>]*>', "", h)
    h = one(h, "<title>", '<meta name="robots" content="noindex, nofollow" />\n<title>Preview: ')
    a, b = h.split("<body", 1)
    b = b.replace('"/packages/', '"/preview/phone/packages/').replace("'/packages/", "'/preview/phone/packages/").replace('href="/"', 'href="/preview/phone/home/"')
    return a + "<body" + b

if __name__ == "__main__":
    v = datetime.datetime.now().strftime("%Y%m%d%H%M")
    wr("preview/phone/home/index.html", preview(phone_css(home(rd("index.html")), v)))
    wr("preview/phone/packages/index.html", preview(phone_css(packages(rd("packages/index.html")), v)))
