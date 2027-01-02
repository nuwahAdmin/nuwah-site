"""Nuwah Interiors - shared footer, WhatsApp button, and the generated pages
(fit-out, holiday homes, areas, projects, privacy, terms, refunds).
Run:  python build-pages.py   then   python minify.py
Safe to run again: every step checks before it changes anything."""
import os, re, glob, datetime, html

root = os.path.dirname(os.path.abspath(__file__))
today = datetime.date.today().isoformat()

def rd(p):
    with open(os.path.join(root, p), encoding="utf-8", newline="") as f: return f.read().replace("\r\n", "\n")   # Windows checkouts have CRLF
def wr(p, s):
    path = os.path.join(root, p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f: f.write(s)

WA = "https://wa.me/971585974498?text=Hi%20Nuwah%2C%20I%27m%20messaging%20from%20your%20website.%20I%20have%20a%20property%20in%20Dubai%20and%20I%27d%20like%20a%20quote%20to%20furnish%20it."
# Shown with the WhatsApp button, because people looking for a flat to rent were messaging (1 Jan 2027).
WA_NOTE = "We furnish homes. <span>We don't rent out apartments.</span>"

FOOTER = """<footer class="footer">
  <div class="wrap">
    <div><a class="wordmark" href="/">Nuwah<small>Interiors</small></a><p style="margin-top:16px">Interior design, fit-out and furniture packages for homes and holiday rentals. Dubai, UAE.</p></div>
    <div><div class="fh">Explore</div><a href="/packages/">Packages</a><a href="/fit-out/">Fit-out</a><a href="/holiday-homes/">Holiday homes</a><a href="/areas/">Areas we cover</a><a href="/portfolio/">Portfolio</a><a href="/projects/">Projects</a><a href="/guides/cost-to-furnish-apartment-dubai/">Furnishing cost guide</a><a href="/guides/cost-to-furnish-1-bedroom-dubai/">1-bedroom cost guide</a><a href="/guides/cost-to-furnish-holiday-home-dubai/">Holiday home cost guide</a><a href="/joinery/">Joinery</a><a href="/about/">About</a></div>
    <div><div class="fh">Contact</div><a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a><a href="tel:+971505330132">+971 50 533 0132</a><a href="/enquire/">Enquiry form</a><a href="https://www.instagram.com/nuwah.interiors/" target="_blank" rel="noopener">Instagram @nuwah.interiors</a></div>
    <div class="copy"><span>© 2026 Nuwah Interiors · Nuwah Technical Services L.L.C · Dubai trade licence no. 1400768 · Business Bay, Dubai, UAE</span><span class="legal"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/refunds/">Refunds</a></span></div>
  </div>
</footer>"""

FLOAT = """<a class="wa-float" href="%s" target="_blank" rel="noopener" onclick="window.gtag&&gtag('event','whatsapp_click',{placement:'float'})"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 3C6.9 3 3 6.6 3 11.2c0 1.7.6 3.3 1.5 4.6L3.4 20.6l5-1.3c1.1.5 2.3.7 3.6.7 5.1 0 9-3.6 9-8.4S17.1 3 12 3z"/></svg><span class="wa-txt">WhatsApp us<small class="wa-note">%s</small></span></a>""" % (WA, WA_NOTE)

# Hides the WhatsApp buttons for visitors from the "Furnish Now, Pay Later" ad before the page is drawn (see track.js, which
# uses the same rule and must be kept in step). It is that ad when the link carries its campaign number, or when Google left out
# a number we know and the click wasn't from Google Search (gad_source=1): the other campaigns run on Google Search only.
# The choice is remembered in a cookie as well as localStorage, because many apps' built-in browsers have no localStorage.
NO_WA = """<!-- no-wa:start --><script>(function(){var h=false,d=document,F='24582233453',K={'24665255481':1,'24680742448':1};try{var q=new URLSearchParams(location.search),c=q.get('gad_campaignid'),g=q.get('gad_source'),s=null;if(c===F||g&&g!=='1'&&!K[c])h=true;else if(!(c||g||q.get('gclid')||q.get('gbraid')||q.get('wbraid')||q.get('utm_source'))){try{s=(JSON.parse(localStorage.getItem('nuwah_source'))||{}).last}catch(e){}h=s?s.name==='Google ad: Furnish Now, Pay Later'&&Date.now()-s.at<2592e6:/(^|; )nuwah_ad=fn(;|$)/.test(d.cookie)}}catch(e){}if(h)d.documentElement.classList.add('no-wa')})();</script><!-- no-wa:end -->"""

# WhatsApp number of the day: the three numbers take turns, changing at midnight Dubai time (n[0] on 29 Dec 2026, day 20816).
# Links are set when the page loads and again on every tap, so a page left open overnight is right too.
# Exception asked on 30 Dec 2026: 055 279 6977 (n[1]) stays from 30 Dec to 2 Jan 2027 (days 1 to 4); the normal turns resume on 3 Jan.
# 058 551 1964 is used until 29 Dec 2026 starts. Without JavaScript the links go to the number in WA above.
WA_DAY = """<!-- wa-day:start --><script>(function(){var n=['971585974498','971552796977','971505330132'];function fix(a){var d=Math.floor((Date.now()+144e5)/864e5)-20816,h=a.getAttribute('href'),x=h.replace(/wa\\.me\\/\\d+/,'wa.me/'+(d<0?'971585511964':d>0&&d<5?n[1]:n[d%3]));if(x!==h)a.setAttribute('href',x)}function all(){document.querySelectorAll('a[href*="wa.me/"]').forEach(fix)}function tap(e){var a=e.target.closest&&e.target.closest('a[href*="wa.me/"]');if(a)fix(a)}document.addEventListener('DOMContentLoaded',all);['pointerdown','click','auxclick','contextmenu'].forEach(function(t){document.addEventListener(t,tap,true)})})();</script><!-- wa-day:end -->"""

# ───────────────────────── 0. shared facts, questions and reviews ─────────────────────────
# Package prices in AED including VAT, from the package PDFs (Dec 2026). A price change must also change these
# (see the other places listed in the project notes: the pages, PRICES below, book/index.html and the booking backend).
import json
TIERS = ("Standard", "Premium", "Lux")
SIZES = [("studio", "Studio", (16000, 25000, 40000)), ("b1", "1 bedroom", (22000, 26000, 48000)), ("b2", "2 bedroom", (35000, 55000, 75000)),
         ("b3", "3 bedroom", (55000, 85000, 120000)), ("b4", "4 bedroom", (65000, 95000, 145000))]
ADDONS = [("Small appliances", 3200), ("Big appliances", 7000), ("Household and DTCM items", 2800)]   # the same price for every size
ADDONS_ALL = sum(v for _, v in ADDONS)
aed = lambda n: "AED\u00a0{:,}".format(n)   # no line break inside a price
GUIDE_ALL, GUIDE_HH = "/guides/cost-to-furnish-apartment-dubai/", "/guides/cost-to-furnish-holiday-home-dubai/"
GOOGLE_PROFILE = "https://g.page/r/CakdvZcHTebREAI"

def ld_script(d):
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(d, ensure_ascii=False, separators=(",", ":"))

def faq(items):
    vis = "\n".join('      <details class="faq"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in items)
    return vis, ld_script({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a).replace("\u00a0", " ")}} for q, a in items]})

# Google reviews in the reviewer's own words (… marks words left out), with first name and initial. Add new ones here.
MEHDI_REVIEW = "https://maps.app.goo.gl/1D85J2oKPMDK6Sqe7"   # Mehdi B agreed to his review and photos being used (30 Dec 2026)
REVIEWS = [("The renders were beautiful, and I'm delighted to say the real result matches them and is even better. … And all of this was delivered in record time!", 'Mehdi B., one-bedroom at <a href="/projects/the-edge/" style="color:inherit">Edge by Select Group</a>'),
           ("Highly recommended for anyone looking for beautiful high quality decoration work.", "Abdo M."),
           ("Nuwah interiors are amazing … I love it. I have more project upcoming, I want you do this all my project.", "Huzaifa K.")]
REVIEWS_HTML = """<!-- reviews:start --><section class="section-tight" style="background:var(--sand)">
  <div class="wrap">
    <p class="eyebrow">Google reviews</p>
    <h2 style="margin-bottom:24px">What clients say.</h2>
    <div class="grid-3">
""" + "\n".join('      <figure class="card quote"%s><blockquote>“%s”</blockquote><figcaption>%s · Google review</figcaption></figure>' % ((' style="grid-column:1/-1"' if n == 0 else "",) + r) for n, r in enumerate(REVIEWS)) + """
      <div class="card"><h3>Rated 5.0 on Google</h3><p style="color:var(--ink-soft);font-size:15px">Every review so far is five stars. Read them all, or add yours.</p><p style="margin:0"><a href="%s" target="_blank" rel="noopener" style="color:var(--olive);font-weight:600">See our reviews on Google →</a></p></div>
    </div>
  </div>
</section>

<!-- reviews:end -->""" % GOOGLE_PROFILE

def faq_section(marker, eyebrow, h2, lede, vis):
    return """<!-- %s:start --><section class="section-tight">
  <div class="wrap split" style="align-items:start">
    <div>
      <p class="eyebrow">%s</p>
      <h2 style="margin-bottom:18px">%s</h2>
      <p class="lede">%s</p>
    </div>
    <div>
%s
    </div>
  </div>
</section>

<!-- %s:end -->""" % (marker, eyebrow, h2, lede, vis, marker)

PK_FAQ, PK_FAQ_LD = faq([
    ("How much does a furniture package cost in Dubai?", "Our complete packages start at %s for a studio, %s for a 1-bedroom, %s for a 2-bedroom, %s for a 3-bedroom and %s for a 4-bedroom. Those are Standard prices. The top Lux tier runs from %s to %s. All prices include 5%% VAT, delivery and installation." % tuple([aed(p[0]) for _, _, p in SIZES] + [aed(min(p[2] for _, _, p in SIZES)), aed(SIZES[-1][2][2])])),
    ("What is included in every package?", "The full furniture set for the living and dining area and every bedroom: sofa, coffee table, dining table and chairs, beds with pillow-top spring mattresses, consoles and mirrors, sheer and blackout curtains, carpets, chandeliers, lamps, cushions and decoration, plus a TV wall with LED lighting built in our own joinery. Appliances, household items and bed linen are not in the package price."),
    ("What is the difference between Standard, Premium and Lux?", "The furniture list is the same. You pay more for better materials and more joinery: Standard has standard-grade furniture with wood or ceramic table tops and artwork above the bed, Premium has premium-grade furniture with high-end ceramic or veneer tops and panelling behind the bed, and Lux has our top-grade furniture, marble and ceramic tops, and wood veneer joinery in place of melamine MDF. In a studio, the sofa bed comes with Premium and Lux only."),
    ("How long does it take to furnish an apartment?", "From signing, a studio takes 15 days, a 1 bedroom 20 to 25 days and a 2 bedroom 25 to 30 days. For 3 and 4 bedroom homes the date is agreed at the site visit. The date also depends on access to the unit and the building's move-in rules."),
    ("Can I pay in instalments?", "Yes. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 payments with Tamara, with no interest and no late fees. The 3-bedroom Lux package is reserved with a 10% deposit through Tamara, and 4-bedroom packages with an AED 50,000 deposit."),
    ("Are appliances included?", "They are add-ons, at the same price for every unit size: small appliances with a smart TV for %s, big appliances for %s, and household and DTCM items for %s. With all three, a unit is ready to move into or to list." % tuple(aed(v) for _, v in ADDONS)),
    ("Is there a warranty?", "Yes. Every package comes with a one-year warranty on everything we supply: furniture, joinery, installation and appliances."),
    ("Which areas do you cover?", 'All of Dubai. Recent projects include Palm Jumeirah, Emaar Beachfront, Dubai Hills, Downtown, Business Bay and JVC. See <a href="/areas/">the areas we cover</a>.'),
])
PK_CATALOG = ld_script({"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Nuwah Interiors furniture packages, Dubai",
    "url": "https://nuwahinteriors.ae/packages/", "provider": {"@id": "https://nuwahinteriors.ae/#business"},
    "itemListElement": [{"@type": "Offer", "name": "%s furniture package, %s" % (name, t), "price": str(p), "priceCurrency": "AED",
                         "url": "https://nuwahinteriors.ae/packages/#" + key, "areaServed": "Dubai",
                         "description": "Complete furniture package for a %s apartment in Dubai, %s tier. Price includes 5%% VAT, delivery and installation." % (name.lower(), t)}
                        for key, name, prices in SIZES for t, p in zip(TIERS, prices)]})
PK_SECTION = faq_section("pkfaq", "Common questions", "Packages, answered.", 'Working out a budget? See <a href="%s">what it costs to furnish each size of apartment</a>, or <a href="%s">a holiday home</a>.' % (GUIDE_ALL, GUIDE_HH), PK_FAQ)

JN_FAQ, JN_FAQ_LD = faq([
    ("Do you take joinery-only orders in Dubai?", "Yes. Send us the drawings, or a description and the unit's location. We quote from our own factory in Ajman and install in Dubai."),
    ("What do you make?", "TV walls and consoles, wardrobes and storage, makeup consoles and desks, feature wall panels and kitchens for homes, and reception and office joinery for commercial spaces."),
    ("Which materials do you use?", "Mostly MDF melamine panels and PVC sheet inlays, with LED lighting built in. The finish is chosen with you before production starts."),
    ("How much does a TV wall or a wardrobe cost?", 'It depends on the size, the material and the finish, so we quote each piece from your drawings or after a site visit. A TV wall with LED lighting is already included in every <a href="/packages/">furniture package</a>.'),
    ("Is the joinery under warranty?", "Yes. Our one-year warranty covers the joinery and its installation."),
])
JN_SECTION = faq_section("jnfaq", "Common questions", "Joinery, answered.", "Wardrobes, TV walls and built-in storage, made to measure in our own factory.", JN_FAQ)

def put(h, marker, block, before):
    """Insert a generated block before the first `before`, replacing the block from an earlier run."""
    h = re.sub(r"<!-- %s:start -->.*?<!-- %s:end -->" % (marker, marker), "", h, flags=re.S)
    assert before in h, (marker, before)
    return h.replace(before, block + before, 1)

# ───────────────────────── 0b. search basics on every page (Dec 2026 SEO scan) ─────────────────────────
# Opening hours are those on the Google Business Profile (daily 8:00 to 18:00): change both together.
# No exact coordinates: the published address is only "Business Bay" and the Google profile shows no address. The map link is the Google Maps listing.
HOURS = '"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"08:00","closes":"18:00"}],"hasMap":"https://maps.google.com/?cid=15124861093576252841",'
HID = ' style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap"'   # headings for screen readers only
DESCS = {   # Google descriptions of the pages that are not generated below; keep them under 155 characters
    "index.html": "Turnkey furniture packages, interior design and fit-out for Dubai homes and holiday rentals. 400+ units furnished, studios ready from 15 days.",
    "about/index.html": "Founded by architect Halla Alfahmawi, Nuwah Interiors designs, builds and furnishes homes for owners and property investors in Dubai.",
    "packages/index.html": "Furniture packages for Dubai apartments, studio to 4-bedroom, with clear prices in AED. Three tiers, DTCM add-on, studios delivered from 15 days.",
    "book/index.html": "Book your furniture package online and pay in full or split it with Tamara, with no late fees. 4-bedroom homes reserve with an AED 50,000 deposit.",
}

def img_size(m):
    """Adds the photo's own width and height to an <img> that has none, so the page doesn't jump while it loads."""
    tag = m.group(0)
    src = re.search(r'\s(?:data-)?src="(/assets/[^"?]+\.(?:webp|jpg|png))"', tag)
    if not src or re.search(r'\s(?:width|height)="', tag): return tag
    from PIL import Image
    return re.sub(r'\s*/?>$', lambda e: ' width="%d" height="%d"%s' % (Image.open(os.path.join(root, *src.group(1).strip("/").split("/"))).size + (e.group(0),)), tag)

def basics(h, key):
    if key in DESCS:
        for a in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            h = re.sub(r'(<meta %s content=")[^"]*"' % a, lambda m: m.group(1) + DESCS[key] + '"', h, count=1)
    if '"openingHoursSpecification"' not in h:
        h = h.replace('"areaServed":[{"@type":"City","name":"Dubai"}', HOURS + '"areaServed":[{"@type":"City","name":"Dubai"}', 1)
    if key.startswith("book/"): return h
    h = re.sub(r'<img\b[^>]*>', img_size, h)
    if "<main" not in h and '<footer class="footer">' in h:   # one <main> between the menu and the footer
        h = h.replace("</header>", "</header>\n<main>", 1).replace('<footer class="footer">', '</main>\n<footer class="footer">', 1)
    if key == "index.html":   # one <h1>: the phone headline; the computer version keeps a heading for screen readers
        h = re.sub(r'<h1 class="sr">.*?</h1>', '<div class="sr" role="heading" aria-level="1">Furniture packages for Dubai homes, ready to let from 15 days.</div>', h, flags=re.S)
        bar = re.search(r'<header class="bar".*?</header>\n*', h, re.S)
        if bar and h.index("<main>") < bar.start():   # the computer menu belongs before <main>
            h = h.replace(bar.group(0), "", 1).replace("<main>", bar.group(0).strip() + "\n<main>", 1)
    if key == "portfolio/index.html":   # the first photo is on the first screen, so it loads straight away
        i = h.index('id="gallery"')
        h = h[:i] + re.sub(r'(<img[^>]*?) loading="lazy"', r'\1', h[i:h.index("</figure>", i)], count=1) + h[h.index("</figure>", i):]
    if key == "joinery/index.html" and "What we build" not in h:
        h = h.replace('<div class="grid-3">', "<h2%s>What we build</h2>\n    <div class=\"grid-3\">" % HID, 1)
    return h

# ───────────────────────── 0c. photos on the packages and the enquiry page ─────────────────────────
# Only real Nuwah projects. No record says which tier a home was, so captions never name a tier, and a home size
# is named only where it is known: the two studios, The Edge and Al Reeman (1 bedroom), Lawnz by Danube (2 bedroom) and Downtown Views (3 bedroom).
# No photo is known to be a 4 bedroom home yet: when one is, add it to "own" and give the set a title.
# The photo row lower on the Packages page uses work-91, 66, 89, 44, 13 and 17: don't use those here (no photo twice on a page).
HOME = "a home we furnished"
PHOTO_CAPS = {
    "work-94": "Studio we furnished", "work-95": "Dining corner, studio we furnished",
    "case-the-edge-sofa-wall": "Living room, 1-bedroom at The Edge", "case-the-edge-living-dining": "Living and dining, 1-bedroom at The Edge",
    "case-the-edge-bedroom": "Bedroom, 1-bedroom at The Edge", "case-the-edge-tv-wall": "TV wall and kitchen, 1-bedroom at The Edge",
    "case-the-edge-dining-kitchen": "Dining, 1-bedroom at The Edge", "case-the-edge-desk-wall": "Bedroom desk, 1-bedroom at The Edge",
    "case-al-reeman-living-dining": "Living and dining, 1-bedroom at Al Reeman, Abu Dhabi", "case-al-reeman-sofa": "Living room, 1-bedroom at Al Reeman, Abu Dhabi",
    "case-al-reeman-bedroom": "Bedroom, 1-bedroom at Al Reeman, Abu Dhabi", "case-al-reeman-wardrobe": "Wardrobe, 1-bedroom at Al Reeman, Abu Dhabi",
    "case-lawnz-by-danube-living-dining": "Living area, 2-bedroom at Lawnz by Danube", "case-lawnz-by-danube-green-bedroom": "Green bedroom, 2-bedroom at Lawnz by Danube",
    "case-lawnz-by-danube-blush-bedroom": "Blush bedroom, 2-bedroom at Lawnz by Danube", "case-lawnz-by-danube-teal-sofa": "Living room, 2-bedroom at Lawnz by Danube",
    "work-42": "Living room, 3-bedroom at Downtown Views", "work-88": "Bedroom desk, 3-bedroom at Downtown Views",
    "work-08": "Living and dining, " + HOME, "work-71": "Dining, " + HOME, "work-68": "Dining, " + HOME, "work-36": "Living and dining, " + HOME,
    "work-90": "Living and kitchen, " + HOME, "work-96": "Living and dining, " + HOME, "work-97": "Living and dining, " + HOME, "work-69": "Dining, " + HOME,
    "work-46": "Twin bedroom, " + HOME, "work-82": "Bunk room, " + HOME,
}
PHOTO_CAPS.update({"work-%s" % n: "Living room, " + HOME for n in ("04", "07", "14", "15", "20", "99", "100")})
PHOTO_CAPS.update({"work-%s" % n: "Bedroom, " + HOME for n in ("45", "63", "65", "92", "98", "101")})
PHOTO_CAPS.update({"work-101": "Lux studio we furnished", "mural-waves": "Painted wave wall, the same Lux studio"})
MURAL = """<!-- mural:start --><section class="section mural" id="mural" data-track-section="The mural studio">
  <div class="wrap">
    <figure class="mural-bed"><img src="/assets/web/work-101-800.webp" srcset="/assets/web/work-101-800.webp 640w, /assets/web/work-101.webp 960w" sizes="(max-width: 820px) 100vw, 56vw" width="960" height="1200" loading="lazy" alt="Bedroom with a mural of a woman among red clouds above the bed, pale wall panels and rust cushions" /></figure>
    <div class="mural-text"><h2>One studio, two murals.</h2><p>A Lux studio we furnished, with one painted wall above the bed and another by the window.</p><a class="btn" href="/packages/#studio">See the Lux studio</a></div>
    <figure class="mural-sea"><img src="/assets/web/mural-waves-800.webp" srcset="/assets/web/mural-waves-800.webp 600w, /assets/web/mural-waves.webp 1200w" sizes="(max-width: 820px) 50vw, 30vw" width="1200" height="1600" loading="lazy" alt="Painted wave mural framed in pearl-like beads beside a wood panel, with red amaranth and eucalyptus in a vase" /></figure>
  </div>
</section><!-- mural:end -->"""
SIZE_PHOTOS = {   # cards: the photo on Standard, Premium and Lux. own: homes of this size. more: other homes.
    "studio": dict(title="Studios we've furnished", cards=["work-94", "work-95", "work-101"], own=["work-94", "work-95"],
                   more=["work-101", "mural-waves", "work-99", "work-100", "work-92", "work-14"]),
    "b1": dict(title="1-bedrooms we've furnished", cards=["case-the-edge-sofa-wall", "case-the-edge-living-dining", "case-the-edge-bedroom"],
               own=["case-the-edge-sofa-wall", "case-the-edge-living-dining", "case-the-edge-bedroom", "case-the-edge-tv-wall", "case-the-edge-dining-kitchen", "case-the-edge-desk-wall",
                    "case-al-reeman-living-dining", "case-al-reeman-sofa", "case-al-reeman-bedroom", "case-al-reeman-wardrobe"],
               more=["work-20"]),
    "b2": dict(title="A 2-bedroom we furnished", cards=["case-lawnz-by-danube-living-dining", "case-lawnz-by-danube-blush-bedroom", "case-lawnz-by-danube-green-bedroom"],
               own=["case-lawnz-by-danube-living-dining", "case-lawnz-by-danube-blush-bedroom", "case-lawnz-by-danube-green-bedroom", "case-lawnz-by-danube-teal-sofa"],
               more=["work-90", "work-97", "work-98"]),
    "b3": dict(title="A 3-bedroom we furnished", cards=["work-42", "work-88", "work-15"], own=["work-42", "work-88"],
               more=["work-15", "work-08", "work-71", "work-65", "work-46", "work-68"]),
    "b4": dict(title="", cards=["work-04", "work-07", "work-96"], own=[],
               more=["work-04", "work-07", "work-96", "work-36", "work-63", "work-69", "work-45", "work-82"]),
    "any": dict(title="", cards=[], own=[], more=["case-the-edge-sofa-wall", "work-94", "case-lawnz-by-danube-living-dining", "work-97", "work-42", "work-98", "work-04", "work-15"]),
}
CAMERA = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8.5" cy="10" r="1.6"/><path d="M4 17l5-4 3.5 2.5L16 12l5 4"/></svg>'

def photo_info(n):
    from PIL import Image
    path = os.path.join(root, "assets", "web", n)
    w, h = Image.open(path + ".webp").size
    d = {"w": w, "h": h, "cap": PHOTO_CAPS[n]}
    if os.path.exists(path + "-800.webp"): d["small"] = Image.open(path + "-800.webp").size[0]
    return d

def photo_script(sets):
    import json, hashlib
    ids = {n for k in sets for n in SIZE_PHOTOS[k]["own"] + SIZE_PHOTOS[k]["more"]}
    data = {"photos": {n: photo_info(n) for n in sorted(ids)}, "sets": {k: {x: SIZE_PHOTOS[k][x] for x in ("title", "own", "more")} for k in sets}}
    return '<script>window.nuwahPhotos=%s</script><script src="/photos.js?v=%s" defer></script>' % (
        json.dumps(data, separators=(",", ":")), hashlib.md5(rd("photos.js").encode()).hexdigest()[:8])

PK_PHOTO_CSS = """<style>
.tier-photo{display:block;width:100%;padding:0;border:0;background:var(--sand);aspect-ratio:4/3;overflow:hidden;border-radius:2px;cursor:pointer}
.tier-photo img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 62%}
.tier-cap{margin:8px 0 20px;font-size:12.5px;line-height:1.4;color:var(--ink-soft)}
.tier .btn-photos{display:flex;align-items:center;justify-content:center;gap:9px;margin-bottom:10px;font-family:inherit;line-height:inherit;background:var(--olive-tint);color:var(--olive-deep);border:1px solid var(--olive)}
.tier .btn-photos:hover{background:var(--olive);color:var(--white)}
.tiers{align-items:stretch}.tier{display:flex;flex-direction:column}.tier ul{flex:1 0 auto}
.pv{width:100%;max-width:none;height:100%;max-height:none;margin:0;padding:0;border:0;background:var(--paper);color:var(--ink);overscroll-behavior:contain}
.pv::backdrop{background:var(--paper)}
html:has(.pv[open]){overflow:hidden}
.pv-top{position:sticky;top:0;z-index:1;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px var(--gutter);background:var(--paper);border-bottom:1px solid var(--line)}
.pv-top h2{font-size:24px;margin:0}
.pv-top button{flex:none;min-height:44px;padding:0 16px;border:1px solid var(--ink);border-radius:2px;background:none;color:var(--ink);font:inherit;font-size:14px;font-weight:600;cursor:pointer}
.pv-in{max-width:var(--max);margin:0 auto;padding:18px var(--gutter) 40px}
.pv-note{margin:0;font-size:14.5px;color:var(--ink-soft)}
.pv-body h3{font-size:24px;margin:22px 0 12px}
.pv-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px 16px;grid-auto-flow:dense;align-items:start}
.pv-grid figure{margin:0}
.pv-grid .wide{grid-column:span 2}
.pv-grid img{display:block;width:100%;height:auto;aspect-ratio:3/4;object-fit:cover;border-radius:2px;background:var(--sand)}
.pv-grid .wide img{aspect-ratio:3/2}
.pv-grid figcaption{margin-top:6px;font-size:13px;color:var(--ink-soft)}
.pv-end{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}
.pv-end button{font-family:inherit}
@media (max-width:820px){.pv-grid{grid-template-columns:repeat(2,1fr)}}
@media (min-width:561px) and (max-width:820px){.tier-photo{aspect-ratio:2/1}}
@media (max-width:560px){.tier{padding:28px 20px 26px}.pv-grid{grid-template-columns:1fr}.pv-grid .wide{grid-column:auto}.pv-end .btn{width:100%;text-align:center}}
</style>"""
PV = """<dialog class="pv" id="photoView" aria-labelledby="pvTitle">
  <div class="pv-top"><h2 id="pvTitle">Our work</h2><button type="button" class="pv-close">Close</button></div>
  <div class="pv-in">
    <p class="pv-note">Real homes, furnished by us. Yours will be styled for your space, so it won't look exactly the same.</p>
    <div class="pv-body"></div>
    <div class="pv-end"><button type="button" class="btn pv-close">Back to the packages</button><a class="btn btn-ghost" href="/portfolio/">See the full portfolio</a></div>
  </div>
</dialog>
"""
ENQ_PHOTOS = """<!-- enqph:start --><style>
.enq-photos{display:inline-flex;align-items:center;gap:9px;min-height:44px;padding:0 18px;border:1px solid var(--olive);border-radius:99px;background:var(--olive-tint);color:var(--olive-deep);font:inherit;font-size:14px;font-weight:600;cursor:pointer}
.enq-photos:hover{background:var(--white)}
.enq-bubble{position:relative;margin-top:12px;padding:14px 0 12px;border-radius:22px;background:var(--olive-tint);transform-origin:90px 0;animation:bubble .28s cubic-bezier(.2,.8,.3,1)}
.enq-bubble::before{content:"";position:absolute;top:-7px;left:84px;width:14px;height:14px;background:var(--olive-tint);transform:rotate(45deg)}
.enq-bubble[hidden]{display:none}
@keyframes bubble{from{opacity:0;transform:scale(.3)}}
@media (prefers-reduced-motion:reduce){.enq-bubble{animation:none}}
.eb-row{display:flex;gap:10px;height:318px;overflow-x:auto;overflow-y:hidden;padding:0 16px;scrollbar-width:thin;scrollbar-color:var(--olive) transparent}
.eb-row figure{flex:none;width:195px;margin:0}
.eb-row .wide{width:346px}
.eb-row img{display:block;width:100%;height:260px;object-fit:cover;border-radius:10px;background:var(--sand)}
.eb-row figcaption{margin-top:5px;font-size:12px;line-height:1.35;color:var(--ink-soft)}
.eb-note{margin:6px 16px 0;font-size:12.5px;color:var(--ink-soft)}
@media (max-width:820px){.eb-row{height:252px}.eb-row figure{width:150px}.eb-row .wide{width:266px}.eb-row img{height:200px}}
</style>
    <div class="enq-head enq-look">
      <button type="button" class="enq-photos" id="enqPhotos" aria-expanded="false" aria-controls="enqBubble" data-track="enquiry_photos">""" + CAMERA + """<span>See homes we've furnished</span></button>
      <div class="enq-bubble" id="enqBubble" data-private hidden><div class="eb-row" tabindex="0" role="group" aria-label="Photos of homes we've furnished"></div><p class="eb-note">Real homes, furnished by us. Yours will be styled for your space.</p></div>
    </div>
    <!-- enqph:end -->"""

def card_photos(h):
    """A real photo and a "See photos" button on each package, and the home size in its "enquire first" link."""
    h = re.sub(r"<!-- ph:start -->.*?<!-- ph:end -->", "", h, flags=re.S)
    def panel(m):
        unit, cards = m.group(1), iter(SIZE_PHOTOS[m.group(1)]["cards"])
        def card(c):
            n = next(cards); p = photo_info(n); small = "small" in p
            data = 'data-photos="%s" data-first="%s" data-track="package_photos"' % (unit, n)
            img = '<img src="/assets/web/%s%s.webp"%s width="%d" height="%d" alt="%s" loading="lazy" />' % (n, "-800" if small else "",
                ' srcset="/assets/web/%s-800.webp %dw, /assets/web/%s.webp %dw" sizes="(max-width: 820px) 90vw, 320px"' % (n, p["small"], n, p["w"]) if small else "", p["w"], p["h"], html.escape(p["cap"], quote=True))
            top = '<!-- ph:start --><button type="button" class="tier-photo" %s aria-label="See photos: %s">%s</button><p class="tier-cap">%s</p><!-- ph:end -->' % (data, html.escape(p["cap"], quote=True), img, p["cap"])
            btn = '<!-- ph:start --><button type="button" class="btn btn-photos" %s>%sSee photos</button><!-- ph:end -->' % (data, CAMERA)
            return c.group(1) + top + c.group(2) + btn + c.group(3)
        out, n = re.subn(r'(<div class="tier(?: feat)?">(?:<span class="tier-top">[^<]*</span>)?)(.*?)(<a class="btn)', card, m.group(0), flags=re.S)
        assert n == 3, (unit, n)
        return re.sub(r'(class="tier-enq" href=")/enquire/[^"]*"', r'\1/enquire/?unit=%s"' % unit, out)
    h, n = re.subn(r'<div class="panel(?: on)?" id="p-(\w+)">.*?(?=<div class="panel"|<p class="hint")', panel, h, flags=re.S)
    assert n == 5, n
    h = h.replace('src="/assets/web/work-42-800.webp" alt="Living room with sculptural pendant and backlit TV wall"', 'src="/assets/web/work-17-800.webp" alt="Living room with petal-shaped pendant and wood TV wall"')
    h = put(h, "phcss", "<!-- phcss:start -->" + PK_PHOTO_CSS + "<!-- phcss:end -->", "</head>")
    return put(h, "phview", "<!-- phview:start -->" + PV + photo_script(["studio", "b1", "b2", "b3", "b4"]) + "<!-- phview:end -->", "</body>")

def enquire_photos(h):
    h = put(h, "enqph", ENQ_PHOTOS, '<main class="form-card"')
    return put(h, "phview", "<!-- phview:start -->" + photo_script(list(SIZE_PHOTOS)) + "<!-- phview:end -->", "</body>")

# ───────────────────────── 1. patch the existing pages ─────────────────────────
existing = ["index.html", "404.html"] + [os.path.relpath(p, root) for p in
            glob.glob(os.path.join(root, "*", "index.html")) + glob.glob(os.path.join(root, "*", "*", "index.html"))]

def patch(h, rel):
    # Abu Dhabi: we now take Dubai projects only
    h = h.replace('{"@type":"City","name":"Dubai"},{"@type":"City","name":"Abu Dhabi"},', '{"@type":"City","name":"Dubai"},')
    h = h.replace("<option>Abu Dhabi</option>", "")
    h = h.replace("<span>Saadiyat Beach Residence</span>", "")
    h = h.replace("All of Dubai and Abu Dhabi. Recent projects include Palm Jumeirah, Emaar Beachfront, Dubai Hills, Downtown, Business Bay, Dubai South and Saadiyat.",
                  "All of Dubai. Recent projects include Palm Jumeirah, Emaar Beachfront, Dubai Hills, Downtown, Business Bay and Dubai South.")
    h = h.replace("to Dubai Hills, Downtown and Saadiyat,", "to Dubai Hills and Downtown,")
    h = h.replace("across Dubai and Abu Dhabi, from Palm Jumeirah to Saadiyat", "across Dubai, from Palm Jumeirah to Downtown")
    h = h.replace("across Dubai and Abu Dhabi — residential, hospitality and commercial, from Palm Jumeirah to Saadiyat.", "across Dubai — residential, hospitality and commercial, from Palm Jumeirah to Downtown.")
    h = h.replace("Projects across the UAE", "Projects across Dubai")
    # nav: Fit-out after Packages
    if 'href="/fit-out/"' not in h.split("<footer")[0]:
        h = re.sub(r'(<li><a(?: class="active")? href="/packages/">Packages</a></li>)(\s*)', r'\1\2<li><a href="/fit-out/">Fit-out</a></li>\2', h, count=1)
    # WhatsApp number of the day, on every page
    h = re.sub(r'<!-- wa-day:start -->.*?<!-- wa-day:end -->', "", h, flags=re.S)
    h = h.replace("<!-- ga:end -->", "<!-- ga:end -->" + WA_DAY, 1)
    # WhatsApp hidden for one ad's visitors, except on customers' own payment pages
    h = re.sub(r'<!-- no-wa:start -->.*?<!-- no-wa:end -->', "", h, flags=re.S)
    if not re.match(r'book/(pay|done)/', rel.replace("\\", "/")):
        h = h.replace("<!-- ga:end -->", "<!-- ga:end -->" + NO_WA, 1)
    # shared footer + floating WhatsApp button
    if "<footer" in h:
        h = re.sub(r'<footer class="footer">.*?</footer>(\s*<a class="wa-float".*?</a>)?', lambda m: FOOTER + "\n" + FLOAT, h, count=1, flags=re.S)
    else:
        h = re.sub(r'<a class="wa-float".*?</a>\n', "", h, flags=re.S).replace("</body>", FLOAT + "\n</body>")
    # the same ready-made message in every WhatsApp link; customers' own payment pages don't need the renters' line
    h = re.sub(r'https://wa\.me/\d+\?text=[^"]*', lambda m: WA, h)
    if re.match(r'book/(pay|done)/', rel.replace("\\", "/")):
        h = re.sub(r'<small class="wa-note">.*?</small>', "", h)
    if rel == "index.html":
        # the home with the two murals, right after the packages (Halla, 2 Jan 2027: "a strong highlight")
        h = re.sub(r"<!-- mural:start -->.*?<!-- mural:end -->\n\n", "", h, flags=re.S)
        h = h.replace('<section class="section path"', MURAL + '\n\n<section class="section path"', 1)
        # the renters' line by the homepage's own WhatsApp button in the slideshow (computers)
        h = re.sub(r'\s*<p class="wa-note">.*?</p>', "", h)
        h = re.sub(r'(<div class="two-cta">.*?</div>)', lambda m: m[1] + '<p class="wa-note">%s</p>' % WA_NOTE, h, count=1)
        h = h.replace("<h3>Fit-out</h3>", '<h3><a href="/fit-out/">Fit-out</a></h3>')
        h = h.replace("<h3>Holiday-home furnishing</h3>", '<h3><a href="/holiday-homes/">Holiday-home furnishing</a></h3>')
        for name, slug in [("Palm Jumeirah", "palm-jumeirah"), ("Emaar Beachfront", "emaar-beachfront"), ("Dubai Hills", "dubai-hills"),
                           ("Downtown", "downtown-dubai"), ("Business Bay", "business-bay")]:
            h = h.replace("<span>%s</span>" % name, '<span><a href="/areas/%s/">%s</a></span>' % (slug, name))
    # links to the project pages (case studies)
    key = rel.replace("\\", "/")
    if key == "index.html" and "/projects/" not in h.split("<footer")[0]:
        h = h.replace('<a class="btn btn-ghost" href="/portfolio/">See all 63 photos</a>', '<div><a class="btn btn-ghost" href="/projects/">Explore projects</a> &nbsp; <a class="btn btn-ghost" href="/portfolio/">See all 63 photos</a></div>')
    if key == "portfolio/index.html" and "/projects/" not in h.split("<footer")[0]:
        h = h.replace("Tap any image to view it full size.</p>", 'Tap any image to view it full size, or <a href="/projects/" style="color:var(--olive);font-weight:600">see selected projects room by room</a>.</p>')
        for name, slug in [("Belgravia Heights", "belgravia-heights"), ("Grande Downtown", "grande-downtown"), ("Lawnz by Danube", "lawnz-by-danube"),
                           ("Azizi Fawad", "azizi-fawad"), ("Onyx", "onyx"), ("Office, Deira · 6,000 sqft", "deira-office")]:
            h = h.replace("<span>%s</span>" % name, '<span><a href="/projects/%s/">%s</a></span>' % (slug, name))
    if key == "packages/index.html" and "/guides/" not in h.split("<footer")[0]:
        h = h.replace("Fit-out works are not included in furniture packages and are quoted separately.</p>", 'Fit-out works are not included in furniture packages and are quoted separately. Working out a budget? <a href="/guides/cost-to-furnish-1-bedroom-dubai/" style="color:var(--olive);font-weight:600">See what a 1-bedroom costs in full</a>.</p>', 1)
    if key == "enquire/index.html" and "consent" not in h:
        h = h.replace('<p class="error" id="error">', '<p class="hint consent" style="margin:14px 0 0">By sending this form you agree to our <a href="/privacy/">privacy policy</a>. We use your contact details only to reply to your enquiry.</p>\n          <p class="error" id="error">', 1)
    # AI and search answers: questions, prices and reviews that can be quoted (section 0)
    if '"sameAs":["https://www.instagram.com/nuwah.interiors/"]' in h:
        h = h.replace('"sameAs":["https://www.instagram.com/nuwah.interiors/"]', '"sameAs":["https://www.instagram.com/nuwah.interiors/","%s"]' % GOOGLE_PROFILE)
    CTA = '<section class="section" style="background:var(--olive-tint)">\n  <div class="wrap" style="text-align:center">'
    if key == "packages/index.html":
        h = put(h, "reviews", REVIEWS_HTML, CTA)
        h = put(h, "pkfaq", PK_SECTION, "<!-- reviews:start -->")
        h = put(h, "pkld", "<!-- pkld:start -->" + PK_FAQ_LD + PK_CATALOG + "<!-- pkld:end -->", "<!-- seo:end -->")
        h = h.replace("Studio edition pricing shown; larger units are quoted to size.", "The prices are the same for every unit size.")
        h = h.replace("<p>55″ Hisense Smart TV, espresso machine,", "<p>Hisense Smart TV (55″ for a studio, 65″ for larger units), espresso machine,")
        h = h.replace("<p>Gas cooker, fridge and washing machine (Midea / Hisense).", "<p>Gas cooker, fridge and washing machine (Midea / Hisense), plus a dishwasher for 1-bedroom units and larger.")
        h = h.replace('<a href="/guides/cost-to-furnish-1-bedroom-dubai/" style="color:var(--olive);font-weight:600">See what a 1-bedroom costs in full</a>.',
                      '<a href="%s" style="color:var(--olive);font-weight:600">See the full cost for each size</a>.' % GUIDE_ALL)
        h = card_photos(h)
    if key == "enquire/index.html":
        h = enquire_photos(h)
    if key == "joinery/index.html":
        h = put(h, "jnfaq", JN_SECTION, CTA)
        h = put(h, "jnld", "<!-- jnld:start -->" + JN_FAQ_LD + "<!-- jnld:end -->", "<!-- seo:end -->")
    if key == "about/index.html":
        h = put(h, "reviews", REVIEWS_HTML, CTA)
    return basics(h, key)

for rel in existing:
    old = rd(rel); new = patch(old, rel)
    if new != old: wr(rel, new)
    print("patched" if new != old else "same   ", rel)

# ───────────────────────── 2. page shell, taken from the joinery page ─────────────────────────
base = rd(os.path.join("joinery", "index.html"))
J_TITLE = "In-House Joinery Factory, Ajman | Nuwah Interiors"
J_DESC = re.search(r'<meta name="description" content="([^"]*)"', base).group(1)
HEAD = re.sub(r'<!-- jnld:start -->.*?<!-- jnld:end -->', '', base[:base.index('<header class="nav">')], flags=re.S)
NAV = base[base.index('<header class="nav">'):base.index("</header>") + 9].replace(' class="active"', "")

def page(path, title, desc, body, extra_head=""):
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    head = HEAD.replace(J_TITLE, t).replace(J_DESC, d).replace("https://nuwahinteriors.ae/joinery/", "https://nuwahinteriors.ae" + path)
    head = head.replace("<!-- seo:end -->", extra_head + "<!-- seo:end -->")
    nav = NAV.replace('<a href="%s">' % path, '<a class="active" href="%s">' % path)
    wr(os.path.join(path.strip("/").replace("/", os.sep), "index.html"),
       basics(head + nav + "\n\n" + body.strip() + "\n\n" + FOOTER + "\n" + FLOAT + "\n\n</body>\n</html>", path.strip("/") + "/index.html"))
    print("wrote  ", path)

def cta(h2, p):
    return """<section class="section" style="background:var(--olive-tint)">
  <div class="wrap" style="text-align:center">
    <h2 style="margin-bottom:14px">%s</h2>
    <p class="lede" style="margin:0 auto 28px">%s</p>
    <a class="btn" href="/enquire/">Start an enquiry</a> &nbsp; <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener" onclick="window.gtag&&gtag('event','whatsapp_click',{placement:'page_cta'})">WhatsApp us</a>
  </div>
</section>""" % (h2, p, WA)

PRICES = """<div style="overflow-x:auto"><table class="ptable">
      <thead><tr><th>Unit</th><th>Standard</th><th>Premium</th><th>Lux</th></tr></thead>
      <tbody>
        <tr><td>Studio</td><td>AED 16,000</td><td>AED 25,000</td><td>AED 40,000</td></tr>
        <tr><td>1 bedroom</td><td>AED 22,000</td><td>AED 26,000</td><td>AED 48,000</td></tr>
        <tr><td>2 bedroom</td><td>AED 35,000</td><td>AED 55,000</td><td>AED 75,000</td></tr>
        <tr><td>3 bedroom</td><td>AED 55,000</td><td>AED 85,000</td><td>AED 120,000</td></tr>
        <tr><td>4 bedroom</td><td>AED 65,000</td><td>AED 95,000</td><td>AED 145,000</td></tr>
      </tbody>
    </table></div>
    <p class="hint" style="margin-top:14px">Prices include 5% VAT and are confirmed in your quotation after the site visit. Every package comes with a one-year warranty on everything we supply. Appliances, household items and fit-out works are quoted separately.</p>"""

def photo(n, alt):
    return '<figure><img src="/assets/web/work-%02d-800.webp" alt="%s" loading="lazy" /></figure>' % (n, alt)

# ───────────────────────── 3. fit-out ─────────────────────────
vis, ld = faq([
    ("What does a fit-out with Nuwah cover?", "Civil works, partitions, ceilings, flooring, painting, HVAC, electrical and plumbing installations, kitchens, bathrooms and fitted joinery. Design, 3D visualisation and technical drawings come from the same team."),
    ("How is a fit-out priced?", "Every fit-out is quoted after a site visit, as an itemised quotation for the agreed scope. Furniture packages have fixed prices; fit-out depends on the unit and the works, so we do not publish a rate."),
    ("Can you renovate and furnish in one project?", "Yes. The same team handles the renovation, builds the joinery in our Ajman factory and delivers the loose furniture, so there is one contractor and one handover."),
    ("Do you take commercial projects?", "Yes. We fit out offices and hospitality spaces as well as homes, including <a href=\"/projects/deira-office/\">a 6,000 sq ft office in Deira</a>."),
    ("Which areas do you cover?", "All of Dubai, apartments and villas."),
])
page("/fit-out/", "Interior Fit-Out & Renovation in Dubai | Nuwah Interiors",
     "Apartment, villa and office fit-out in Dubai from one team: design, civil works, flooring, kitchens, bathrooms and joinery from our own factory.",
"""<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Fit-out · Renovation</p>
      <h1 style="margin-bottom:18px">Fit-out and renovation, from one team.</h1>
      <p class="lede">We take a unit from bare or dated to finished: design, civil works, ceilings, flooring, kitchens, bathrooms and fitted joinery. One contractor, one programme, one handover.</p>
      <p class="lede">The joinery is cut and built in our own factory in Ajman, so the longest lead item on most projects is in our hands.</p>
      <div class="hero-actions"><a class="btn" href="/enquire/">Request a site visit</a><a class="btn btn-ghost" href="/portfolio/">See our work</a></div>
    </div>
    <div class="img"><img src="/assets/web/work-15-800.webp" alt="Living room with marble TV wall and feature ceiling, fitted out by Nuwah Interiors" /></div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <p class="eyebrow">What we do</p>
    <h2 style="margin-bottom:28px">Scope we handle in-house.</h2>
    <div class="grid-3">
      <div class="card"><h3>Design</h3><ul><li>Concept and space planning</li><li>3D visualisation</li><li>Technical drawings</li><li>Site supervision</li></ul></div>
      <div class="card"><h3>Build</h3><ul><li>Civil works and partitions</li><li>Ceilings and flooring</li><li>Painting and wall finishes</li><li>HVAC, electrical and plumbing</li></ul></div>
      <div class="card"><h3>Kitchens and bathrooms</h3><ul><li>Kitchen cabinets and counters</li><li>Bathroom renovation</li><li>Vanities and mirrors</li><li>Tiling</li></ul></div>
      <div class="card"><h3>Joinery</h3><ul><li>TV and feature walls</li><li>Wardrobes and walk-ins</li><li>Consoles and desks</li><li><a href="/joinery/">Built in our Ajman factory</a></li></ul></div>
      <div class="card"><h3>Homes</h3><ul><li>Apartment renovation</li><li>Villa renovation</li><li>Terraces and balconies</li><li>Handover-ready for letting</li></ul></div>
      <div class="card"><h3>Commercial</h3><ul><li>Office fit-out</li><li>Reception and meeting rooms</li><li>Hospitality millwork</li><li>Custom to drawing</li></ul></div>
    </div>
  </div>
</section>

<section class="section" style="background:var(--sand)">
  <div class="wrap">
    <p class="eyebrow">How it runs</p>
    <h2 style="margin-bottom:28px">Five steps, one point of contact.</h2>
    <div class="grid-3">
      <div class="card"><h3>1. Site visit</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">We measure the unit, look at what is there and agree the scope with you.</p></div>
      <div class="card"><h3>2. Design</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">Layouts, finishes and 3D views, so you see the result before work starts.</p></div>
      <div class="card"><h3>3. Quotation</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">An itemised price for the agreed scope, with payment stages set out upfront.</p></div>
      <div class="card"><h3>4. Works</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">Site works and factory joinery run in parallel, supervised by our team.</p></div>
      <div class="card"><h3>5. Handover</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">Snagging and handover. Add a <a href="/packages/" style="color:var(--olive);font-weight:600">furniture package</a> and the unit is ready to live in or let.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Common questions</p>
      <h2 style="margin-bottom:18px">Fit-out, answered.</h2>
      <p class="lede">Send drawings, photos or just the unit type and location. We reply with the next step and a site visit time.</p>
    </div>
    <div>
""" + vis + """
    </div>
  </div>
</section>

""" + cta("Planning a renovation?", "Tell us the unit and the works you have in mind. We'll arrange a site visit anywhere in Dubai."), ld)

# ───────────────────────── 4. holiday homes ─────────────────────────
vis, ld = faq([
    ("What is in the household and DTCM add-on?", "The items a holiday-home inspection expects and a guest needs from day one, from kitchenware and a safe box to a first-aid kit and iron board. It is added to any furniture package."),
    ("How fast can a unit be ready to list?", "From signing, a studio takes 15 days, a 1 bedroom 20 to 25 days and a 2 bedroom 25 to 30 days. For 3 and 4 bedroom homes the date is agreed at the site visit. The unit is handed over furnished, styled and photographed."),
    ("Can I pay in instalments?", "Yes. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 payments with Tamara. 4-bedroom packages are reserved with an AED 50,000 deposit."),
    ("Do you furnish several units at once?", "Yes. We furnish batches of units for operators and landlords. Choose Several units on the enquiry form and we'll call you for the details."),
])
page("/holiday-homes/", "Holiday Home Furnishing Dubai | DTCM-Ready | Nuwah Interiors",
     "Furnish a Dubai holiday home from AED 16,000: complete packages with a household and DTCM add-on, styled and photographed. Studios ready from 15 days.",
"""<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Holiday homes · Short-term rentals</p>
      <h1 style="margin-bottom:18px">Holiday-home furnishing, studios ready to list from 15 days.</h1>
      <p class="lede">A short-term rental earns nothing while it sits empty. We furnish, style and photograph the unit as one package, with the household items a holiday-home inspection expects.</p>
      <p class="lede">Over four years we have furnished more than 400 units for landlords and holiday-home operators across Dubai.</p>
      <div class="hero-actions"><a class="btn" href="/packages/">See the packages</a><a class="btn btn-ghost" href="/enquire/">Start an enquiry</a></div>
    </div>
    <div class="img"><img src="/assets/web/work-91-800.webp" alt="Furnished bedroom prepared for holiday letting by Nuwah Interiors" /></div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <p class="eyebrow">What you get</p>
    <h2 style="margin-bottom:28px">Everything a guest-ready unit needs.</h2>
    <div class="grid-3">
      <div class="card"><h3>Complete furniture</h3><ul><li>Bed and mattress</li><li>Sofa and dining</li><li>Curtains and carpet</li><li>Lighting, artwork and styling</li></ul></div>
      <div class="card"><h3>Household and DTCM add-on</h3><ul><li>Kitchenware</li><li>Safe box</li><li>First-aid kit</li><li>Iron and iron board</li></ul></div>
      <div class="card"><h3>Ready for listing</h3><ul><li>Property staging</li><li>Photographed at handover</li><li>Furnished to holiday-home standard</li><li>Batch furnishing for operators</li></ul></div>
    </div>
  </div>
</section>

<section class="section" style="background:var(--sand)">
  <div class="wrap">
    <p class="eyebrow">Package prices</p>
    <h2 style="margin-bottom:24px">Clear prices, studio to four-bed.</h2>
    """ + PRICES + """
    <p style="margin-top:24px"><a class="btn" href="/book/">Furnish now, pay later</a> &nbsp; <a class="btn btn-ghost" href="/packages/">Compare the tiers</a></p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Delivered units</p>
    <div class="gallery">
      """ + photo(8, "Living room furnished for a holiday rental by Nuwah Interiors") + photo(62, "Bedroom furnished for a holiday rental by Nuwah Interiors") + photo(70, "Dining area and kitchen furnished by Nuwah Interiors") + """
    </div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Common questions</p>
      <h2 style="margin-bottom:18px">Holiday homes, answered.</h2>
      <p class="lede">Operators and landlords: tell us the building and the number of units and we will come back with a package recommendation.</p>
      <p><a href="/guides/cost-to-furnish-holiday-home-dubai/" style="color:var(--olive);font-weight:600">See the full cost of a guest-ready unit</a></p>
    </div>
    <div>
""" + vis + """
    </div>
  </div>
</section>

""" + cta("Got keys and no furniture?", "Tell us the unit type and location. We'll recommend a tier and book a site visit."), ld)

# ───────────────────────── 5. area pages ─────────────────────────
AREAS = [
 dict(slug="palm-jumeirah", name="Palm Jumeirah", photos=(22, 93, 79, 42),
      desc="Furniture packages from AED 16,000, renovation and holiday-home furnishing for Palm Jumeirah apartments and villas, by Nuwah Interiors.",
      h1="Furnishing and fit-out on Palm Jumeirah.",
      p1="Palm Jumeirah is one of the strongest short-stay addresses in Dubai, and guests paying Palm rates expect the interior to match the view. We furnish apartments along the trunk and villas on the fronds as complete packages, styled and photographed at handover.",
      p2="Many Palm apartments are now well over a decade old. Where the unit needs more than furniture, the same team renovates kitchens, bathrooms, flooring and joinery before the furniture goes in.",
      cards=[("Sea-view apartments", "Premium and Lux tiers suit most Palm apartments: upgraded furniture grade, feature walls and lighting built around the view."),
             ("Older units", "Renovation and furnishing as one project, so a dated apartment is brought up to standard and let without a second contractor."),
             ("Holiday lets", "Household and DTCM add-on included on request, so the unit is ready for inspection and guests.")]),
 dict(slug="emaar-beachfront", title="Emaar Beachfront Furniture Packages | Nuwah Interiors", name="Emaar Beachfront", photos=(33, 92, 71, 10),
      desc="Just received keys at Emaar Beachfront? Complete furniture packages for 1 to 4-bedroom apartments, a 1 bedroom in 20 to 25 days, with clear prices in AED.",
      h1="Furniture packages for Emaar Beachfront.",
      p1="Emaar Beachfront apartments are handed over unfurnished, and most owners want them earning quickly. We deliver the full set, a 1 bedroom in 20 to 25 days from signing: beds, sofas, dining, curtains, lighting, artwork and styling.",
      p2="The towers are new, so most units need furniture and fitted joinery only. TV walls, wardrobes and consoles are built in our own factory and installed with the furniture.",
      cards=[("New handovers", "Book a site visit as soon as you have keys. We measure, confirm the tier and start production."),
             ("Short-term rentals", "Furnished to holiday-home standard, with the household add-on and photos ready for your listing."),
             ("Owner-occupied", "Prefer something more personal? Our design team can adapt a package or design the unit from scratch.")]),
 dict(slug="dubai-hills", title="Dubai Hills Furniture Packages & Fit-Out | Nuwah Interiors", name="Dubai Hills Estate", photos=(27, 94, 72, 20),
      desc="Furnishing and fit-out for Dubai Hills Estate apartments and villas. Complete furniture packages, bespoke joinery and renovation by Nuwah Interiors.",
      h1="Furnishing and fit-out in Dubai Hills Estate.",
      p1="Dubai Hills Estate is a family community of park-side apartments, townhouses and villas, with many owners living in the home themselves or letting long-term. We have furnished units here including at Park Point.",
      p2="For apartments, a package covers every room at a clear package price. For villas and townhouses we usually combine furniture with fitted joinery and selected fit-out works, quoted after a site visit.",
      cards=[("Apartments", "Studio to 3-bedroom packages in three tiers, delivered from 15 days after signing for a studio, longer for larger homes."),
             ("Villas and townhouses", "Wardrobes, TV walls, kitchens and loose furniture designed for the house and built in our own joinery."),
             ("Long-term lets", "Durable, neutral schemes in the Standard tier that photograph well and hold up between tenants.")]),
 dict(slug="downtown-dubai", title="Downtown Dubai Furniture Packages | Nuwah Interiors", name="Downtown Dubai", photos=(13, 56, 68, 14),
      desc="Furniture packages and fit-out for Downtown Dubai apartments, by the team that furnished units at Grande and Address Dubai Mall. Studios from 15 days.",
      h1="Furniture packages for Downtown Dubai.",
      p1="Downtown apartments compete on finish. Whether the unit is for short stays near Burj Khalifa and Dubai Mall or for your own use, the interior has to look the part in photos and in person.",
      p2="We have furnished apartments in Downtown including at <a href=\"/projects/grande-downtown/\">Grande</a> and Address Dubai Mall. Most owners here choose the Premium or Lux tier, with a feature wall and upgraded lighting.",
      cards=[("Premium and Lux tiers", "Higher furniture grade, richer finishes and a statement feature wall built in our factory."),
             ("Short stays", "Styled and photographed at handover, with the household and DTCM add-on available."),
             ("Refresh and renovate", "Painting, flooring, joinery and bathroom updates for units that need more than new furniture.")]),
 dict(slug="business-bay", name="Business Bay", photos=(7, 65, 76, 17),
      desc="Furnish a Business Bay studio from 15 days or a 1 bedroom from 20. Furniture packages from AED 16,000, plus office fit-out, by Nuwah Interiors.",
      h1="Furnishing and fit-out in Business Bay.",
      p1="Business Bay is investor territory: studios and one-bedrooms bought to let, often as holiday homes. A complete package gets a unit furnished, styled and photographed from 15 days after signing for a studio, longer for larger homes, at a fixed package price.",
      p2="We have furnished units here including at Merano Tower, and we also fit out offices: reception areas, meeting rooms, ceilings and joinery.",
      cards=[("Studios and 1-beds", "Standard packages from AED 16,000 for a studio and AED 22,000 for a one-bedroom."),
             ("Batch furnishing", "Several units in one building furnished together for operators and landlords."),
             ("Office fit-out", "Partitions, ceilings, reception and meeting-room joinery, built to drawing.")]),
 dict(slug="jvc", title="JVC Furniture Packages & Fit-Out, Dubai | Nuwah Interiors", name="Jumeirah Village Circle (JVC)", photos=(90, 54, 78, 21),
      desc="Furniture packages for JVC studios and apartments from AED 16,000. Furnished, styled and ready to let, studios from 15 days, with Tamara instalments.",
      h1="Furniture packages for JVC.",
      p1="Jumeirah Village Circle is one of the busiest rental communities in Dubai, with a steady flow of newly handed-over studios and one-bedrooms. For an investor here the numbers matter, so our packages have clear prices and are delivered from 15 days after signing for a studio, longer for larger homes.",
      p2="We have furnished units in JVC including at <a href=\"/projects/belgravia-heights/\">Belgravia Heights</a>. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 with Tamara.",
      cards=[("Investor units", "The Standard tier covers every room with a complete, durable set at the lowest price."),
             ("Upgrades", "Move up to Premium for a feature wall and higher furniture grade when the building supports a higher rent."),
             ("Holiday lets", "Add the household and DTCM items and the unit is ready for inspection and listing.")]),
]

def crumbs(name, path):
    import json
    return '<script type="application/ld+json">%s</script>\n' % json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://nuwahinteriors.ae/"},
        {"@type": "ListItem", "position": 2, "name": "Areas", "item": "https://nuwahinteriors.ae/areas/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": "https://nuwahinteriors.ae" + path}]}, separators=(",", ":"))

for a in AREAS:
    path = "/areas/%s/" % a["slug"]
    short = a["name"].split(" (")[0]
    others = " · ".join('<a href="/areas/%s/">%s</a>' % (o["slug"], o["name"].split(" (")[0]) for o in AREAS if o is not a)
    page(path, a.get("title") or "%s Furniture Packages & Fit-Out | Nuwah Interiors" % short, a["desc"],
"""<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow"><a href="/areas/" style="text-decoration:none">Areas</a> · """ + short + """</p>
      <h1 style="margin-bottom:18px">""" + a["h1"] + """</h1>
      <p class="lede">""" + a["p1"] + """</p>
      <p class="lede">""" + a["p2"] + """</p>
      <div class="hero-actions"><a class="btn" href="/enquire/">Start an enquiry</a><a class="btn btn-ghost" href="/packages/">See the packages</a></div>
    </div>
    <div class="img"><img src="/assets/web/work-%02d-800.webp" alt="Living room furnished by Nuwah Interiors" /></div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2""" % a["photos"][0] + HID + """>What we do in """ + short + """</h2>
    <div class="grid-3">
""" + "\n".join('      <div class="card"><h3>%s</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">%s</p></div>' % c for c in a["cards"]) + """
    </div>
  </div>
</section>

<section class="section" style="background:var(--sand)">
  <div class="wrap">
    <p class="eyebrow">Package prices</p>
    <h2 style="margin-bottom:24px">Clear prices in AED.</h2>
    """ + PRICES + """
    <p style="margin-top:24px"><a class="btn" href="/book/">Furnish now, pay later</a> &nbsp; <a class="btn btn-ghost" href="/fit-out/">Need fit-out too?</a></p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Recent work by Nuwah</p>
    <div class="gallery">
      """ + photo(a["photos"][1], "Bedroom furnished by Nuwah Interiors") + photo(a["photos"][2], "Dining area and kitchen furnished by Nuwah Interiors") + photo(a["photos"][3], "Living room furnished by Nuwah Interiors") + """
    </div>
    <p class="hint" style="margin-top:18px">Photos are from our delivered units across Dubai. <a href="/portfolio/" style="color:var(--olive);font-weight:600">See the full portfolio</a></p>
    <p class="hint">Other areas: """ + others + """</p>
  </div>
</section>

""" + cta("Have a unit in %s?" % short, "Tell us the unit type and building. We'll come back with a tier recommendation and a site visit."), crumbs(short, path))

page("/areas/", "Areas We Cover in Dubai | Nuwah Interiors",
     "Nuwah Interiors furnishes and fits out homes across Dubai, including Palm Jumeirah, Emaar Beachfront, Dubai Hills, Downtown, Business Bay and JVC.",
"""<section class="section">
  <div class="wrap">
    <p class="eyebrow">Areas</p>
    <h1 style="margin-bottom:18px">We work across Dubai.</h1>
    <p class="lede" style="margin-bottom:36px">Furniture packages, fit-out and holiday-home furnishing in every Dubai community. These are the areas we are asked about most.</p>
    <h2""" + HID + """>Areas</h2>
    <div class="grid-3">
""" + "\n".join('      <a class="card" href="/areas/%s/" style="text-decoration:none"><h3>%s</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">%s</p></a>' % (a["slug"], a["name"], a["cards"][0][1]) for a in AREAS) + """
    </div>
    <p class="hint" style="margin-top:28px">Somewhere else in Dubai? We cover it. Recent projects also include Dubai South, Arjan, Polo Residence, Serenity Lakes and Deira.</p>
  </div>
</section>

""" + cta("Your space. Our next project.", "Tell us the unit type and location. We'll come back with scope and a site visit."))

# ───────────────────────── 5b. project pages (case studies) ─────────────────────────
# Photos: NUWAH PORTFOLIO.pdf (named projects). Rules: interiors only, building names are fine,
# never a client's name, a unit number or a single villa. Only state what the documents or photos show.
PROJECTS = [
 dict(slug="the-edge", name="Edge by Select Group", place="Edge by Select Group, Business Bay", kind="Furnished one-bedroom apartment", shape="port",
      title="Edge by Select Group, Business Bay | Nuwah Interiors",
      desc="Inside a one-bedroom at Edge by Select Group, Business Bay, furnished by Nuwah Interiors: backlit TV wall, stone-look tables and fluted bedroom wall.",
      h1="Soft light and warm stone at The Edge.",
      p=["Handed over in December 2026, this one-bedroom apartment is built around a curved TV wall with a warm light behind it. A floating oak-tone unit runs beneath, and an alabaster-style ring pendant hangs over the seating area.",
         "A cream sofa with rust and forest green cushions faces two round travertine-look tables on a pale rug. Rust dining chairs around a black table pick up the terracotta of the kitchen. In the bedroom, a fluted wall with wood panels and hanging globe lights frames an upholstered bed, opposite a floating desk."],
      rooms="Living and dining, bedroom",
      quote=dict(who="Mehdi B.", role="Owner of this apartment", link=MEHDI_REVIEW, text=[
          "Halla did an absolutely fantastic job furnishing my one-bedroom apartment in The Edge Tower in Business Bay.",
          "From the very first conversation, communication was clear, friendly and professional. As an owner based abroad, that made a huge difference. I always knew I was in good hands.",
          "The renders were beautiful, and I'm delighted to say the real result matches them and is even better. The furniture, colours and finishing touches come together into a warm, elegant home that feels ready to enjoy from day one.",
          "Halla was always available, listened carefully and was happy to make changes and accommodate our requests, never making anything feel like too much trouble.",
          "And all of this was delivered in record time!",
          "I couldn't be happier with the outcome. Thank you Halla, I highly recommend you to anyone looking to furnish their home in Dubai."]),
      pics=[("living-dining", "Living and dining", "Living and dining room with cream sofa, rust dining chairs and backlit TV wall"),
            ("tv-wall", "TV wall", "Curved backlit TV wall with floating oak-tone unit and ring pendant light"),
            ("sofa-wall", "Living", "Cream sofa with rust and green cushions under a large abstract painting, with two round travertine-look tables"),
            ("dining-kitchen", "Dining", "Round black dining table with four rust chairs, set for four"),
            ("living", "Living", "Two round travertine-look coffee tables in front of the backlit TV wall"),
            ("tv-wall-front", "TV wall", "Curved TV panel outlined in warm light above a floating oak-tone unit"),
            ("dining-view", "Living and dining", "View from the set dining table with white lilies to the cream sofa and balcony doors"),
            ("bedroom", "Bedroom", "Bedroom with fluted wall, wood panels, upholstered bed and hanging globe lights"),
            ("bedside", "Bedroom", "Hanging globe light on a wood panel beside the upholstered headboard and fluted wall"),
            ("desk-wall", "Bedroom", "Long floating desk with a chair under a wall-mounted TV on a fluted wall")],
      more=("/areas/business-bay/", "Furnishing in Business Bay")),
 dict(slug="belgravia-heights", name="Belgravia Heights", place="Belgravia Heights, JVC", kind="Furnished apartment", shape="land",
      title="Belgravia Heights, JVC Apartment | Nuwah Interiors",
      desc="Inside a furnished apartment at Belgravia Heights in JVC, Dubai: black feature wall, open living and dining, and a calm white bedroom by Nuwah Interiors.",
      h1="Black and white at Belgravia Heights.",
      p=["One dark wall sets the tone for this apartment in Jumeirah Village Circle. It carries a large textured artwork, with a black dining table and chairs set in front of it.",
         "Everything else stays light: a cream sofa, a stone-look coffee table, a pale rug and full-length curtains. The bedroom keeps the same palette, with slim black wall lights and floating bedside shelves."],
      rooms="Living and dining, kitchen, bedroom",
      pics=[("living-dining", "Living and dining", "Living and dining room with black feature wall, large artwork and cream sofa"),
            ("open-plan", "Living and kitchen", "Cream sofa in front of the black wall, with the open kitchen behind"),
            ("bedroom", "Bedroom", "White bedroom with slim black wall lights and striped cushions")],
      more=("/areas/jvc/", "Furnishing in JVC")),
 dict(slug="grande-downtown", name="Grande, Downtown", place="Grande, Downtown Dubai", kind="Furnished apartment", shape="land",
      title="Grande, Downtown Dubai Apartment | Nuwah Interiors",
      desc="Inside a furnished apartment at Grande in Downtown Dubai: slatted TV wall, wood-panelled bedroom and marble-look vanity shelf by Nuwah Interiors.",
      h1="Warm neutrals at Grande, Downtown.",
      p=["This Downtown apartment is built on texture more than colour. The bedroom pairs an upholstered bed and panelled headboard wall with a wood-panelled wall opposite, where a floating marble-look shelf and tall mirror make a dressing area.",
         "In the living area, a slatted wall frames the television above a floating unit. A round dining table sits between it and the kitchen."],
      rooms="Bedroom with dressing area, living, dining",
      pics=[("bedroom", "Bedroom", "Bedroom with upholstered bed, panelled wall and sculptural pendant light"),
            ("tv-wall", "Living and dining", "Slatted TV wall with floating unit, dining table and kitchen beyond"),
            ("dressing-area", "Dressing area", "Wood-panelled bedroom wall with floating shelf, tall mirror and wall light")],
      more=("/areas/downtown-dubai/", "Furnishing in Downtown")),
 dict(slug="lawnz-by-danube", name="Lawnz by Danube", place="Lawnz by Danube", kind="Furnished two-bedroom apartment", shape="port",
      title="2-Bedroom at Lawnz by Danube, Dubai | Nuwah Interiors",
      desc="A furnished two-bedroom at Lawnz by Danube, Dubai: a teal and terracotta living room, a sage green bedroom and a blush bedroom by Nuwah Interiors.",
      h1="Colour, room by room, at Lawnz by Danube.",
      p=["Not every apartment has to be beige. The living room of this two-bedroom at Lawnz by Danube is led by a teal corner sofa with terracotta cushions and throws, next to a round dining table for four.",
         "The two bedrooms each have their own accent. One is sage and olive green with a framed landscape over the bed. The other has a blush pink armchair, an arched mirror and globe wall lights. Brass-toned chandeliers tie the rooms together."],
      rooms="Living and dining, two bedrooms",
      pics=[("living-dining", "Living and dining", "Living and dining room with teal corner sofa, round table and brass-toned chandelier"),
            ("teal-sofa", "Living", "Teal corner sofa with terracotta throw facing a floating TV unit"),
            ("dining", "Dining", "Round dining table set for four with tulips and gold cutlery"),
            ("green-bedroom", "Green bedroom", "Bedroom with sage green wall, olive throw and framed landscape"),
            ("green-bedroom-wardrobe", "Green bedroom", "Green bedroom seen from the side, with white fitted wardrobe"),
            ("blush-bedroom", "Blush bedroom", "Bedroom with arched mirror, long floating console and patterned cushions")],
      more=("/packages/#b2", "2-bedroom packages")),
 dict(slug="azizi-fawad", name="Azizi Fawad", place="Azizi Fawad", kind="Furnished apartment", shape="land",
      title="Azizi Fawad Apartment, Dubai | Nuwah Interiors",
      desc="Inside a furnished apartment at Azizi Fawad, Dubai: a tall oak-tone bookcase, floating TV unit and clear dining set by Nuwah Interiors.",
      h1="Oak tones and open space at Azizi Fawad.",
      p=["A tall open bookcase in a warm oak tone is the centrepiece of this living and dining room. It gives the space storage and display without closing it in.",
         "The same wood tone returns in the floating TV unit, lit from below. A glass dining table, clear chairs and a clear coffee table keep the room feeling open, with a soft grey sofa and linen-look curtains around them."],
      rooms="Living and dining",
      pics=[("living", "Living", "Living room with floating oak-tone TV unit, grey sofa and sheer curtains"),
            ("living-dining", "Living and dining", "Living and dining room with tall oak-tone bookcase and clear chairs"),
            ("bookcase", "Bookcase", "Open oak-tone bookcase styled with vases, books and ornaments")],
      more=("/packages/", "Furniture packages")),
 dict(slug="onyx", name="Onyx", place="Onyx", kind="Furnished apartment", shape="port",
      title="Onyx Apartment, Dubai | Nuwah Interiors",
      desc="Inside a furnished apartment at Onyx, Dubai: dark wood TV wall with a light strip, a sculptural coffee table and a taupe bedroom by Nuwah Interiors.",
      h1="An evening mood at Onyx.",
      p=["Lighting does much of the work in this apartment. A dark wood TV wall is edged with a warm light strip, and black track-style pendants run across the ceiling.",
         "Below, the furniture is soft and rounded: a white pebble-shaped coffee table, a round dining table with curved chairs and a low taupe sofa. The bedroom continues in taupe, with an upholstered bed and patterned cushions."],
      rooms="Living and dining, bedroom",
      pics=[("living-dining", "Living and dining", "Round dining table and pebble-shaped coffee table in front of a lit dark wood TV wall"),
            ("tv-wall", "Living", "Dark wood TV wall edged with a warm light strip"),
            ("bedroom", "Bedroom", "Taupe bedroom with upholstered bed, artwork and black pendant light"),
            ("living", "Living", "Long view of the living room with taupe sofa and slatted wall panel")],
      more=("/packages/", "Furniture packages")),
 dict(slug="al-reeman", name="Al Reeman", place="Al Reeman, Al Shamkha, Abu Dhabi", kind="Furnished one-bedroom home", shape="port",
      title="Al Reeman, Al Shamkha, Abu Dhabi | Nuwah Interiors",
      desc="Inside a one-bedroom home at Al Reeman, Al Shamkha, Abu Dhabi by Nuwah Interiors: deep corner sofa, crystal pendant light and a softly lit bedroom wall.",
      h1="Warm neutrals and crystal light at Al Reeman.",
      p=["A tiered crystal pendant sets the mood in this one-bedroom home in Abu Dhabi. Below it, a deep beige corner sofa wraps around two round marble-look tables on black fluted bases.",
         "The palette stays warm and quiet, with black used in small touches: the picture frames, the leaves on the dining table and a cushion or two. The bedroom follows the same idea, with a panelled wall, a strip of warm light and cream bedding."],
      rooms="Living and dining, bedroom",
      pics=[("living-dining", "Living and dining", "Round dining table set for dinner, open to a living room with corner sofa and crystal pendant light"),
            ("sofa", "Living", "Beige corner sofa under two framed relief artworks, with round marble-look coffee tables"),
            ("bedroom", "Bedroom", "Bed with cream cushions under a panelled wall with a warm light strip and black reading lights"),
            ("wardrobe", "Bedroom", "Bedroom with a beige sliding-door wardrobe and a black textured throw")],
      more=("/packages/", "Furniture packages")),
 dict(slug="deira-office", name="Office, Deira", place="Deira", kind="Office, 6,000 sq ft", shape="port",
      title="6,000 sq ft Office in Deira, Dubai | Nuwah Interiors",
      desc="A 6,000 sq ft office in Deira, Dubai by Nuwah Interiors: reception, open workspace, glass-fronted private offices and a games area.",
      h1="A 6,000 sq ft office in Deira.",
      p=["Visitors arrive at a white reception desk under a cluster of pendant lights, with a round seat built around an indoor tree. Behind it, open-plan desks run beneath an exposed ceiling painted black.",
         "Private offices sit behind glass, which keeps them bright and open to the room. Blue and orange stools on a green carpet and a pool table give the team somewhere to take a break."],
      rooms="Reception, open workspace, breakout and games areas",
      pics=[("reception", "Reception", "Office reception with white desk, cluster of pendant lights and indoor tree"),
            ("breakout", "Breakout area", "Blue and orange stools on green carpet beside a round seat with an indoor tree"),
            ("games-area", "Games area", "Pool table in front of glass-fronted offices with warm ceiling lighting")],
      more=("/fit-out/", "Fit-out services")),
]

ROOMS = {   # room-by-room text for each project page: only what the photos show, plus a link to what fits the project
    "the-edge": ([("Living and dining", "The TV wall is the first thing you see. Its curved panel is outlined by a warm light, with the television mounted flat and a long floating unit below, so the floor stays clear. Opposite, the cream sofa sits under a large abstract painting, with a tall green plant by the balcony doors."),
        ("Dining corner", "A round black table seats four between the kitchen and the living area. A round top suits a spot like this because people can pass on every side. The rust chairs link the dark blue kitchen fronts and terracotta tiles to the cushions on the sofa."),
        ("Bedroom", "The fluted wall runs up to the ceiling behind the bed and is lit along its edge. Slim wood panels on both sides carry the globe lights, which leaves the bedside tables free. On the opposite wall, one long floating shelf works as a desk and sits under the television.")],
        'This is a one-bedroom home. See <a href="/packages/#b1">what a 1-bedroom package includes</a>, or read <a href="/guides/cost-to-furnish-1-bedroom-dubai/">what it costs to furnish a 1-bedroom in Dubai</a>.'),
    "belgravia-heights": ([("Living and dining", "The black wall marks the dining area without a partition. The table and chairs are black too, so they sit back against it and the white artwork stands out. The three-seat sofa has its back to the table, which splits one open room into two clear zones."),
        ("Around the kitchen", "The kitchen opens straight onto the living area, so the furniture is kept low and plain. A block coffee table in a pale stone look and a ribbed rug add texture, while the sofa, curtains and walls stay within a few shades of white."),
        ("Bedroom", "The bed is upholstered in the same light tone as the walls. Two tall, slim wall lights and black floating shelves replace table lamps and bedside tables, which keeps the floor open. Sheer curtains soften the daylight, with heavier curtains beside them.")],
        'A strict two-colour scheme like this works well in a rental: it is easy to match when a piece needs replacing. See <a href="/packages/">our furniture packages and prices</a>.'),
    "grande-downtown": ([("Living and dining", "The slatted wall runs from floor to ceiling behind the television, with slats at uneven spacing so it reads as a feature and not as plain panelling. A white floating unit sits below. The dining table is round, with a sculpted base and four curved chairs, just in front of the kitchen."),
        ("Bedroom", "Large upholstered panels cover the wall behind the bed, with a low strip of light behind the headboard. The bedding stays white, and the texture comes from a patterned throw and ribbed cushions in brown and beige. A single curved pendant hangs over the room."),
        ("Dressing area", "The wall facing the bed is panelled in wood. A floating shelf with a marble-look top holds a tall black-framed mirror and a globe wall light, with a small round stool beneath. It gives the bedroom a place to get ready without adding another cabinet.")],
        'Feature walls and floating units like these can be made to measure. See <a href="/joinery/">our joinery factory</a>, or compare <a href="/packages/">the three package levels</a>.'),
    "lawnz-by-danube": ([("Living and dining", "The corner sofa fills the window side of the room and leaves the middle open for an oval coffee table. Rust and stone cushions break up the teal. The television wall is painted a soft yellow, with a slim floating unit under the screen. Four rounded chairs sit around the dining table, below a framed relief artwork."),
        ("Green bedroom", "One wall is painted a pale sage, and the cushions and olive throw follow it. The bed has a soft blush headboard with a round black side table and a small lamp on each side. White fitted wardrobes with dark frames run along the next wall."),
        ("Blush bedroom", "A long floating console stands in for a dressing table, under an arched mirror with two globe lights beside it. The pink armchair is the accent. Black and white patterned cushions and a textured throw keep the room from looking too sweet.")],
        'This is a two-bedroom home. Each room has its own colour, while the lights and wood tones repeat. See <a href="/packages/#b2">what a 2-bedroom package includes</a>.'),
    "azizi-fawad": ([("Living area", "The television stands on a two-part unit in oak tone, with a strip of warm light between the parts. A large white floor lamp stands beside it. The grey corner sofa faces the screen, with cushions in cream and dark blue and a soft beige throw."),
        ("Dining area", "The dining set is almost invisible: a glass top and clear chairs. In a room that has to hold both a sofa and a table, that keeps the view open across to the balcony, and the pale rug and floor stay visible underneath."),
        ("Bookcase", "The shelves are uneven on purpose, with wide and narrow openings on each level. It leaves room for tall vases as well as rows of books. The back is finished in the same oak tone, so it looks complete even where a shelf is left empty.")],
        'Bookcases and TV units can be made to fit the wall they stand on. See <a href="/joinery/">what our joinery factory makes</a>, or look at <a href="/packages/">our furniture packages</a>.'),
    "onyx": ([("Living area", "The dark wood panel behind the television reaches the ceiling, and the light strip runs the full height of its edge. A floating unit in the same wood sits below the screen. Across from it, a long low sofa with an extra seat at the end faces the pebble-shaped table."),
        ("Dining area", "A round white table on a thick base stands by the window, set for four with woven place mats. The chairs have curved backs and light upholstery. Its own ceiling light, the same design as the one over the sofa, marks the dining area as a separate place."),
        ("Bedroom", "Walls, headboard and curtains are all close to the same taupe, so the room feels calm. The interest is in the details: patterned cushions, a fringed throw, a framed artwork above the bed and black bedside tables with one light drawer front.")],
        'Lighting makes the biggest difference in the evening, so plan it with the furniture and not afterwards. See <a href="/packages/">what each package includes</a>.'),
    "al-reeman": ([("Living area", "The corner sofa follows two walls and leaves the middle of the room open. Two relief artworks in black frames hang above it in the same beige, so the wall has texture without a strong colour. The pendant has two crystal rings with fine strands hanging from the smaller one."),
        ("Dining area", "A round white table sits just outside the living area, with light upholstered chairs on dark legs. One tall vase with dark leaves is the only centrepiece it needs. The table and the sofa share the same colours, so the two areas read as one room."),
        ("Bedroom", "Tall panels cover the wall behind the bed, with a line of warm light where they meet the lower wall. Small black reading lights are fixed on each side, which leaves the bedside table clear. The sliding wardrobe is finished close to the wall colour, so it does not stand out.")],
        'This is a one-bedroom home. See <a href="/packages/#b1">what a 1-bedroom package includes</a>, or <a href="/joinery/">what our joinery factory makes</a>, from sliding wardrobes to wall panels.'),
    "deira-office": ([("Reception", "The desk is plain white, so the wood-slat wall and the cluster of tube-shaped lights above it do the work. Visitors can wait on the round seat around the tree. It has no back or front, so it can be used from every side of the room."),
        ("Workspace", "The desks are open plan, next to the reception and in view of it. The ceiling is left exposed and painted black, which plays down the pipes and ducts and makes the lights stand out. Wood-look flooring runs through the whole space and ties the areas together."),
        ("Breakout and games", "A curved patch of green carpet marks the breakout area without a wall. Further in, a pool table stands beside glass-fronted rooms and leather-look sofas. The ceiling there is lower and finished, with warm light hidden in its edges.")],
        'Planning an office? See <a href="/fit-out/">what our fit-out service covers</a>, from partitions and ceilings to reception joinery, or <a href="/areas/business-bay/">our work in Business Bay</a>.'),
}

def case_img(p, i, lazy=True):
    from PIL import Image
    f = "/assets/web/case-%s-%s" % (p["slug"], p["pics"][i][0])
    w, h = Image.open(os.path.join(root, f.strip("/").replace("/", os.sep) + ".webp")).size
    small = os.path.exists(os.path.join(root, f.strip("/").replace("/", os.sep) + "-800.webp"))
    srcset = ' srcset="%s-800.webp 800w, %s.webp %dw" sizes="(max-width: 820px) 92vw, 560px"' % (f, f, w) if small else ""
    return '<img src="%s.webp"%s width="%d" height="%d" alt="%s"%s />' % (f, srcset, w, h, html.escape(p["pics"][i][2], quote=True), ' loading="lazy"' if lazy else ' fetchpriority="high"')

def case_quote(p):
    """The owner's Google review in full, shown only with the owner's consent."""
    q = p.get("quote")
    if not q: return ""
    return """<section class="section-tight">
  <div class="wrap" style="max-width:860px">
    <p class="eyebrow">In the owner's words</p>
    <figure class="quote" style="gap:22px">
      <blockquote>""" + "".join('<p style="margin:0 0 .7em">%s%s%s</p>' % ("“" if i == 0 else "", t, "”" if i == len(q["text"]) - 1 else "") for i, t in enumerate(q["text"])) + """</blockquote>
      <figcaption style="font-size:15px"><b style="color:var(--ink)">%s</b> · %s · Five stars on Google · <a href="%s" target="_blank" rel="noopener" style="color:var(--olive);font-weight:600">Read it on Google</a></figcaption>
    </figure>
  </div>
</section>

""" % (q["who"], q["role"], q["link"])

def case_card(p, lazy=True):
    return '<a class="case-card" href="/projects/%s/"><figure>%s</figure><h3>%s</h3><p>%s</p></a>' % (p["slug"], case_img(p, 0, lazy), p["name"], p["kind"])

def case_crumbs(items):
    import json
    return '<script type="application/ld+json">%s</script>\n' % json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n + 1, "name": name, "item": "https://nuwahinteriors.ae" + path} for n, (name, path) in enumerate(items)]}, separators=(",", ":"))

for n, p in enumerate(PROJECTS):
    path = "/projects/%s/" % p["slug"]
    others = [PROJECTS[(n + k) % len(PROJECTS)] for k in (1, 2, 3)]
    page(path, p["title"], p["desc"], """<section class="section case-top">
  <div class="wrap split">
    <div>
      <p class="eyebrow"><a href="/projects/" style="text-decoration:none">Projects</a> · """ + p["name"] + """</p>
      <h1 style="margin-bottom:22px">""" + p["h1"] + """</h1>
""" + "\n".join('      <p class="lede">%s</p>' % x for x in p["p"]) + """
      <dl class="case-facts">
        <div><dt>Location</dt><dd>""" + p["place"] + """</dd></div>
        <div><dt>Project</dt><dd>""" + p["kind"] + """</dd></div>
        <div><dt>Shown here</dt><dd>""" + p["rooms"] + """</dd></div>
      </dl>
    </div>
    <figure class="case-lead">""" + case_img(p, 0, lazy=False) + """</figure>
  </div>
</section>

""" + case_quote(p) + """<section class="section-tight" style="background:var(--sand)">
  <div class="wrap">
    <h2 style="margin-bottom:28px">A closer look.</h2>
    <div class="case-grid """ + p["shape"] + """">
""" + "\n".join('      <figure>%s<figcaption>%s</figcaption></figure>' % (case_img(p, i), p["pics"][i][1]) for i in range(1, len(p["pics"]))) + """
    </div>
    <p style="margin:32px 0 0"><a class="btn btn-ghost" href=\"""" + p["more"][0] + """\">""" + p["more"][1] + """</a></p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <h2 style="margin-bottom:28px">Room by room.</h2>
    <div class="grid-3" style="gap:28px 40px">
""" + "\n".join('      <div><h3 style="margin-bottom:10px">%s</h3><p style="color:var(--ink-soft);margin:0">%s</p></div>' % r for r in ROOMS[p["slug"]][0]) + """
    </div>
    <p class="hint" style="margin:32px 0 0;font-size:15px">""" + ROOMS[p["slug"]][1] + """</p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <p class="eyebrow">More projects</p>
    <div class="case-cards">
      """ + "\n      ".join(case_card(o) for o in others) + """
    </div>
  </div>
</section>

""" + cta("Have a space like this?", "Tell us the unit type and location. We'll come back with scope and a site visit."),
        case_crumbs([("Home", "/"), ("Projects", "/projects/"), (p["name"], path)]))

page("/projects/", "Interior Design Projects in Dubai | Nuwah Interiors",
     "Seven homes and one office by Nuwah Interiors in Dubai and Abu Dhabi, room by room, from Grande in Downtown to a 6,000 sq ft office in Deira.",
"""<section class="section">
  <div class="wrap">
    <p class="eyebrow">Projects</p>
    <h1 style="margin-bottom:18px">A closer look at our work.</h1>
    <p class="lede" style="margin-bottom:36px">Seven homes and one office, room by room. Every photo is from a project we delivered, and we share a client's name only when they agree, never a unit number.</p>
    <h2""" + HID + """>Projects</h2>
    <div class="case-cards">
      """ + "\n      ".join(case_card(p, n > 0) for n, p in enumerate(PROJECTS)) + """
    </div>
    <p style="margin:36px 0 0"><a class="btn btn-ghost" href="/portfolio/">See the full portfolio</a></p>
  </div>
</section>

""" + cta("Your space. Our next project.", "Tell us the unit type and location. We'll come back with scope and a site visit."),
     case_crumbs([("Home", "/"), ("Projects", "/projects/")]))

# ───────────────────────── 5c. cost guide: 1 bedroom ─────────────────────────
# Package prices and the furniture list follow the 1BHK package PDF (Dec 2026).
# IKEA prices were read on ikea.com/ae on GUIDE_CHECKED: re-check them when updating, then change both dates.
GUIDE = "/guides/cost-to-furnish-1-bedroom-dubai/"
GUIDE_DATE, GUIDE_CHECKED = "2026-12-26", "26 December 2026"
B1 = {"Standard": 22000, "Premium": 26000, "Lux": 48000}
B1_EXTRAS = [("Small appliances", 3200, "Smart TV, microwave, kettle, toaster, espresso machine, vacuum cleaner, iron and hair dryer"),
             ("Big appliances", 7000, "Fridge, washing machine, dishwasher and gas cooker"),
             ("Household and DTCM items", 2800, "Pots and pans, duvet and protectors, safe box, first-aid kit, luggage rack, ironing board, drying rack, cleaning kit and more")]
BASKET = [  # item, lower price, its product, higher price, its product
    ("3-seat sofa", 995, "Saltmyran", 3495, "Äpplaryd"),
    ("Armchair", 245, "Poäng", 995, "Stockholm 2025"),
    ("Coffee table", 249, "Holmerud", 799, "Tonstad"),
    ("Side table", 129, "Burvik", 295, "Äsperöd"),
    ("Dining table and 6 chairs", 1185, "Vihals", 3165, "Tonstad / Krylbo"),
    ("TV bench", 395, "Kallax", 1295, "Tonstad"),
    ("Double bed, 160 cm", 695, "Slattum", 1995, "Malm ottoman"),
    ("Mattress, 160 cm", 895, "Vesteröy", 1795, "Vågstranda"),
    ("Chest of drawers and mirror", 549 + 145, "Lillberget, Lindbyn", 1195 + 345, "Rådmansö, Hovet"),
    ("2 bedside lamps", 2 * 49, "Storsegel", 2 * 179, "Dejsa"),
    ("2 large rugs", 2 * 399, "Växelfel", 2 * 1199, "Vollerslev"),
    ("Blackout and sheer curtains, 3 pairs of each", 3 * (149 + 119), "Majgull, Hällebräcka", 3 * (349 + 119), "Lönnstävmal, Hällebräcka"),
    ("2 pendant lights", 2 * 99, "Sjömakt", 2 * 299, "Skymningen"),
]
low, high = sum(b[1] for b in BASKET), sum(b[3] for b in BASKET)
about = lambda n: aed(int(round(n, -2)))
extras = sum(x[1] for x in B1_EXTRAS)

vis, ld = faq([
    ("How much does it cost to furnish a 1-bedroom apartment in Dubai?", "With a Nuwah package, from %s for the furniture, curtains, rugs, lighting and styling, or from %s with every appliance and household item added. Buying the main pieces yourself at IKEA comes to about %s to %s before delivery, assembly, artwork and appliances, at prices checked on %s." % (aed(B1["Standard"]), aed(B1["Standard"] + extras), about(low), about(high), GUIDE_CHECKED)),
    ("Is the TV included?", "The TV wall is included in every tier. The TV itself comes with the small appliances add-on, at %s for a 1-bedroom." % aed(B1_EXTRAS[0][1])),
    ("How long does it take?", "From signing, a studio takes 15 days, a 1 bedroom 20 to 25 days and a 2 bedroom 25 to 30 days. For 3 and 4 bedroom homes the date is agreed at the site visit."),
    ("Can I pay in instalments?", "Yes. You can pay for a 1-bedroom package online in one go or split it in 2, 3 or 4 payments with Tamara, with no interest and no late fees. In 4 payments, Standard is %s each time." % aed(B1["Standard"] // 4)),
    ("Is VAT included?", "Yes. All our package prices include 5% VAT. Package prices are fixed. If your unit is unusually large or you want extra pieces, we prepare a custom quote."),
    ("What if my apartment has a study or a maid's room?", "Tell us when you enquire. The 1-bedroom package covers the living and dining area and one bedroom, so an extra room is quoted separately."),
])

def guide_article():
    import json
    return '<script type="application/ld+json">%s</script>\n' % json.dumps({"@context": "https://schema.org", "@type": "Article",
        "headline": "What it costs to furnish a 1-bedroom in Dubai", "datePublished": GUIDE_DATE, "dateModified": GUIDE_DATE,
        "image": "https://nuwahinteriors.ae/assets/web/work-66.webp", "mainEntityOfPage": "https://nuwahinteriors.ae" + GUIDE,
        "author": {"@type": "Organization", "name": "Nuwah Interiors", "url": "https://nuwahinteriors.ae/"},
        "publisher": {"@id": "https://nuwahinteriors.ae/#business"}}, separators=(",", ":"))

page(GUIDE, "Cost to Furnish a 1-Bedroom in Dubai | Nuwah Interiors",
     "What it costs to furnish a 1-bedroom in Dubai: package prices from %s, a priced shopping list for doing it yourself, and the extras to budget for." % aed(B1["Standard"]).replace("\u00a0", " "),
"""<section class="section case-top">
  <div class="wrap split">
    <div>
      <h1 style="margin-bottom:22px">What it costs to furnish a <span class="nb">1-bedroom</span> in Dubai.</h1>
      <p class="lede">Our complete 1-bedroom packages cost <strong>""" + aed(B1["Standard"]) + " to " + aed(B1["Lux"]) + """</strong>, including VAT, delivery and installation. With all appliances and household items, the total starts at """ + aed(B1["Standard"] + extras) + """.</p>
      <p class="lede">You can spend less by shopping yourself. We priced that too, so you can compare the two.</p>
      <div class="hero-actions"><a class="btn" href="/enquire/?unit=b1">Get a price for your unit</a><a class="btn btn-ghost" href="/packages/#b1">See the 1-bedroom packages</a></div>
      <p class="hint" style="margin:22px 0 0">Prices checked """ + GUIDE_CHECKED + """.</p>
    </div>
    <div class="img"><img src="/assets/web/work-66-800.webp" alt="Open living and dining area with a round table, cream sofa and green cushions, furnished by Nuwah Interiors" /></div>
  </div>
</section>

<section class="section-tight" style="background:var(--sand)">
  <div class="wrap">
    <h2 style="margin-bottom:14px">Three levels, one furniture list.</h2>
    <p class="lede" style="margin-bottom:28px">Every tier has the same pieces. You pay more for better materials and more joinery.</p>
    <div><table class="ptable gtiers">
      <thead><tr><td></td><th scope="col">Standard</th><th scope="col">Premium</th><th scope="col">Lux</th></tr></thead>
      <tbody>
        <tr class="gprice"><th scope="row">Price</th>""" + "".join("<td>%s</td>" % aed(v) for v in B1.values()) + """</tr>
        <tr><th scope="row">In 4 payments</th>""" + "".join("<td>4 × %s</td>" % aed(v // 4) for v in B1.values()) + """</tr>
        <tr><th scope="row">Furniture</th><td>Standard grade</td><td>Premium grade</td><td>Top grade</td></tr>
        <tr><th scope="row">Table tops</th><td>Wood or ceramic</td><td>High-end ceramic or wood veneer</td><td>Marble and ceramic</td></tr>
        <tr><th scope="row">Living room wall</th><td>Joinery with LED lighting</td><td>Joinery with LED lighting</td><td>Joinery with LED lighting</td></tr>
        <tr><th scope="row">Behind the bed</th><td>Artwork</td><td>PVC panelling</td><td>Wood veneer panelling</td></tr>
        <tr><th scope="row">Bedroom console</th><td>Ready-made</td><td>Designed for the room</td><td>Designed for the room, wood veneer</td></tr>
      </tbody>
    </table></div>
    <p class="ghint">Premium is """ + aed(B1["Premium"] - B1["Standard"]) + """ more than Standard and changes the furniture grade, the bed wall and the console. For most 1-bedrooms, that is the upgrade to look at first. Package prices are fixed. If your unit is unusually large or you want extra pieces, we prepare a custom quote.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="margin-bottom:28px">What you get for that price.</h2>
    <div class="grid-3">
      <div class="card"><h3>Living and dining</h3><ul><li>3-seater sofa and accent chair</li><li>Coffee table and end table</li><li>Dining table with 6 chairs</li><li>Chandelier and carpet</li><li>Sheer and blackout curtains</li><li>Cushions and decoration</li></ul></div>
      <div class="card"><h3>Bedroom</h3><ul><li>Double bed</li><li>Pillow-top spring mattress</li><li>Console with mirror</li><li>2 side lamps, chandelier and carpet</li><li>Sheer and blackout curtains</li><li>Cushions and decoration</li></ul></div>
      <div class="card"><h3>Not included</h3><ul><li>TV and kitchen appliances</li><li>Bed linen</li><li>Kitchenware and household items</li><li>Wardrobes, if your unit has none</li><li>Painting, flooring and other fit-out works</li></ul></div>
    </div>
  </div>
</section>

<section class="section-tight" style="background:var(--olive-tint)">
  <div class="wrap">
    <h2 style="margin-bottom:14px">The full move-in cost.</h2>
    <p class="lede" style="margin-bottom:28px">An empty unit needs more than furniture. These are our add-on prices for a 1-bedroom. Take only what you need.</p>
    <table class="ptable gsum">
      <tbody>
        <tr><th scope="row">Standard package<small>All the furniture above, delivered and installed</small></th><td>""" + aed(B1["Standard"]) + """</td></tr>
""" + "\n".join('        <tr><th scope="row">%s<small>%s</small></th><td>%s</td></tr>' % (n, d, aed(v)) for n, v, d in B1_EXTRAS) + """
      </tbody>
      <tfoot><tr><th scope="row">Ready to move in</th><td>""" + aed(B1["Standard"] + extras) + """</td></tr></tfoot>
    </table>
    <p class="ghint">The same extras bring Premium to """ + aed(B1["Premium"] + extras) + """ and Lux to """ + aed(B1["Lux"] + extras) + """. Many new apartments already have some kitchen appliances, so check before you budget for them.</p>
  </div>
</section>

<section class="section">
  <div class="wrap gdiy">
    <div>
      <h2 style="margin-bottom:18px">What if you shop for it yourself?</h2>
      <p class="lede">We put a similar list together on IKEA's UAE website on """ + GUIDE_CHECKED + """, once with lower-priced pieces and once with nicer ones.</p>
      <p class="lede">The lower-priced list came to <strong>about """ + about(low) + """</strong>, and the nicer one to <strong>about """ + about(high) + """</strong>.</p>
      <p>That does not cover:</p>
      <ul class="glist"><li>Delivery and assembly</li><li>Curtain rails, and someone to fit them</li><li>Hanging the lights, mirror and artwork</li><li>Artwork, cushions and decoration</li><li>A built-in TV wall with lighting</li><li>Your time choosing, ordering and waiting in for deliveries</li></ul>
      <p>If the budget is tight and you have the time, doing it yourself is the cheaper way. If you want nicer pieces, a finished look and one team to deal with, a package costs about the same.</p>
    </div>
    <table class="ptable gbasket">
      <caption>IKEA UAE list prices in AED</caption>
      <thead><tr><th scope="col">Item</th><th scope="col">Lower</th><th scope="col">Nicer</th></tr></thead>
      <tbody>
""" + "\n".join('        <tr><th scope="row">%s</th><td>%s<small>%s</small></td><td>%s<small>%s</small></td></tr>' % (n, "{:,}".format(a), an, "{:,}".format(b), bn) for n, a, an, b, bn in BASKET) + """
      </tbody>
      <tfoot><tr><th scope="row">Total</th><td>""" + "{:,}".format(low) + "</td><td>" + "{:,}".format(high) + """</td></tr></tfoot>
    </table>
  </div>
</section>

<section class="section-tight" style="background:var(--sand)">
  <div class="wrap">
    <h2 style="margin-bottom:28px">Which budget fits your plan?</h2>
    <div class="grid-3">
      <div class="card"><h3>Renting it out long term</h3><p>Standard covers every room at the lowest price. A tenant may bring their own household items, so you can often skip that add-on.</p><p class="gfrom">From """ + aed(B1["Standard"]) + """</p></div>
      <div class="card"><h3>Running a holiday home</h3><p>Guests choose from photos, so Premium with all three add-ons is a good starting point. Budget separately for the <a href="https://www.dubaidet.gov.ae/en/our-services/for-consumers-and-students/apply-for-a-holiday-home-permit" target="_blank" rel="noopener">Dubai holiday home permit</a> and insurance.</p><p class="gfrom">About """ + aed(B1["Premium"] + extras) + """</p></div>
      <div class="card"><h3>Living in it yourself</h3><p>Spend on what you touch every day: the sofa, the mattress and the table. Choose Premium or Lux, and add only the appliances you are missing.</p><p class="gfrom">From """ + aed(B1["Premium"]) + """</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split" style="align-items:start">
    <div>
      <h2 style="margin-bottom:18px">Comparing quotes? Ask these five things.</h2>
      <ol class="glist"><li>Does the price include VAT, delivery and installation?</li><li>Are curtains, rugs and lights in it, or only furniture?</li><li>Is there a mattress, and what type is it?</li><li>How long is the warranty, and what does it cover?</li><li>What is the handover date, and when does the clock start?</li></ol>
      <p style="margin-top:18px">Our answers: yes, all of them, a pillow-top spring mattress, one year on everything we supply, and from 15 days after signing for a studio, 20 to 25 for a 1 bedroom and 25 to 30 for a 2 bedroom.</p>
      <p>Another size? See <a href="/guides/cost-to-furnish-apartment-dubai/" style="color:var(--olive);font-weight:600">the cost for every apartment size</a>, or <a href="/guides/cost-to-furnish-holiday-home-dubai/" style="color:var(--olive);font-weight:600">a holiday home</a>.</p>
    </div>
    <div>
""" + vis + """
    </div>
  </div>
</section>

""" + cta('Want a price for your <span class="nb">1-bedroom</span>?', "Tell us the building and what you plan to do with the unit. We'll recommend a tier and arrange a site visit.").replace('href="/enquire/"', 'href="/enquire/?unit=b1"'),
     ld + guide_article() + case_crumbs([("Home", "/"), ("1-bedroom cost guide", GUIDE)]))

# ───────────────────────── 5d. cost guides: every apartment size, and holiday homes ─────────────────────────
# Prices and furniture lists follow the five package PDFs (Dec 2026). Add-ons cost the same for every size.
G2_DATE = "2026-12-29"
def article_ld(headline, path, img):
    return ld_script({"@context": "https://schema.org", "@type": "Article", "headline": headline, "datePublished": G2_DATE, "dateModified": G2_DATE,
        "image": "https://nuwahinteriors.ae/assets/web/%s.webp" % img, "mainEntityOfPage": "https://nuwahinteriors.ae" + path,
        "author": {"@type": "Organization", "name": "Nuwah Interiors", "url": "https://nuwahinteriors.ae/"},
        "publisher": {"@id": "https://nuwahinteriors.ae/#business"}})
P = {k: p for k, _, p in SIZES}
row = lambda cells: "<tr>" + "".join(cells) + "</tr>"

# ---- every apartment size
vis, ld = faq([
    ("How much does it cost to furnish an apartment in Dubai?", "With a complete Nuwah package, from %s for a studio, %s for a 1-bedroom, %s for a 2-bedroom, %s for a 3-bedroom and %s for a 4-bedroom, including VAT, delivery and installation. Appliances and household items add up to %s for any size." % tuple([aed(p[0]) for _, _, p in SIZES] + [aed(ADDONS_ALL)])),
    ("How much does it cost to furnish a studio in Dubai?", "From %s for the Standard package, %s for Premium and %s for Lux. With every appliance and household item added, a Standard studio is ready to move into for %s." % (aed(P["studio"][0]), aed(P["studio"][1]), aed(P["studio"][2]), aed(P["studio"][0] + ADDONS_ALL))),
    ("How much does it cost to furnish a 2-bedroom apartment in Dubai?", "From %s for the Standard package, %s for Premium and %s for Lux. That covers the living and dining area, a double bedroom and a twin bedroom. With all three add-ons, Standard comes to %s." % (aed(P["b2"][0]), aed(P["b2"][1]), aed(P["b2"][2]), aed(P["b2"][0] + ADDONS_ALL))),
    ("How much does it cost to furnish a 3-bedroom apartment in Dubai?", "From %s for the Standard package, %s for Premium and %s for Lux, for the living and dining area, two double bedrooms and a twin bedroom." % tuple(aed(v) for v in P["b3"])),
    ("What is not included in the price?", "Appliances and household items, which are add-ons, and bed linen, wardrobes if your unit has none, and fit-out works such as painting or flooring."),
    ("How long does it take?", "From signing, a studio takes 15 days, a 1 bedroom 20 to 25 days and a 2 bedroom 25 to 30 days. For 3 and 4 bedroom homes the date is agreed at the site visit."),
    ("Can I pay in instalments?", "Yes. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 payments with Tamara, with no interest and no late fees. The 3-bedroom Lux package is reserved with a 10% deposit through Tamara, and 4-bedroom packages with an AED 50,000 deposit."),
])
page(GUIDE_ALL, "Cost to Furnish an Apartment in Dubai | Nuwah Interiors",
     "What it costs to furnish an apartment in Dubai, from a studio at AED 16,000 to a 4-bedroom: package prices, what is included and the extras to budget for.",
"""<section class="section case-top">
  <div class="wrap split">
    <div>
      <h1 style="margin-bottom:22px">What it costs to furnish an apartment in Dubai.</h1>
      <p class="lede">Our complete furniture packages cost <strong>""" + aed(P["studio"][0]) + " for a studio to " + aed(P["b4"][2]) + """ for a 4-bedroom</strong>, including VAT, delivery and installation. Appliances and household items add up to """ + aed(ADDONS_ALL) + """ for any size.</p>
      <p class="lede">Below are the prices for every size and tier, what each one includes, and the full cost of a unit that is ready to move into.</p>
      <div class="hero-actions"><a class="btn" href="/enquire/">Get a price for your unit</a><a class="btn btn-ghost" href="/packages/">See the packages</a></div>
      <p class="hint" style="margin:22px 0 0">Prices checked 29 December 2026.</p>
    </div>
    <div class="img"><img src="/assets/web/work-08-800.webp" alt="Living room furnished by Nuwah Interiors in Dubai" /></div>
  </div>
</section>

<section class="section-tight" style="background:var(--sand)">
  <div class="wrap">
    <h2 style="margin-bottom:14px">Prices by size and tier.</h2>
    <p class="lede" style="margin-bottom:28px">Every tier has the same furniture list. You pay more for better materials and more joinery.</p>
    <div style="overflow-x:auto"><table class="ptable gcost">
      <thead><tr><th scope="col">Unit</th><th scope="col">Standard</th><th scope="col">Premium</th><th scope="col">Lux</th><th scope="col">Ready to move in, from</th></tr></thead>
      <tbody>
""" + "\n".join("        " + row(['<th scope="row"><a href="/packages/#%s">%s</a></th>' % (k, n)] + ["<td>%s</td>" % aed(v) for v in p] + ["<td>%s</td>" % aed(p[0] + ADDONS_ALL)]) for k, n, p in SIZES) + """
      </tbody>
    </table></div>
    <p class="ghint">"Ready to move in" is the Standard package with all three add-ons. All prices are in AED and include 5% VAT. Package prices are fixed. If your unit is unusually large or you want extra pieces, we prepare a custom quote.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="margin-bottom:28px">What each size includes.</h2>
    <div class="grid-2">
      <div class="card"><h3>Studio</h3><ul><li>Bed with pillow-top spring mattress</li><li>2 side tables and 2 side lamps</li><li>Console with mirror, and a long mirror</li><li>Dining table with 2 chairs, and a coffee table</li><li>TV unit, carpet, chandelier and artwork</li><li>Sheer and blackout curtains</li><li>2-seater sofa bed, in Premium and Lux</li></ul></div>
      <div class="card"><h3>1 bedroom</h3><ul><li>3-seater sofa, accent chair, coffee table and end table</li><li>Dining table with 6 chairs</li><li>Double bed with pillow-top spring mattress</li><li>Console with mirror and 2 side lamps</li><li>Carpets, chandeliers, cushions and decoration</li><li>Sheer and blackout curtains in both rooms</li></ul><p class="gfrom"><a href="/guides/cost-to-furnish-1-bedroom-dubai/">See the 1-bedroom guide, with a do-it-yourself comparison</a></p></div>
      <div class="card"><h3>2 bedroom</h3><ul><li>The same living and dining set as a 1-bedroom</li><li>Master bedroom with a double bed, console and mirror</li><li>Second bedroom with two single beds and side tables</li><li>Pillow-top spring mattresses on every bed</li><li>Carpet, chandelier and curtains in every room</li></ul></div>
      <div class="card"><h3>3 and 4 bedroom</h3><ul><li>3 bedroom: two double bedrooms and one twin</li><li>4 bedroom: three double bedrooms and one twin, with a dining table for 8</li><li>Carpet, chandelier and curtains in every room</li><li>Optional furnished maid's room, AED 3,000</li><li>Optional outdoor garden set for a 4-bedroom, AED 7,000</li></ul></div>
    </div>
  </div>
</section>

<section class="section-tight" style="background:var(--olive-tint)">
  <div class="wrap">
    <h2 style="margin-bottom:14px">The extras, at the same price for every size.</h2>
    <p class="lede" style="margin-bottom:28px">An empty unit needs more than furniture. Take only what you need.</p>
    <table class="ptable gsum">
      <tbody>
        <tr><th scope="row">Small appliances<small>Hisense smart TV, microwave, kettle, toaster, espresso machine, vacuum cleaner, iron and hair dryer</small></th><td>""" + aed(ADDONS[0][1]) + """</td></tr>
        <tr><th scope="row">Big appliances<small>Fridge, washing machine and gas cooker, plus a dishwasher for 1-bedroom units and larger</small></th><td>""" + aed(ADDONS[1][1]) + """</td></tr>
        <tr><th scope="row">Household and DTCM items<small>Pots and pans, duvet and protectors, safe box, first-aid kit, luggage rack, ironing board, drying rack, cleaning kit and more</small></th><td>""" + aed(ADDONS[2][1]) + """</td></tr>
      </tbody>
      <tfoot><tr><th scope="row">All three</th><td>""" + aed(ADDONS_ALL) + """</td></tr></tfoot>
    </table>
    <p class="ghint">Many new apartments already have some kitchen appliances, so check before you budget for them. Not included in any package: bed linen, wardrobes if your unit has none, and fit-out works such as painting or flooring.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="margin-bottom:14px">What changes between the tiers.</h2>
    <div><table class="ptable gtiers">
      <thead><tr><td></td><th scope="col">Standard</th><th scope="col">Premium</th><th scope="col">Lux</th></tr></thead>
      <tbody>
        <tr><th scope="row">Furniture</th><td>Standard grade</td><td>Premium grade</td><td>Top grade</td></tr>
        <tr><th scope="row">Table tops</th><td>Wood or ceramic</td><td>High-end ceramic or wood veneer</td><td>Marble and ceramic</td></tr>
        <tr><th scope="row">Living room wall</th><td>Joinery with LED lighting</td><td>Joinery with LED lighting</td><td>Joinery with LED lighting</td></tr>
        <tr><th scope="row">Behind the bed</th><td>Artwork</td><td>PVC panelling</td><td>Wood veneer panelling</td></tr>
        <tr><th scope="row">Bedroom console</th><td>Ready-made</td><td>Designed for the room</td><td>Designed for the room, wood veneer</td></tr>
      </tbody>
    </table></div>
    <p class="ghint">The step from Standard to Premium is """ + aed(P["b1"][1] - P["b1"][0]) + """ for a 1-bedroom and """ + aed(P["b2"][1] - P["b2"][0]) + """ for a 2-bedroom, because more rooms get the upgraded furniture and joinery.</p>
  </div>
</section>

<section class="section-tight" style="background:var(--sand)">
  <div class="wrap split" style="align-items:start">
    <div>
      <h2 style="margin-bottom:18px">Comparing quotes? Ask these five things.</h2>
      <ol class="glist"><li>Does the price include VAT, delivery and installation?</li><li>Are curtains, rugs and lights in it, or only furniture?</li><li>Is there a mattress, and what type is it?</li><li>How long is the warranty, and what does it cover?</li><li>What is the handover date, and when does the clock start?</li></ol>
      <p style="margin-top:18px">Our answers: yes, all of them, a pillow-top spring mattress, one year on everything we supply, and from 15 days after signing for a studio, 20 to 25 for a 1 bedroom and 25 to 30 for a 2 bedroom.</p>
      <p>Furnishing a short-term rental? See <a href="%s" style="color:var(--olive);font-weight:600">what a holiday home costs</a>.</p>
    </div>
    <div>
""" % GUIDE_HH + vis + """
    </div>
  </div>
</section>

""" + cta("Want a price for your unit?", "Tell us the size, the building and what you plan to do with the unit. We'll recommend a tier and arrange a site visit."),
     ld + article_ld("What it costs to furnish an apartment in Dubai", GUIDE_ALL, "work-08") + case_crumbs([("Home", "/"), ("Furnishing cost guide", GUIDE_ALL)]))

# ---- holiday homes
HH_ITEMS = [("Kitchen", "Pots and pans, casserole, knife set, utensil set and holder, chopping board, colander, strainer, mixing bowl, oven gloves, plates and mugs, water, wine and espresso glasses, water jug, table mats, containers, soap dispenser and kitchen bin"),
            ("Cleaning and laundry", "Drying rack, ironing board, clothes rack, wiper, spray mop, brush and bucket"),
            ("Guest and safety", "Safe box, first-aid kit, luggage rack, long mirror, anti-theft hangers, Qibla sticker, extension cord and ashtray"),
            ("Bedding", "Duvet, mattress protector and 4 pillow protectors")]
vis, ld = faq([
    ("How much does it cost to furnish a holiday home in Dubai?", "A guest-ready unit with a Nuwah Standard package and all three add-ons costs %s for a studio, %s for a 1-bedroom and %s for a 2-bedroom, including VAT, delivery and installation. With the Premium package it is %s, %s and %s." % tuple([aed(P[k][0] + ADDONS_ALL) for k in ("studio", "b1", "b2")] + [aed(P[k][1] + ADDONS_ALL) for k in ("studio", "b1", "b2")])),
    ("What does a holiday home need beyond furniture?", "Appliances, kitchenware, cleaning and laundry items, a safe box, a first-aid kit, a luggage rack and bedding protectors. Our household and DTCM add-on covers these for %s. Bed linen and towels are bought separately." % aed(ADDONS[2][1])),
    ("How fast can a unit be ready to list?", "From signing, a studio takes 15 days, a 1 bedroom 20 to 25 days and a 2 bedroom 25 to 30 days. For 3 and 4 bedroom homes the date is agreed at the site visit. The unit is handed over furnished, styled and photographed."),
    ("Is the holiday home permit included?", 'No. The permit, tourism fees and insurance are arranged by the owner or the operator with Dubai\'s Department of Economy and Tourism. See the <a href="https://www.dubaidet.gov.ae/en/our-services/for-consumers-and-students/apply-for-a-holiday-home-permit" target="_blank" rel="noopener">official permit page</a>.'),
    ("Which tier works best for a short-term rental?", "Guests choose from photos, so Premium with all three add-ons is a good starting point. Standard keeps the cost down when the nightly rate is lower."),
    ("Can I pay in instalments?", "Yes. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 payments with Tamara. 4-bedroom packages are reserved with an AED 50,000 deposit."),
    ("Do you furnish several units at once?", "Yes. We furnish batches of units for operators and landlords. Choose Several units on the enquiry form and we'll call you for the details."),
])
page(GUIDE_HH, "Cost to Furnish a Holiday Home in Dubai | Nuwah Interiors",
     "What it costs to furnish a Dubai holiday home or Airbnb so it is ready to list: prices by size, appliances, DTCM items and what to budget for separately.",
"""<section class="section case-top">
  <div class="wrap split">
    <div>
      <h1 style="margin-bottom:22px">What it costs to furnish a holiday home in Dubai.</h1>
      <p class="lede">A guest-ready holiday home costs <strong>from """ + aed(P["studio"][0] + ADDONS_ALL) + " for a studio and " + aed(P["b1"][0] + ADDONS_ALL) + """ for a 1-bedroom</strong>. That is our Standard furniture package with appliances and the household and DTCM items, including VAT, delivery and installation.</p>
      <p class="lede">We have furnished more than 400 units for landlords and holiday-home operators across Dubai. This is what goes into the price.</p>
      <div class="hero-actions"><a class="btn" href="/enquire/">Get a price for your unit</a><a class="btn btn-ghost" href="/holiday-homes/">Holiday-home furnishing</a></div>
      <p class="hint" style="margin:22px 0 0">Prices checked 29 December 2026.</p>
    </div>
    <div class="img"><img src="/assets/web/work-91-800.webp" alt="Furnished bedroom prepared for holiday letting by Nuwah Interiors" /></div>
  </div>
</section>

<section class="section-tight" style="background:var(--sand)">
  <div class="wrap">
    <h2 style="margin-bottom:14px">Guest-ready cost by size.</h2>
    <p class="lede" style="margin-bottom:28px">The package plus all three add-ons, which cost """ + aed(ADDONS_ALL) + """ together for any size.</p>
    <div style="overflow-x:auto"><table class="ptable gcost">
      <thead><tr><th scope="col">Unit</th><th scope="col">Standard package</th><th scope="col">Guest-ready, Standard</th><th scope="col">Premium package</th><th scope="col">Guest-ready, Premium</th></tr></thead>
      <tbody>
""" + "\n".join("        " + row(['<th scope="row">%s</th>' % n, "<td>%s</td>" % aed(p[0]), "<td><strong>%s</strong></td>" % aed(p[0] + ADDONS_ALL), "<td>%s</td>" % aed(p[1]), "<td><strong>%s</strong></td>" % aed(p[1] + ADDONS_ALL)]) for k, n, p in SIZES) + """
      </tbody>
    </table></div>
    <p class="ghint">All prices are in AED and include 5% VAT. Package prices are fixed. If your unit is unusually large or you want extra pieces, we prepare a custom quote. Many new apartments already have kitchen appliances, which takes """ + aed(ADDONS[1][1]) + """ off the total.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <h2 style="margin-bottom:28px">What goes into a guest-ready unit.</h2>
    <div class="grid-3">
      <div class="card"><h3>Furniture package</h3><ul><li>Beds with pillow-top spring mattresses</li><li>Sofa, coffee table and dining set</li><li>Sheer and blackout curtains</li><li>Carpets, chandeliers and lamps</li><li>TV wall with LED lighting</li><li>Artwork, cushions and styling</li></ul><p class="gfrom">From """ + aed(P["studio"][0]) + """</p></div>
      <div class="card"><h3>Appliances</h3><ul><li>Hisense smart TV</li><li>Microwave, kettle and toaster</li><li>Espresso machine</li><li>Vacuum cleaner, iron and hair dryer</li><li>Fridge, washing machine and gas cooker</li><li>Dishwasher, for 1-bedroom units and larger</li></ul><p class="gfrom">""" + aed(ADDONS[0][1]) + " and " + aed(ADDONS[1][1]) + """</p></div>
      <div class="card"><h3>Household and DTCM items</h3><ul><li>Kitchenware for cooking and serving</li><li>Safe box and first-aid kit</li><li>Luggage rack and hangers</li><li>Ironing board and drying rack</li><li>Cleaning kit</li><li>Duvet and bedding protectors</li></ul><p class="gfrom">""" + aed(ADDONS[2][1]) + """</p></div>
    </div>
  </div>
</section>

<section class="section-tight" style="background:var(--olive-tint)">
  <div class="wrap">
    <h2 style="margin-bottom:14px">The household and DTCM list in full.</h2>
    <p class="lede" style="margin-bottom:28px">The items a holiday-home inspection expects and a guest needs from day one.</p>
    <table class="ptable gsum glistt">
      <tbody>
""" + "\n".join('        <tr><th scope="row">%s</th><td>%s</td></tr>' % i for i in HH_ITEMS) + """
      </tbody>
    </table>
  </div>
</section>

<section class="section">
  <div class="wrap split" style="align-items:start">
    <div>
      <h2 style="margin-bottom:18px">What to budget for separately.</h2>
      <ul class="glist"><li>Bed linen and towels, usually two or three sets per bed</li><li>The holiday home permit and tourism fees</li><li>Insurance for the unit and its contents</li><li>Guest supplies such as toiletries, coffee and cleaning products</li><li>Wardrobes, if your unit has none</li><li>Painting, flooring and other fit-out works</li></ul>
      <p>The permit is issued by Dubai's Department of Economy and Tourism (DET, formerly DTCM). Fees and rules change, so check the <a href="https://www.dubaidet.gov.ae/en/our-services/for-consumers-and-students/apply-for-a-holiday-home-permit" target="_blank" rel="noopener" style="color:var(--olive);font-weight:600">official permit page</a> or ask your operator.</p>
      <p>Comparing with a home you will live in? See <a href=\"""" + GUIDE_ALL + """\" style="color:var(--olive);font-weight:600">the cost for every apartment size</a>.</p>
    </div>
    <div>
""" + vis + """
    </div>
  </div>
</section>

""" + cta("Got keys and no furniture?", "Tell us the unit type and location. We'll recommend a tier and book a site visit."),
     ld + article_ld("What it costs to furnish a holiday home in Dubai", GUIDE_HH, "work-91") + case_crumbs([("Home", "/"), ("Holiday home cost guide", GUIDE_HH)]))

# ───────────────────────── 6. legal pages ─────────────────────────
UPDATED = "24 December 2026"
UPDATED_ON = {"/privacy/": "2 January 2027", "/terms/": "28 December 2026", "/refunds/": "28 December 2026"}   # pages changed since then
def legal(path, title, desc, h1, body):
    page(path, title, desc, """<section class="section still">
  <div class="wrap prose">
    <p class="eyebrow">Legal</p>
    <h1 style="margin-bottom:14px">%s</h1>
    <p class="hint">Last updated %s</p>
%s
    <p class="hint" style="margin-top:36px"><a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/refunds/">Refunds</a></p>
  </div>
</section>""" % (h1, UPDATED_ON.get(path, UPDATED), body))

legal("/privacy/", "Privacy Policy | Nuwah Interiors", "How Nuwah Interiors collects, uses and protects the personal details you share through our website, enquiry form, bookings and payments.", "Privacy policy", """
    <p>This policy explains what personal data Nuwah Interiors collects through nuwahinteriors.ae, why, and what you can ask us to do with it. Nuwah Interiors is the trading name of Nuwah Technical Services L.L.C, Business Bay, Dubai, United Arab Emirates ("Nuwah", "we").</p>
    <h2>What we collect</h2>
    <ul>
      <li><strong>Enquiries.</strong> Your name, contact number, email if you give it, unit type, location and anything you write in the message. We also keep a note of how you reached our site, such as a search or an advert.</li>
      <li><strong>Bookings and payments.</strong> Your name, phone, email, area and address of the unit, the package chosen, notes, and the status and reference of your payment. Card details are entered with Stripe or Tamara and never reach Nuwah.</li>
      <li><strong>Messages.</strong> What you send us by WhatsApp, phone or email.</li>
      <li><strong>Website use.</strong> We use Google Analytics cookies to collect general information about how visitors use the site, such as pages viewed, buttons tapped and forms started, together with device and browser type, approximate location and how you reached the site. We also record visits to our pages, such as scrolling and taps, to improve your experience. What you type is never recorded, and our booking and payment pages are left out of these recordings. We collect only what we need to improve your experience and measure our advertising.</li>
    </ul>
    <h2>How we use it</h2>
    <ul>
      <li>To reply to your enquiry, arrange a site visit and prepare a quotation.</li>
      <li>To process your booking, payment, delivery and any refund.</li>
      <li>To keep the accounting and tax records the law requires.</li>
      <li>To understand how the website is used, improve your experience and measure our advertising.</li>
    </ul>
    <p>We do not sell your data.</p>
    <h2>Photos and videos of our work</h2>
    <p>We take photos and videos of the units we furnish or fit out, and may use the property as a background for our marketing photos and videos. They may appear on our website, on social media and in our advertising.</p>
    <p>Only interior photos and videos are used. Our promotional content does not include exterior views of your property. We may name the building or community we worked in, such as an apartment tower, because that does not point to a particular home or owner. We never publish your name, your unit number, or anything that would identify a single villa or its owner.</p>
    <p>If you would rather we did not show your unit, tell us at any time, before or after handover, by emailing <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a>. We will not use the photos and videos, and will take down any already on our website or social media and stop using them in our ads.</p>
    <h2>Who we share it with</h2>
    <p>Only the providers we need to run the service: Google (email, storage and analytics), Tamara and Stripe (payments), Cloudflare (passing visit recordings to our own system), WhatsApp when you choose to message us there, and our own site and delivery teams. Some of these providers process data outside the UAE. We may also disclose data where UAE law requires it.</p>
    <h2>How long we keep it</h2>
    <p>Enquiries are kept for as long as we need them to follow up with you. Project, booking and payment records are kept for as long as UAE accounting and tax rules require. Visit recordings are deleted after 90 days.</p>
    <h2>Cookies</h2>
    <p>The site uses Google Analytics cookies to understand how it is used, improve your experience and measure advertising. Your browser also remembers how you reached the site for up to 30 days, and a random number that links the pages of your visits. You can block or delete cookies and these notes in your browser settings and the site will still work.</p>
    <h2>Your choices</h2>
    <p>You can ask for a copy of the data we hold about you, ask us to correct or delete it, or ask us to stop contacting you. Email <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a> or call <a href="tel:+971505330132">+971 50 533 0132</a>. We handle personal data in line with UAE Federal Decree-Law No. 45 of 2021 on the Protection of Personal Data.</p>
    <h2>Changes</h2>
    <p>If this policy changes, the new version is published on this page with a new date.</p>""")

legal("/terms/", "Terms & Conditions | Nuwah Interiors", "Terms for using nuwahinteriors.ae and for booking a Nuwah Interiors furniture package online: prices, payment, custom quotations and cancellations.", "Terms and conditions", """
    <p>These terms apply to the website nuwahinteriors.ae and to furniture packages booked through it. The website is operated by Nuwah Technical Services L.L.C, trading as Nuwah Interiors, Business Bay, Dubai, United Arab Emirates (Dubai trade licence no. 1400768). Fit-out and bespoke projects are governed by the quotation or contract signed for that project.</p>
    <h2>Prices and packages</h2>
    <p>Prices are in UAE dirhams and include 5% VAT. Package prices on the website are fixed for the unit size and package you book. If your unit is unusually large, or you want extra pieces beyond the package, we prepare a custom quotation and agree it with you first. Appliances, household items and any fit-out works are quoted separately. Photos show completed Nuwah projects; the items for your unit are confirmed in your quotation.</p>
    <h2>Booking and payment</h2>
    <p>There are two ways to pay for a package: online, or in cash.</p>
    <p><strong>In cash.</strong> 90% of the price is paid upfront and the remaining 10% on completion, unless you and Nuwah have agreed otherwise.</p>
    <p><strong>Online, studio to 3-bedroom packages</strong> are paid in full when you book. Through Tamara, your payment plan (split in 2, 3 or 4, or pay in full) is an agreement between you and Tamara, and Nuwah is paid by Tamara; Tamara authorises the amount when you book and it is captured when your package is handed over. By card, Visa, Mastercard, Apple Pay or Google Pay are processed by Stripe and the amount is charged when you book. Nuwah never sees your card details. The 3-bedroom Lux package is above Tamara's limit for a single order, so through Tamara it is reserved with a 10% deposit; by card it can be paid in full.</p>
    <p><strong>Online, 4-bedroom packages</strong> are reserved with an AED 50,000 deposit, paid through Tamara or by card. The deposit reserves your package and the production slot that follows your site visit, and is deducted in full from the package price. The balance is invoiced directly and is due before delivery and installation. The same applies to any smaller package reserved with a deposit.</p>
    <p>Tamara approval is at Tamara's discretion and is available to customers in the UAE.</p>
    <h2>Custom quotations</h2>
    <p>If a custom quotation agreed with you is lower than the amount you booked at, we capture less from Tamara or refund the difference to your card. If it is higher, the difference is settled before handover through our <a href="/book/pay/">payment page</a> or by invoice.</p>
    <h2>Delivery</h2>
    <p>Our turnaround is counted from signing: 15 days for a studio, 20 to 25 days for a 1 bedroom and 25 to 30 days for a 2 bedroom. For 3 and 4 bedroom homes the date is agreed at the site visit. Your delivery date is confirmed once the scope is agreed. Delivery dates depend on access to the unit and the building's move-in and delivery rules.</p>
    <h2>Warranty</h2>
    <p>Every furniture package comes with a one-year warranty. It covers everything we supply: furniture, joinery, installation and appliances.</p>
    <h2>Cancellations and refunds</h2>
    <p>See our <a href="/refunds/">refund and cancellation policy</a>.</p>
    <h2>Photos of your unit</h2>
    <p>We may use interior photos and videos of your unit, and the unit as a background, in our portfolio, social media and advertising, unless you ask us not to. We do not include exterior views of your property. We may name the building or community, but never your name, your unit number, or anything that would identify a single villa or its owner. See our <a href="/privacy/">privacy policy</a>.</p>
    <h2>Website content</h2>
    <p>The text, photos and designs on this website belong to Nuwah and may not be copied or reused without our written permission. We keep the website accurate and up to date, but it is provided as general information and does not replace your quotation.</p>
    <h2>Governing law</h2>
    <p>These terms are governed by the laws of the United Arab Emirates as applied in the Emirate of Dubai, and the courts of Dubai have jurisdiction over any dispute.</p>
    <h2>Contact</h2>
    <p>Email <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a> or call <a href="tel:+971505330132">+971 50 533 0132</a>.</p>""")

legal("/refunds/", "Refund & Cancellation Policy | Nuwah Interiors", "When a Nuwah Interiors furniture package booking can be cancelled, what is refunded, and how refunds are returned through Tamara or to your card.", "Refund and cancellation policy", """
    <p>This policy covers furniture packages and deposits paid through nuwahinteriors.ae.</p>
    <h2>Before production starts</h2>
    <p>If you cancel in writing before production has started, everything you paid is refunded. This applies both before and after the site visit.</p>
    <h2>If we cannot proceed</h2>
    <p>If we visit the site and cannot proceed, everything you paid is refunded.</p>
    <h2>After production has started</h2>
    <p>Once production has started, a cancellation charge of 10% of the package price applies, because materials are cut and built for your unit in our own joinery. Any amount you paid above that is refunded.</p>
    <h2>If the agreed price is lower</h2>
    <p>If a custom quotation agreed with you is lower than the amount you booked at, we capture less from Tamara or refund the difference to your card.</p>
    <h2>How refunds are paid</h2>
    <p>Refunds go back the way you paid: released or refunded through Tamara, or returned to your card. How long the money takes to appear depends on Tamara or your card issuer.</p>
    <h2>How to cancel</h2>
    <p>Email <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a> with your name and the phone number used for the booking, or call <a href="tel:+971505330132">+971 50 533 0132</a>.</p>""")

# ───────────────────────── 7. sitemap ─────────────────────────
old_dates = dict(re.findall(r"<loc>https://nuwahinteriors\.ae(/[^<]*)</loc><lastmod>([^<]+)</lastmod>", rd("sitemap.xml")))
urls = [("/", "1.0"), ("/packages/", "0.9"), ("/book/", "0.8"), ("/holiday-homes/", "0.8"), ("/fit-out/", "0.8"), ("/portfolio/", "0.8"),
        ("/enquire/", "0.8"), ("/joinery/", "0.7"), ("/areas/", "0.6")] + [("/areas/%s/" % a["slug"], "0.7") for a in AREAS] + \
       [("/projects/", "0.7")] + [("/projects/%s/" % p["slug"], "0.6") for p in PROJECTS] + \
       [(GUIDE, "0.8"), (GUIDE_ALL, "0.8"), (GUIDE_HH, "0.8"), ("/about/", "0.6"), ("/privacy/", "0.2"), ("/terms/", "0.2"), ("/refunds/", "0.2")]
changed = {"/", "/packages/", "/enquire/"}   # pages whose visible content changed in this pass get today's date, the rest keep theirs
wr("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
   "  <url><loc>https://nuwahinteriors.ae%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n" % (u, today if u in changed else old_dates.get(u, today), p) for u, p in urls) + "</urlset>\n")
print("sitemap", len(urls), "urls")

# ───────────────────────── 8. styles for the new pieces ─────────────────────────
css = rd("styles.css")
if ".wa-float" not in css:
    css += """
/* ─── Floating WhatsApp button, legal pages, price table ───────── */
.wa-float { position: fixed; right: 18px; bottom: 18px; z-index: 60; display: inline-flex; align-items: center; gap: 9px;
  padding: 13px 18px; border-radius: 999px; background: #1F7A4D; color: #fff; font-size: 14px; font-weight: 600;
  text-decoration: none; box-shadow: 0 6px 20px rgba(30,27,23,.22); transition: background .15s, transform .08s; }
.wa-float:hover { background: #17633E; }
.wa-float:active { transform: translateY(1px); }
@media (max-width: 480px) { .wa-float { right: 14px; bottom: 14px; padding: 12px 16px; } }
@media print { .wa-float { display: none; } }
.copy { display: flex; justify-content: space-between; gap: 12px 24px; flex-wrap: wrap; }
.footer .copy a { display: inline; margin: 0 0 0 18px; font-size: 12.5px; color: var(--sand-deep); }
.footer .copy .legal a:first-child { margin-left: 0; }
.strip a, h3 a { color: inherit; text-decoration: none; }
.strip a:hover, h3 a:hover { color: var(--olive); }
.consent a { color: var(--olive); font-weight: 600; }
.prose { max-width: 760px; }
.prose h2 { font-size: clamp(24px, 2.6vw, 30px); margin: 36px 0 12px; }
.prose p, .prose li { color: var(--ink-soft); }
.prose ul { padding-left: 20px; margin: 0 0 1em; }
.prose li { margin-bottom: 8px; }
.prose a { color: var(--olive); font-weight: 600; }
.ptable { width: 100%; min-width: 440px; border-collapse: collapse; font-size: 15px; background: var(--white); border: 1px solid var(--line); }
.ptable th, .ptable td { padding: 13px 16px; border-bottom: 1px solid var(--line); text-align: left; }
.ptable th { font-size: 11.5px; letter-spacing: .18em; text-transform: uppercase; color: var(--ink-soft); font-weight: 600; }
.ptable tr:last-child td { border-bottom: 0; }
.hint a { color: var(--olive); }
"""
    wr("styles.css", css)
    print("styles.css extended")
