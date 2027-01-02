"""The phone version with photos first (820px and below), live since 2 Jan 2027. Computers see no difference.
   python phone-version.py   adds it to index.html and packages/index.html; a page that already has it is left alone.
   Needed again only if the homepage is rebuilt from its own source. The styles are in phone.css."""
import os, re, datetime
root = os.path.dirname(os.path.abspath(__file__))
def rd(p): return open(os.path.join(root, p), encoding="utf-8", newline="").read().replace("\r\n", "\n")
def wr(p, s):
    open(os.path.join(root, p), "w", encoding="utf-8", newline="").write(s)
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)

# Homepage size tiles. Each photo is a home of that size; no 4 bedroom photo is known yet, so that tile has none.
TILES = {"studio": ("work-94", "16,000"), "b1": ("case-al-reeman-living-dining", "22,000"),
         "b2": ("case-lawnz-by-danube-living-dining", "35,000"), "b3": ("work-42", "55,000"), "b4": (None, "65,000")}
# First screen: one real home, room by room, swiped by hand. (photo, room name, description)
TOUR = [("tv-wall", "Living", "Bright living room with an arched, softly lit TV wall, open to the kitchen"),
        ("dining-view", "Dining", "Dining table with lilies and rust chairs beside the cream sofa and balcony doors"),
        ("dining-kitchen", "Kitchen", "Round table set for four in front of the blue-grey and terracotta kitchen"),
        ("bedroom", "Bedroom", "Bedroom with a fluted wall, wood panels and green cushions"),
        ("desk-wall", "Desk", "Long floating desk under the television in the bedroom")]
TOUR_AT = '<a href="/projects/the-edge/">1-bedroom at The Edge, Business Bay</a>'
# Our work by room: a large photo, a pair and a wide one. Only homes we can name get a caption.
AZ, BE, GR = [("/projects/%s/" % a, b) for a, b in (("azizi-fawad", "Azizi Fawad"), ("belgravia-heights", "Belgravia Heights, JVC"), ("grande-downtown", "Grande, Downtown Dubai"))]
ROOMS = [("Living", [("work-89", "Living room with a grey corner sofa, rust cushions and matching artwork"), ("work-20", "Cream sofa with sage cushions beside an open kitchen"),
                     ("work-14", "Grey sofa under sunlit artwork with a round wood side table"), ("case-azizi-fawad-living", "Living room with a floating oak TV unit and linen curtains", AZ)]),
         ("Bedrooms", [("work-91", "Bed under a wood slat wall with a round black ceiling light"), ("work-92", "Bed with cream cushions under a wood slat wall"),
                       ("work-62", "Bed between fitted wardrobes under a pale wood wall"), ("case-belgravia-heights-bedroom", "White bedroom with slim black wall lights", BE)]),
         ("Dining", [("work-78", "Round table with cream chairs in front of a dark wood kitchen"), ("work-70", "Round white table with dark wood chairs"),
                     ("work-76", "Black dining table set beside the kitchen island"), ("case-azizi-fawad-living-dining", "Glass dining table and clear chairs by a tall oak bookcase", AZ)]),
         ("TV walls", [("work-29", "TV wall with wood slats, warm light and a floating console"), ("work-38", "Ribbed cream TV wall with a floating oak console"),
                       ("work-34", "Stone-look TV wall framed in wood with warm light"), ("case-grande-downtown-tv-wall", "Panelled TV wall beside the open dining area", GR)])]

def pic(n, alt, sizes):   # both sizes of a photo, when there is a smaller one
    from PIL import Image
    f = lambda x: os.path.join(root, "assets/web", x + ".webp")
    w, hh = Image.open(f(n)).size; small = os.path.exists(f(n + "-800"))
    return '<img src="/assets/web/%s.webp"%s alt="%s" loading="lazy" width="%d" height="%d" />' % (n + "-800" if small else n,
        ' srcset="/assets/web/%s-800.webp %dw, /assets/web/%s.webp %dw" sizes="%s"' % (n, Image.open(f(n + "-800")).size[0], n, w, sizes) if small else "", alt, w, hh)

def home(h):
    n1 = "case-the-edge-" + TOUR[0][0]
    slides = "".join("<figure>" + ('<picture><source media="(min-width: 821px)" srcset="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==">' + pic(n1, a, "92vw").replace('loading="lazy"', 'fetchpriority="high"') + "</picture>"
                                   if i == 0 else pic("case-the-edge-" + p, a, "92vw")) + "</figure>" for i, (p, r, a) in enumerate(TOUR))
    names = "".join('<button type="button"%s>%s</button>' % (' class="on" aria-current="true"' if i == 0 else "", r) for i, (p, r, a) in enumerate(TOUR))
    tour = ('<div class="ph tour" data-track-place="room tour"><div class="tour-rail" tabindex="0" role="group" aria-label="One home, room by room">%s</div>'
            '<div class="names">%s</div><p class="tour-at">%s</p></div>' % (slides, names, TOUR_AT))
    h, n = re.subn(r'<picture><source[^>]*><img class="hero-bg"[^>]*></picture>', lambda m: tour, h); assert n == 1
    big = "/assets/web/" + n1
    h = one(h, '<link rel="preload" as="image" href="/assets/web/work-96.webp" media="(max-width: 820px)"',
            '<link rel="preload" as="image" href="%s.webp" imagesrcset="%s-800.webp 600w, %s.webp 1200w" imagesizes="92vw" media="(max-width: 820px)"' % (big, big, big))
    def spread(r, ps, on):
        figs = "".join("<figure>" + pic(x[0], x[1], "50vw" if k in (1, 2) else "100vw") + ('<figcaption><a href="%s">%s</a></figcaption>' % x[2] if len(x) > 2 else "") + "</figure>" for k, x in enumerate(ps))
        return '<div class="spread"%s>%s</div>' % ("" if on else " hidden", figs)
    rooms = ('<div class="ph rooms" data-track-place="rooms"><div class="names">%s</div>%s</div>' % (
        "".join('<button type="button"%s aria-pressed="%s">%s</button>' % (' class="on"' if i == 0 else "", "true" if i == 0 else "false", r) for i, (r, _) in enumerate(ROOMS)),
        "".join(spread(r, ps, i == 0) for i, (r, ps) in enumerate(ROOMS))))
    h = one(h, '<div class="walk-rail"', rooms + '\n    <div class="walk-rail"')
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
/* Phones: the room names follow the photo being looked at, and a tap on a name goes to that room. */
(function () {
  var rail = document.querySelector('.tour-rail'), pics = rail.children, names = document.querySelectorAll('.tour .names button'), wait;
  function at(i) { return Math.min(pics[i].offsetLeft - pics[0].offsetLeft, rail.scrollWidth - rail.clientWidth); }
  rail.addEventListener('scroll', function () {
    if (wait) return;
    wait = requestAnimationFrame(function () {
      wait = 0; var near = 0;
      for (var i = 1; i < pics.length; i++) if (Math.abs(at(i) - rail.scrollLeft) < Math.abs(at(near) - rail.scrollLeft)) near = i;
      names.forEach(function (b, i) { b.classList.toggle('on', i === near); i === near ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'); });
    });
  }, { passive: true });
  names.forEach(function (b, i) { b.addEventListener('click', function () { rail.scrollTo({ left: at(i), behavior: 'instant' }); }); });
  var tabs = document.querySelectorAll('.rooms .names button'), spreads = document.querySelectorAll('.spread');
  tabs.forEach(function (b, i) { b.addEventListener('click', function () {
    tabs.forEach(function (x, k) { x.classList.toggle('on', k === i); x.setAttribute('aria-pressed', k === i); spreads[k].hidden = k !== i; });
  }); });
})();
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

if __name__ == "__main__":
    v = datetime.datetime.now().strftime("%Y%m%d%H%M")
    for p, f in (("index.html", home), ("packages/index.html", packages)):
        h = rd(p)
        if "/phone.css" in h: print("already has the phone version:", p); continue
        wr(p, phone_css(f(h), v)); print("phone version added:", p)
