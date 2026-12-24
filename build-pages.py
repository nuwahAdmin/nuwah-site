"""Nuwah Interiors - shared footer, WhatsApp button, and the generated pages
(fit-out, holiday homes, areas, privacy, terms, refunds).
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

WA = "https://wa.me/971505330132?text=Hi%20Nuwah%2C%20I%27d%20like%20to%20furnish%20my%20unit."

FOOTER = """<footer class="footer">
  <div class="wrap">
    <div><a class="wordmark" href="/">Nuwah<small>Interiors</small></a><p style="margin-top:16px">Interior design, fit-out and furniture packages for homes and holiday rentals. Dubai, UAE.</p></div>
    <div><div class="fh">Explore</div><a href="/packages/">Packages</a><a href="/fit-out/">Fit-out</a><a href="/holiday-homes/">Holiday homes</a><a href="/areas/">Areas we cover</a><a href="/portfolio/">Portfolio</a><a href="/joinery/">Joinery</a><a href="/about/">About</a></div>
    <div><div class="fh">Contact</div><a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a><a href="tel:+971505330132">+971 50 533 0132</a><a href="/enquire/">Enquiry form</a><a href="https://www.instagram.com/nuwah.interiors/" target="_blank" rel="noopener">Instagram @nuwah.interiors</a></div>
    <div class="copy"><span>© 2026 Nuwah Interiors · Nuwah Technical Services L.L.C · Business Bay, Dubai, UAE</span><span class="legal"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/refunds/">Refunds</a></span></div>
  </div>
</footer>"""

FLOAT = """<a class="wa-float" href="%s" target="_blank" rel="noopener" aria-label="Message Nuwah Interiors on WhatsApp" onclick="window.gtag&&gtag('event','whatsapp_click',{placement:'float'})"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 3C6.9 3 3 6.6 3 11.2c0 1.7.6 3.3 1.5 4.6L3.4 20.6l5-1.3c1.1.5 2.3.7 3.6.7 5.1 0 9-3.6 9-8.4S17.1 3 12 3z"/></svg><span>WhatsApp us</span></a>""" % WA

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
    if rel.replace("\\", "/") == "enquire/index.html" and "consent" not in h:
        h = h.replace('<p class="error" id="error">', '<p class="hint consent" style="margin:14px 0 0">By sending this form you agree to our <a href="/privacy/">privacy policy</a>. We use your details only to reply to your enquiry.</p>\n          <p class="error" id="error">', 1)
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
    ("Do you take commercial projects?", "Yes. We fit out offices and hospitality spaces as well as homes, including a 6,000 sq ft office in Deira."),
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
    <div class="img"><img src="/assets/web/work-46-800.webp" alt="Furnished studio bedroom prepared for holiday letting by Nuwah Interiors" /></div>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <p class="eyebrow">What you get</p>
    <h2 style="margin-bottom:28px">Everything a guest-ready unit needs.</h2>
    <div class="grid-3">
      <div class="card"><h3>Complete furniture</h3><ul><li>Bed, mattress and linen</li><li>Sofa and dining</li><li>Curtains and carpet</li><li>Lighting, artwork and styling</li></ul></div>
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
      """ + photo(8, "Living room furnished for a holiday rental by Nuwah Interiors") + photo(52, "Bedroom furnished for a holiday rental by Nuwah Interiors") + photo(70, "Dining area and kitchen furnished by Nuwah Interiors") + """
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
 dict(slug="palm-jumeirah", name="Palm Jumeirah", photos=(5, 47, 67),
      desc="Furniture packages, renovation and holiday-home furnishing on Palm Jumeirah. Apartments and villas furnished from 15 days by Nuwah Interiors, from AED 16,000.",
      h1="Furnishing and fit-out on Palm Jumeirah.",
      p1="Palm Jumeirah is one of the strongest short-stay addresses in Dubai, and guests paying Palm rates expect the interior to match the view. We furnish apartments along the trunk and villas on the fronds as complete packages, styled and photographed at handover.",
      p2="Many Palm apartments are now well over a decade old. Where the unit needs more than furniture, the same team renovates kitchens, bathrooms, flooring and joinery before the furniture goes in.",
      cards=[("Sea-view apartments", "Premium and Lux tiers suit most Palm apartments: upgraded furniture grade, feature walls and lighting built around the view."),
             ("Older units", "Renovation and furnishing as one project, so a dated apartment is brought up to standard and let without a second contractor."),
             ("Holiday lets", "Household and DTCM add-on included on request, so the unit is ready for inspection and guests.")]),
 dict(slug="emaar-beachfront", name="Emaar Beachfront", photos=(9, 49, 69),
      desc="Just received keys at Emaar Beachfront? Nuwah Interiors furnishes 1 to 4-bedroom apartments from 15 days, with complete packages and clear prices in AED.",
      h1="Furniture packages for Emaar Beachfront.",
      p1="Emaar Beachfront apartments are handed over unfurnished, and most owners want them earning quickly. We deliver the full set from 15 days after confirmation: beds, sofas, dining, curtains, lighting, artwork and styling.",
      p2="The towers are new, so most units need furniture and fitted joinery only. TV walls, wardrobes and consoles are built in our own factory and installed with the furniture.",
      cards=[("New handovers", "Book a site visit as soon as you have keys. We measure, confirm the tier and start production."),
             ("Short-term rentals", "Furnished to holiday-home standard, with the household add-on and photos ready for your listing."),
             ("Owner-occupied", "Prefer something more personal? Our design team can adapt a package or design the unit from scratch.")]),
 dict(slug="dubai-hills", name="Dubai Hills Estate", photos=(11, 53, 72),
      desc="Furnishing and fit-out for Dubai Hills Estate apartments and villas. Complete furniture packages, bespoke joinery and renovation by Nuwah Interiors.",
      h1="Furnishing and fit-out in Dubai Hills Estate.",
      p1="Dubai Hills Estate is a family community of park-side apartments, townhouses and villas, with many owners living in the home themselves or letting long-term. We have furnished units here including at Park Point.",
      p2="For apartments, a package covers every room at a clear package price. For villas and townhouses we usually combine furniture with fitted joinery and selected fit-out works, quoted after a site visit.",
      cards=[("Apartments", "Studio to 3-bedroom packages in three tiers, delivered from 15 days after confirmation."),
             ("Villas and townhouses", "Wardrobes, TV walls, kitchens and loose furniture designed for the house and built in our own joinery."),
             ("Long-term lets", "Durable, neutral schemes in the Standard tier that photograph well and hold up between tenants.")]),
 dict(slug="downtown-dubai", name="Downtown Dubai", photos=(13, 55, 74),
      desc="Furniture packages and interior fit-out for Downtown Dubai apartments. Nuwah Interiors has furnished units at Grande and Address Dubai Mall. Ready from 15 days.",
      h1="Furniture packages for Downtown Dubai.",
      p1="Downtown apartments compete on finish. Whether the unit is for short stays near Burj Khalifa and Dubai Mall or for your own use, the interior has to look the part in photos and in person.",
      p2="We have furnished apartments in Downtown including at Grande and Address Dubai Mall. Most owners here choose the Premium or Lux tier, with a feature wall and upgraded lighting.",
      cards=[("Premium and Lux tiers", "Higher furniture grade, richer finishes and a statement feature wall built in our factory."),
             ("Short stays", "Styled and photographed at handover, with the household and DTCM add-on available."),
             ("Refresh and renovate", "Painting, flooring, joinery and bathroom updates for units that need more than new furniture.")]),
 dict(slug="business-bay", name="Business Bay", photos=(16, 57, 76),
      desc="Furnish a Business Bay studio or apartment from 15 days, or fit out an office. Furniture packages from AED 16,000 and commercial fit-out by Nuwah Interiors.",
      h1="Furnishing and fit-out in Business Bay.",
      p1="Business Bay is investor territory: studios and one-bedrooms bought to let, often as holiday homes. A complete package gets a unit furnished, styled and photographed from 15 days after confirmation, at a clear package price.",
      p2="We have furnished units here including at Merano Tower, and we also fit out offices: reception areas, meeting rooms, ceilings and joinery.",
      cards=[("Studios and 1-beds", "Standard packages from AED 16,000 for a studio and AED 22,000 for a one-bedroom."),
             ("Batch furnishing", "Several units in one building furnished together for operators and landlords."),
             ("Office fit-out", "Partitions, ceilings, reception and meeting-room joinery, built to drawing.")]),
 dict(slug="jvc", name="Jumeirah Village Circle (JVC)", photos=(18, 59, 78),
      desc="Furniture packages for JVC studios and apartments from AED 16,000. Furnished, styled and ready to let from 15 days by Nuwah Interiors, with Tamara instalments.",
      h1="Furniture packages for JVC.",
      p1="Jumeirah Village Circle is one of the busiest rental communities in Dubai, with a steady flow of newly handed-over studios and one-bedrooms. For an investor here the numbers matter, so our packages have clear prices and are delivered from 15 days after confirmation.",
      p2="We have furnished units in JVC including at Belgravia Heights. Studio to 3-bedroom packages can be paid online in one go or split in 2, 3 or 4 with Tamara.",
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
      """ + photo(a["photos"][1], "Bedroom furnished by Nuwah Interiors") + photo(a["photos"][2], "Dining area and kitchen furnished by Nuwah Interiors") + photo(a["photos"][0] + 1, "Living room furnished by Nuwah Interiors") + """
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

# ───────────────────────── 6. legal pages ─────────────────────────
UPDATED = "24 December 2026"
def legal(path, title, desc, h1, body):
    page(path, title, desc, """<section class="section still">
  <div class="wrap prose">
    <p class="eyebrow">Legal</p>
    <h1 style="margin-bottom:14px">%s</h1>
    <p class="hint">Last updated %s</p>
%s
    <p class="hint" style="margin-top:36px"><a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/refunds/">Refunds</a></p>
  </div>
</section>""" % (h1, UPDATED, body))

legal("/privacy/", "Privacy Policy | Nuwah Interiors", "How Nuwah Interiors collects, uses and protects the personal details you share through our website, enquiry form, bookings and payments.", "Privacy policy", """
    <p>This policy explains what personal data Nuwah Interiors collects through nuwahinteriors.ae, why, and what you can ask us to do with it. Nuwah Interiors is the trading name of Nuwah Technical Services L.L.C, Business Bay, Dubai, United Arab Emirates ("Nuwah", "we").</p>
    <h2>What we collect</h2>
    <ul>
      <li><strong>Enquiries.</strong> Your name, contact number, email if you give it, unit type, location and anything you write in the message.</li>
      <li><strong>Bookings and payments.</strong> Your name, phone, email, area and address of the unit, the package chosen, notes, and the status and reference of your payment. Card details are entered with Stripe or Tamara and never reach Nuwah.</li>
      <li><strong>Messages.</strong> What you send us by WhatsApp, phone or email.</li>
      <li><strong>Website use.</strong> Google Analytics records pages visited, device and browser type, approximate location and how you reached the site, using cookies.</li>
    </ul>
    <h2>How we use it</h2>
    <ul>
      <li>To reply to your enquiry, arrange a site visit and prepare a quotation.</li>
      <li>To process your booking, payment, delivery and any refund.</li>
      <li>To keep the accounting and tax records the law requires.</li>
      <li>To understand how the website is used and measure our advertising.</li>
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
    <p>The site uses Google Analytics cookies to count visits and measure advertising. You can block or delete cookies in your browser settings and the site will still work.</p>
    <h2>Your choices</h2>
    <p>You can ask for a copy of the data we hold about you, ask us to correct or delete it, or ask us to stop contacting you. Email <a href="mailto:info@nuwahinteriors.ae">info@nuwahinteriors.ae</a> or call <a href="tel:+971505330132">+971 50 533 0132</a>. We handle personal data in line with UAE Federal Decree-Law No. 45 of 2021 on the Protection of Personal Data.</p>
    <h2>Changes</h2>
    <p>If this policy changes, the new version is published on this page with a new date.</p>""")

legal("/terms/", "Terms & Conditions | Nuwah Interiors", "Terms for using nuwahinteriors.ae and for booking a Nuwah Interiors furniture package online: prices, payment, final quotation and cancellations.", "Terms and conditions", """
    <p>These terms apply to the website nuwahinteriors.ae and to furniture packages booked through it. The website is operated by Nuwah Technical Services L.L.C, trading as Nuwah Interiors, Business Bay, Dubai, United Arab Emirates. Fit-out and bespoke projects are governed by the quotation or contract signed for that project.</p>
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
    <h2>Before the site visit</h2>
    <p>If you cancel in writing before the site visit, everything you paid is refunded.</p>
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
       [("/about/", "0.6"), ("/privacy/", "0.2"), ("/terms/", "0.2"), ("/refunds/", "0.2")]
keep = {"/book/"}   # pages whose visible content did not change in this pass keep their date
wr("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
   "  <url><loc>https://nuwahinteriors.ae%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n" % (u, old_dates.get(u, today) if u in keep else today, p) for u, p in urls) + "</urlset>\n")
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
