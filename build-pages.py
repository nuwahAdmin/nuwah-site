"""Nuwah Interiors - shared footer, WhatsApp button, and the generated pages
(fit-out, holiday homes, areas, projects, privacy, terms, refunds).
Run:  python build-pages.py   then   python minify.py
Safe to run again: every step checks before it changes anything."""
import os, re, glob, datetime, html

root = os.path.dirname(os.path.abspath(__file__))
today = datetime.date.today().isoformat()

def rd(p):
    with open(os.path.join(root, p), encoding="utf-8", newline="") as f: return f.read()
def wr(p, s):
    path = os.path.join(root, p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f: f.write(s)

WA = "https://wa.me/971585974498?text=Hi%20Nuwah%2C%20I%27m%20messaging%20from%20your%20website.%20I%27d%20like%20to%20furnish%20my%20unit."

FOOTER = """<footer class="footer">
  <div class="wrap">
    <div><a class="wordmark" href="/">Nuwah<small>Interiors</small></a><p style="margin-top:16px">Interior design, fit-out and furniture packages for homes and holiday rentals. Dubai, UAE.</p></div>
    <div><div class="fh">Explore</div><a href="/packages/">Packages</a><a href="/fit-out/">Fit-out</a><a href="/holiday-homes/">Holiday homes</a><a href="/areas/">Areas we cover</a><a href="/portfolio/">Portfolio</a><a href="/projects/">Projects</a><a href="/guides/cost-to-furnish-1-bedroom-dubai/">1-bedroom cost guide</a><a href="/joinery/">Joinery</a><a href="/about/">About</a></div>
    <div><div class="fh">Contact</div><a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a><a href="tel:+971505330132">+971 50 533 0132</a><a href="/enquire/">Enquiry form</a><a href="https://www.instagram.com/nuwah.interiors/" target="_blank" rel="noopener">Instagram @nuwah.interiors</a></div>
    <div class="copy"><span>© 2026 Nuwah Interiors · Nuwah Technical Services L.L.C · Dubai trade licence no. 1400768 · Business Bay, Dubai, UAE</span><span class="legal"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/refunds/">Refunds</a></span></div>
  </div>
</footer>"""

FLOAT = """<a class="wa-float" href="%s" target="_blank" rel="noopener" aria-label="Message Nuwah Interiors on WhatsApp" onclick="window.gtag&&gtag('event','whatsapp_click',{placement:'float'})"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 3C6.9 3 3 6.6 3 11.2c0 1.7.6 3.3 1.5 4.6L3.4 20.6l5-1.3c1.1.5 2.3.7 3.6.7 5.1 0 9-3.6 9-8.4S17.1 3 12 3z"/></svg><span>WhatsApp us</span></a>""" % WA

# Hides the WhatsApp buttons for visitors from the "Furnish Now, Pay Later" ad before the page is drawn (see track.js).
NO_WA = """<!-- no-wa:start --><script>(function(){try{var q=new URLSearchParams(location.search),c=q.get('gad_campaignid'),s=(JSON.parse(localStorage.getItem('nuwah_source'))||{}).last;if(c?c==='24582233453':!(q.get('gclid')||q.get('gbraid')||q.get('wbraid')||q.get('utm_source'))&&s&&s.name==='Google ad: Furnish Now, Pay Later'&&Date.now()-s.at<2592e6)document.documentElement.classList.add('no-wa')}catch(e){}})();</script><!-- no-wa:end -->"""

# WhatsApp number of the day: the three numbers take turns, changing at midnight Dubai time (n[0] on 29 Dec 2026, day 20816).
# Links are set when the page loads and again on every tap, so a page left open overnight is right too.
# 058 551 1964 is used until 29 Dec 2026 starts. Without JavaScript the links go to the number in WA above.
WA_DAY = """<!-- wa-day:start --><script>(function(){var n=['971585974498','971552796977','971505330132'];function fix(a){var d=Math.floor((Date.now()+144e5)/864e5)-20816,h=a.getAttribute('href'),x=h.replace(/wa\\.me\\/\\d+/,'wa.me/'+(d<0?'971585511964':n[d%3]));if(x!==h)a.setAttribute('href',x)}function all(){document.querySelectorAll('a[href*="wa.me/"]').forEach(fix)}function tap(e){var a=e.target.closest&&e.target.closest('a[href*="wa.me/"]');if(a)fix(a)}document.addEventListener('DOMContentLoaded',all);['pointerdown','click','auxclick','contextmenu'].forEach(function(t){document.addEventListener(t,tap,true)})})();</script><!-- wa-day:end -->"""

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
    if rel == "index.html":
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
    return h

for rel in existing:
    old = rd(rel); new = patch(old, rel)
    if new != old: wr(rel, new)
    print("patched" if new != old else "same   ", rel)

# ───────────────────────── 2. page shell, taken from the joinery page ─────────────────────────
base = rd(os.path.join("joinery", "index.html"))
J_TITLE = "In-House Joinery Factory, Ajman | Nuwah Interiors"
J_DESC = re.search(r'<meta name="description" content="([^"]*)"', base).group(1)
HEAD = base[:base.index('<header class="nav">')]
NAV = base[base.index('<header class="nav">'):base.index("</header>") + 9].replace(' class="active"', "")

def page(path, title, desc, body, extra_head=""):
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    head = HEAD.replace(J_TITLE, t).replace(J_DESC, d).replace("https://nuwahinteriors.ae/joinery/", "https://nuwahinteriors.ae" + path)
    head = head.replace("<!-- seo:end -->", extra_head + "<!-- seo:end -->")
    nav = NAV.replace('<a href="%s">' % path, '<a class="active" href="%s">' % path)
    wr(os.path.join(path.strip("/").replace("/", os.sep), "index.html"),
       head + nav + "\n\n" + body.strip() + "\n\n" + FOOTER + "\n" + FLOAT + "\n\n</body>\n</html>")
    print("wrote  ", path)

def cta(h2, p):
    return """<section class="section" style="background:var(--olive-tint)">
  <div class="wrap" style="text-align:center">
    <h2 style="margin-bottom:14px">%s</h2>
    <p class="lede" style="margin:0 auto 28px">%s</p>
    <a class="btn" href="/enquire/">Start an enquiry</a> &nbsp; <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener" onclick="window.gtag&&gtag('event','whatsapp_click',{placement:'page_cta'})">WhatsApp us</a>
  </div>
</section>""" % (h2, p, WA)

def faq(items):
    import json
    vis = "\n".join('      <details class="faq"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in items)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
    return vis, '<script type="application/ld+json">%s</script>\n' % json.dumps(ld, ensure_ascii=False, separators=(",", ":"))

PRICES = """<div style="overflow-x:auto"><table class="ptable">
      <thead><tr><th>Unit</th><th>Standard</th><th>Premium</th><th>Lux</th></tr></thead>
      <tbody>
        <tr><td>Studio</td><td>AED 16,000</td><td>AED 25,000</td><td>AED 40,000</td></tr>
        <tr><td>1 bedroom</td><td>AED 22,000</td><td>AED 26,000</td><td>AED 38,000</td></tr>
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
    ("How is a fit-out priced?", "Every fit-out is quoted after a site visit, as an itemised quotation for the agreed scope. Furniture packages have fixed starting prices; fit-out depends on the unit and the works, so we do not publish a rate."),
    ("Can you renovate and furnish in one project?", "Yes. The same team handles the renovation, builds the joinery in our Ajman factory and delivers the loose furniture, so there is one contractor and one handover."),
    ("Do you take commercial projects?", "Yes. We fit out offices and hospitality spaces as well as homes, including <a href=\"/projects/deira-office/\">a 6,000 sq ft office in Deira</a>."),
    ("Which areas do you cover?", "All of Dubai, apartments and villas."),
])
page("/fit-out/", "Interior Fit-Out & Renovation in Dubai | Nuwah Interiors",
     "Apartment, villa and office fit-out in Dubai from one team: design, civil works, ceilings, flooring, kitchens, bathrooms and joinery built in our own factory.",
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
    ("How fast can a unit be ready to list?", "From 15 days after confirmation for a standard apartment. The unit is handed over furnished, styled and photographed."),
    ("Can I pay in instalments?", "Yes. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 payments with Tamara. 4-bedroom packages are reserved with an AED 50,000 deposit."),
    ("Do you furnish several units at once?", "Yes. We furnish batches of units for operators and landlords. Choose Batch Furnishing on the enquiry form and tell us how many units."),
])
page("/holiday-homes/", "Holiday Home Furnishing Dubai | DTCM-Ready | Nuwah Interiors",
     "Furnish a Dubai holiday home from 15 days: complete furniture packages from AED 16,000 with a household and DTCM add-on, styled and photographed for listing.",
"""<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Holiday homes · Short-term rentals</p>
      <h1 style="margin-bottom:18px">Holiday-home furnishing, ready to list from 15 days.</h1>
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
      desc="Furniture packages, renovation and holiday-home furnishing on Palm Jumeirah. Apartments and villas furnished from 15 days by Nuwah Interiors, from AED 16,000.",
      h1="Furnishing and fit-out on Palm Jumeirah.",
      p1="Palm Jumeirah is one of the strongest short-stay addresses in Dubai, and guests paying Palm rates expect the interior to match the view. We furnish apartments along the trunk and villas on the fronds as complete packages, styled and photographed at handover.",
      p2="Many Palm apartments are now well over a decade old. Where the unit needs more than furniture, the same team renovates kitchens, bathrooms, flooring and joinery before the furniture goes in.",
      cards=[("Sea-view apartments", "Premium and Lux tiers suit most Palm apartments: upgraded furniture grade, feature walls and lighting built around the view."),
             ("Older units", "Renovation and furnishing as one project, so a dated apartment is brought up to standard and let without a second contractor."),
             ("Holiday lets", "Household and DTCM add-on included on request, so the unit is ready for inspection and guests.")]),
 dict(slug="emaar-beachfront", name="Emaar Beachfront", photos=(33, 92, 71, 10),
      desc="Just received keys at Emaar Beachfront? Nuwah Interiors furnishes 1 to 4-bedroom apartments from 15 days, with complete packages and clear prices in AED.",
      h1="Furniture packages for Emaar Beachfront.",
      p1="Emaar Beachfront apartments are handed over unfurnished, and most owners want them earning quickly. We deliver the full set from 15 days after confirmation: beds, sofas, dining, curtains, lighting, artwork and styling.",
      p2="The towers are new, so most units need furniture and fitted joinery only. TV walls, wardrobes and consoles are built in our own factory and installed with the furniture.",
      cards=[("New handovers", "Book a site visit as soon as you have keys. We measure, confirm the tier and start production."),
             ("Short-term rentals", "Furnished to holiday-home standard, with the household add-on and photos ready for your listing."),
             ("Owner-occupied", "Prefer something more personal? Our design team can adapt a package or design the unit from scratch.")]),
 dict(slug="dubai-hills", name="Dubai Hills Estate", photos=(27, 94, 72, 20),
      desc="Furnishing and fit-out for Dubai Hills Estate apartments and villas. Complete furniture packages, bespoke joinery and renovation by Nuwah Interiors.",
      h1="Furnishing and fit-out in Dubai Hills Estate.",
      p1="Dubai Hills Estate is a family community of park-side apartments, townhouses and villas, with many owners living in the home themselves or letting long-term. We have furnished units here including at Park Point.",
      p2="For apartments, a package covers every room at a clear package price. For villas and townhouses we usually combine furniture with fitted joinery and selected fit-out works, quoted after a site visit.",
      cards=[("Apartments", "Studio to 3-bedroom packages in three tiers, delivered from 15 days after confirmation."),
             ("Villas and townhouses", "Wardrobes, TV walls, kitchens and loose furniture designed for the house and built in our own joinery."),
             ("Long-term lets", "Durable, neutral schemes in the Standard tier that photograph well and hold up between tenants.")]),
 dict(slug="downtown-dubai", name="Downtown Dubai", photos=(13, 56, 68, 14),
      desc="Furniture packages and interior fit-out for Downtown Dubai apartments. Nuwah Interiors has furnished units at Grande and Address Dubai Mall. Ready from 15 days.",
      h1="Furniture packages for Downtown Dubai.",
      p1="Downtown apartments compete on finish. Whether the unit is for short stays near Burj Khalifa and Dubai Mall or for your own use, the interior has to look the part in photos and in person.",
      p2="We have furnished apartments in Downtown including at <a href=\"/projects/grande-downtown/\">Grande</a> and Address Dubai Mall. Most owners here choose the Premium or Lux tier, with a feature wall and upgraded lighting.",
      cards=[("Premium and Lux tiers", "Higher furniture grade, richer finishes and a statement feature wall built in our factory."),
             ("Short stays", "Styled and photographed at handover, with the household and DTCM add-on available."),
             ("Refresh and renovate", "Painting, flooring, joinery and bathroom updates for units that need more than new furniture.")]),
 dict(slug="business-bay", name="Business Bay", photos=(7, 65, 76, 17),
      desc="Furnish a Business Bay studio or apartment from 15 days, or fit out an office. Furniture packages from AED 16,000 and commercial fit-out by Nuwah Interiors.",
      h1="Furnishing and fit-out in Business Bay.",
      p1="Business Bay is investor territory: studios and one-bedrooms bought to let, often as holiday homes. A complete package gets a unit furnished, styled and photographed from 15 days after confirmation, at a clear package price.",
      p2="We have furnished units here including at Merano Tower, and we also fit out offices: reception areas, meeting rooms, ceilings and joinery.",
      cards=[("Studios and 1-beds", "Standard packages from AED 16,000 for a studio and AED 22,000 for a one-bedroom."),
             ("Batch furnishing", "Several units in one building furnished together for operators and landlords."),
             ("Office fit-out", "Partitions, ceilings, reception and meeting-room joinery, built to drawing.")]),
 dict(slug="jvc", name="Jumeirah Village Circle (JVC)", photos=(90, 54, 78, 21),
      desc="Furniture packages for JVC studios and apartments from AED 16,000. Furnished, styled and ready to let from 15 days by Nuwah Interiors, with Tamara instalments.",
      h1="Furniture packages for JVC.",
      p1="Jumeirah Village Circle is one of the busiest rental communities in Dubai, with a steady flow of newly handed-over studios and one-bedrooms. For an investor here the numbers matter, so our packages have clear prices and are delivered from 15 days after confirmation.",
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
    page(path, "%s Furniture Packages & Fit-Out | Nuwah Interiors" % short, a["desc"],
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
    <div class="grid-3">
""" % a["photos"][0] + "\n".join('      <div class="card"><h3>%s</h3><p style="color:var(--ink-soft);font-size:15px;margin:0">%s</p></div>' % c for c in a["cards"]) + """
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
 dict(slug="lawnz-by-danube", name="Lawnz by Danube", place="Lawnz by Danube", kind="Furnished apartment interiors", shape="port",
      title="Lawnz by Danube Apartment Interiors | Nuwah Interiors",
      desc="Furnished interiors at Lawnz by Danube, Dubai: a teal and terracotta living room, a sage green bedroom and a blush bedroom by Nuwah Interiors.",
      h1="Colour, room by room, at Lawnz by Danube.",
      p=["Not every apartment has to be beige. The living room at Lawnz by Danube is led by a teal corner sofa with terracotta cushions and throws, next to a round dining table for four.",
         "The bedrooms each have their own accent. One is sage and olive green with a framed landscape over the bed. The other has a blush pink armchair, an arched mirror and globe wall lights. Brass-toned chandeliers tie the rooms together."],
      rooms="Living and dining, two bedroom schemes",
      pics=[("living-dining", "Living and dining", "Living and dining room with teal corner sofa, round table and brass-toned chandelier"),
            ("teal-sofa", "Living", "Teal corner sofa with terracotta throw facing a floating TV unit"),
            ("dining", "Dining", "Round dining table set for four with tulips and gold cutlery"),
            ("green-bedroom", "Green bedroom", "Bedroom with sage green wall, olive throw and framed landscape"),
            ("green-bedroom-wardrobe", "Green bedroom", "Green bedroom seen from the side, with white fitted wardrobe"),
            ("blush-bedroom", "Blush bedroom", "Bedroom with arched mirror, long floating console and patterned cushions")],
      more=("/packages/", "Furniture packages")),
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

def case_img(p, i, lazy=True):
    from PIL import Image
    f = "/assets/web/case-%s-%s" % (p["slug"], p["pics"][i][0])
    w, h = Image.open(os.path.join(root, f.strip("/").replace("/", os.sep) + ".webp")).size
    small = os.path.exists(os.path.join(root, f.strip("/").replace("/", os.sep) + "-800.webp"))
    srcset = ' srcset="%s-800.webp 800w, %s.webp %dw" sizes="(max-width: 820px) 92vw, 560px"' % (f, f, w) if small else ""
    return '<img src="%s.webp"%s width="%d" height="%d" alt="%s"%s />' % (f, srcset, w, h, html.escape(p["pics"][i][2], quote=True), ' loading="lazy"' if lazy else "")

def case_card(p):
    return '<a class="case-card" href="/projects/%s/"><figure>%s</figure><h3>%s</h3><p>%s</p></a>' % (p["slug"], case_img(p, 0), p["name"], p["kind"])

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

<section class="section-tight" style="background:var(--sand)">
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
    <p class="eyebrow">More projects</p>
    <div class="case-cards">
      """ + "\n      ".join(case_card(o) for o in others) + """
    </div>
  </div>
</section>

""" + cta("Have a space like this?", "Tell us the unit type and location. We'll come back with scope and a site visit."),
        case_crumbs([("Home", "/"), ("Projects", "/projects/"), (p["name"], path)]))

page("/projects/", "Interior Design Projects in Dubai | Nuwah Interiors",
     "A closer look at homes and an office delivered by Nuwah Interiors in Dubai, from Grande in Downtown and Belgravia Heights in JVC to a 6,000 sq ft office in Deira.",
"""<section class="section">
  <div class="wrap">
    <p class="eyebrow">Projects</p>
    <h1 style="margin-bottom:18px">A closer look at our work.</h1>
    <p class="lede" style="margin-bottom:36px">Five homes and one office, room by room. Every photo is from a project we delivered, and we never share a client's name or unit number.</p>
    <div class="case-cards">
      """ + "\n      ".join(case_card(p) for p in PROJECTS) + """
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
B1 = {"Standard": 22000, "Premium": 26000, "Lux": 38000}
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
aed = lambda n: "AED\u00a0{:,}".format(n)   # no line break inside a price
low, high = sum(b[1] for b in BASKET), sum(b[3] for b in BASKET)
about = lambda n: aed(int(round(n, -2)))
extras = sum(x[1] for x in B1_EXTRAS)

vis, ld = faq([
    ("How much does it cost to furnish a 1-bedroom apartment in Dubai?", "With a Nuwah package, from %s for the furniture, curtains, rugs, lighting and styling, or from %s with every appliance and household item added. Buying the main pieces yourself at IKEA comes to about %s to %s before delivery, assembly, artwork and appliances, at prices checked on %s." % (aed(B1["Standard"]), aed(B1["Standard"] + extras), about(low), about(high), GUIDE_CHECKED)),
    ("Is the TV included?", "The TV wall is included in every tier. The TV itself comes with the small appliances add-on, at %s for a 1-bedroom." % aed(B1_EXTRAS[0][1])),
    ("How long does it take?", "From 15 days after you confirm. Your delivery date is agreed once the scope is confirmed."),
    ("Can I pay in instalments?", "Yes. You can pay for a 1-bedroom package online in one go or split it in 2, 3 or 4 payments with Tamara, with no interest and no late fees. In 4 payments, Standard is %s each time." % aed(B1["Standard"] // 4)),
    ("Is VAT included?", "Yes. All our package prices include 5% VAT. Your final price is confirmed in your quotation after the site visit."),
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
     "What it costs to furnish a 1-bedroom apartment in Dubai: real package prices from %s, a priced shopping list for doing it yourself, and the extras to budget for." % aed(B1["Standard"]).replace("\u00a0", " "),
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
        <tr><th scope="row">Furniture</th><td>Standard grade</td><td>Premium grade</td><td>Premium grade</td></tr>
        <tr><th scope="row">Table tops</th><td>Wood or ceramic</td><td>High-end ceramic or wood veneer</td><td>Marble and micro-topping</td></tr>
        <tr><th scope="row">Living room wall</th><td>Joinery with LED lighting</td><td>Joinery with LED lighting</td><td>Joinery with LED lighting</td></tr>
        <tr><th scope="row">Behind the bed</th><td>Artwork</td><td>PVC panelling</td><td>Wood and PVC panelling</td></tr>
        <tr><th scope="row">Bedroom console</th><td>Ready-made</td><td>Designed for the room</td><td>Designed for the room, all wood</td></tr>
      </tbody>
    </table></div>
    <p class="ghint">Premium is """ + aed(B1["Premium"] - B1["Standard"]) + """ more than Standard and changes the furniture grade, the bed wall and the console. For most 1-bedrooms, that is the upgrade to look at first. Your final price is confirmed in your quotation after the site visit.</p>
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
      <p style="margin-top:18px">Our answers: yes, all of them, a pillow-top spring mattress, one year on everything we supply, and from 15 days after you confirm.</p>
    </div>
    <div>
""" + vis + """
    </div>
  </div>
</section>

""" + cta('Want a price for your <span class="nb">1-bedroom</span>?', "Tell us the building and what you plan to do with the unit. We'll recommend a tier and arrange a site visit.").replace('href="/enquire/"', 'href="/enquire/?unit=b1"'),
     ld + guide_article() + case_crumbs([("Home", "/"), ("1-bedroom cost guide", GUIDE)]))

# ───────────────────────── 6. legal pages ─────────────────────────
UPDATED = "24 December 2026"
UPDATED_ON = {"/privacy/": "26 December 2026", "/terms/": "28 December 2026", "/refunds/": "28 December 2026"}   # pages changed since then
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
      <li><strong>Website use.</strong> We use Google Analytics cookies to collect general information about how visitors use the site, such as pages viewed, buttons tapped and forms started, together with device and browser type, approximate location and how you reached the site. We collect only what we need to improve your experience and measure our advertising.</li>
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
    <p>Only the providers we need to run the service: Google (email, storage and analytics), Tamara and Stripe (payments), WhatsApp when you choose to message us there, and our own site and delivery teams. Some of these providers process data outside the UAE. We may also disclose data where UAE law requires it.</p>
    <h2>How long we keep it</h2>
    <p>Enquiries are kept for as long as we need them to follow up with you. Project, booking and payment records are kept for as long as UAE accounting and tax rules require.</p>
    <h2>Cookies</h2>
    <p>The site uses Google Analytics cookies to understand how it is used, improve your experience and measure advertising. Your browser also remembers how you reached the site for up to 30 days. You can block or delete cookies and this note in your browser settings and the site will still work.</p>
    <h2>Your choices</h2>
    <p>You can ask for a copy of the data we hold about you, ask us to correct or delete it, or ask us to stop contacting you. Email <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a> or call <a href="tel:+971505330132">+971 50 533 0132</a>. We handle personal data in line with UAE Federal Decree-Law No. 45 of 2021 on the Protection of Personal Data.</p>
    <h2>Changes</h2>
    <p>If this policy changes, the new version is published on this page with a new date.</p>""")

legal("/terms/", "Terms & Conditions | Nuwah Interiors", "Terms for using nuwahinteriors.ae and for booking a Nuwah Interiors furniture package online: prices, payment, final quotation and cancellations.", "Terms and conditions", """
    <p>These terms apply to the website nuwahinteriors.ae and to furniture packages booked through it. The website is operated by Nuwah Technical Services L.L.C, trading as Nuwah Interiors, Business Bay, Dubai, United Arab Emirates (Dubai trade licence no. 1400768). Fit-out and bespoke projects are governed by the quotation or contract signed for that project.</p>
    <h2>Prices and packages</h2>
    <p>Prices are in UAE dirhams and include 5% VAT. Package prices on the website are indicative and secure your production slot; the final figure is confirmed in your quotation after the site visit. Appliances, household items and any fit-out works are quoted separately. Photos show completed Nuwah projects; the items for your unit are confirmed in your quotation.</p>
    <h2>Booking and payment</h2>
    <p>There are two ways to pay for a package: online, or in cash.</p>
    <p><strong>In cash.</strong> 90% of the price is paid upfront and the remaining 10% on completion, unless you and Nuwah have agreed otherwise.</p>
    <p><strong>Online, studio to 3-bedroom packages</strong> are paid in full when you book. Through Tamara, your payment plan (split in 2, 3 or 4, or pay in full) is an agreement between you and Tamara, and Nuwah is paid by Tamara; Tamara authorises the amount when you book and it is captured when your package is handed over. By card, Visa, Mastercard, Apple Pay or Google Pay are processed by Stripe and the amount is charged when you book. Nuwah never sees your card details. The 3-bedroom Lux package is above Tamara's limit for a single order, so through Tamara it is reserved with a 10% deposit; by card it can be paid in full.</p>
    <p><strong>Online, 4-bedroom packages</strong> are reserved with an AED 50,000 deposit, paid through Tamara or by card. The deposit reserves your package and the production slot that follows your site visit, and is deducted in full from the package price. The balance is invoiced directly and is due before delivery and installation. The same applies to any smaller package reserved with a deposit.</p>
    <p>Tamara approval is at Tamara's discretion and is available to customers in the UAE.</p>
    <h2>Final price</h2>
    <p>If the quotation after the site visit is lower than the amount you booked at, we capture less from Tamara or refund the difference to your card. If it is higher, the difference is settled before handover through our <a href="/book/pay/">payment page</a> or by invoice.</p>
    <h2>Delivery</h2>
    <p>Our turnaround starts from 15 days after confirmation for a standard apartment. Your delivery date is agreed once the scope is confirmed. Delivery dates depend on access to the unit and the building's move-in and delivery rules.</p>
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
    <h2>If the final price is lower</h2>
    <p>If your quotation after the site visit is lower than the amount you booked at, we capture less from Tamara or refund the difference to your card.</p>
    <h2>How refunds are paid</h2>
    <p>Refunds go back the way you paid: released or refunded through Tamara, or returned to your card. How long the money takes to appear depends on Tamara or your card issuer.</p>
    <h2>How to cancel</h2>
    <p>Email <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a> with your name and the phone number used for the booking, or call <a href="tel:+971505330132">+971 50 533 0132</a>.</p>""")

# ───────────────────────── 7. sitemap ─────────────────────────
old_dates = dict(re.findall(r"<loc>https://nuwahinteriors\.ae(/[^<]*)</loc><lastmod>([^<]+)</lastmod>", rd("sitemap.xml")))
urls = [("/", "1.0"), ("/packages/", "0.9"), ("/book/", "0.8"), ("/holiday-homes/", "0.8"), ("/fit-out/", "0.8"), ("/portfolio/", "0.8"),
        ("/enquire/", "0.8"), ("/joinery/", "0.7"), ("/areas/", "0.6")] + [("/areas/%s/" % a["slug"], "0.7") for a in AREAS] + \
       [("/projects/", "0.7")] + [("/projects/%s/" % p["slug"], "0.6") for p in PROJECTS] + \
       [(GUIDE, "0.8"), ("/about/", "0.6"), ("/privacy/", "0.2"), ("/terms/", "0.2"), ("/refunds/", "0.2")]
changed = {"/terms/", "/refunds/", "/book/"}   # pages whose visible content changed in this pass get today's date, the rest keep theirs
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
