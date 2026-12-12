import os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def s(name, cls=""):
    t = open(os.path.join(ROOT, 'svg', name)).read().strip()
    t = re.sub(r'<title>.*?</title>', '', t)
    return t.replace('<svg ', f'<svg class="{cls}" ', 1) if cls else t
PINE, CLAY, PAPER, MIST, INK = '#12352E', '#E08A62', '#F5F0E6', '#DCE5DF', '#141414'

research = [
 ("Airbnb (Bélo, 2014)", "DesignStudio. Trade press credits the 2014 identity to DesignStudio; the brief points to Further's case study, which I could not open.",
  "A symbol simple enough that 'anyone can draw' it, built to work beyond language (James Greenfield, quoted by Dezeen/Design Week). Combines person, pin, heart and the letter A.",
  "Recognition comes from one continuous loop that also reads as an A, sitting beside a soft, rounded wordmark. [interpretation]",
  "A mark simple enough to sketch from memory travels across languages.",
  "The single-loop symbol and the coral-pink field; any loop-into-pin construction.",
  [("Dezeen, 2014", "https://www.dezeen.com/2014/07/16/airbnb-rebrand-designstudio/"), ("Design Week, 2014", "https://www.designweek.co.uk/issues/july-2014/designstudio-creates-symbol-of-belonging-for-airbnb-rebrand/")]),
 ("GetYourGuide", "The further.group site lists a GetYourGuide case study (page not loaded); 2018 trade press credits DesignStudio. Later work is described as a linear 'pathfinder' language.",
  "Search summary of Further's page: 'energetic and colourful, playing with sequences to visualise fun ways of getting from A–B'. The 2018 wordmark's 'playful lines twist and turn' (The Drum).",
  "Journey lines as a system device rather than inside the logo. [interpretation]",
  "Movement can live in the brand system, so the logo itself can stay calm.",
  "Route lines that twist through letters; the warm red-orange field.",
  [("Further case study", "https://www.further.group/work/getyourguide"), ("The Drum, 2018", "https://www.thedrum.com/news/2018/06/19/getyourguide-launch-new-brand-identity-designstudio")]),
 ("Expedia Group (corporate)", "Pentagram, led by Paula Scher; custom typeface Expedia Group Display with Jeremy Mickel. Corporate identity, separate from the consumer Expedia app.",
  "A lowercase 'e' drawn as an 'aerodynamic letterform with a tapered eye and flat-cut terminal', so the company can 'own the e' across communications.",
  "The identity's character sits in one owned letter, carried through a whole typeface.",
  "One distinctive letter, drawn with conviction, can carry a whole identity. This is the closest strategic parallel to Direction A.",
  "The tapered 'e' and its flat-cut terminal. EXPLOZA's intervention is placed on the O, with a different construction.",
  [("Pentagram", "https://www.pentagram.com/work/expedia-group"), ("It's Nice That", "https://www.itsnicethat.com/news/paula-scher-pentagram-new-york-expedia-group-graphic-design-270318"), ("Typeroom", "https://www.typeroom.eu/content/expedia-group-owns-lowercase-e-pentagrams-help")]),
 ("Expedia (consumer)", "2021 brand repositioning ('It matters who you travel with'), covering its app and 70+ sites. A 2023 change from plane to upward-arrow icon appears only on a fan-edited wiki: unverified.",
  "The documented intent is positioning and product, not artwork: becoming a 'companion' to travellers.",
  "A compact square icon does the work in app stores; the wordmark carries the name. [interpretation]",
  "Plan the compact mark and the wordmark as two parts of one system from day one.",
  "Aircraft and arrow icons, and the navy-and-yellow pairing.",
  [("PhocusWire, 2021", "https://www.phocuswire.com/expedia-unveils-rebrand-in-push-to-capture-travel-demand"), ("Hospitality Net", "https://www.hospitalitynet.org/news/4104011.html")]),
 ("Skyscanner (2019)", "Koto, rolled out 24 Sept 2019 across 52 markets. Replaced the cloud with a sunrise symbol and a new typeface.",
  "'It embodies the optimism of a sunrise.' The redesign was meant to work better on mobile, where about 60% of users met the brand (Marketing Week/Koto).",
  "Small-screen performance drove the choice of symbol.",
  "Design the compact mark for the phone first.",
  "The sunrise arc. This is why EXPLOZA's O is never split into two colours: green and clay halves read as a sunrise.",
  [("It's Nice That", "https://www.itsnicethat.com/articles/koto-skyscanner-rebrand-graphic-design-021019"), ("Marketing Week", "https://www.marketingweek.com/skyscanner-rebrand/"), ("Design Week", "https://www.designweek.co.uk/skyscanner-rebrand/")]),
 ("Intrepid Travel (2021)", "SouthSouthWest (Melbourne), Oct 2021, its first rebrand in 15+ years.",
  "An evolution rather than a reinvention: the name moved out of the circular device and the red was softened (Travel Weekly).",
  "Continuity: years of recognition kept, with the clarity improved.",
  "Build something that can evolve. Simple constructions age well.",
  "The circular badge with a separate name and the signature red.",
  [("Mumbrella", "https://mumbrella.com.au/intrepid-travel-rebrands-including-new-logo-via-southsouthwest-708498"), ("Travel Weekly AU", "https://travelweekly.com.au/intrepid-travel-unveils-first-rebrand-in-more-than-15-years/")]),
 ("Booking.com", "Wordmark-only primary logo; a separate 'B.' app icon. Only secondary sources were found (colours conflict between them); the official media room was not readable here.",
  "No designer statement found.",
  "Pure name recognition, with a strong, consistent colour. [interpretation]",
  "A wordmark-led brand needs a planned compact form for small spaces.",
  "The bold navy wordmark and 'letter + dot' icon.",
  [("Booking Holdings media room", "https://www.bookingholdings.com/media-room/")]),
]

scores = [  # fit, distinct, name, craft, small, onecolour, flex, balance
 ("A · The forward O", [5,4,5,4,4,5,4,5]),
 ("B · Overlap window", [3,2,3,4,5,4,4,3]),
 ("C · The corner", [3,2,3,3,4,5,3,3]),
]
crit = ["Fit with brief","Distinct in travel","Name recognition","Craft","Small sizes","One colour","Flexibility","Curiosity + confidence"]

def dots(n): return '<span class="dots">' + ''.join(f'<i class="{"on" if i<n else ""}"></i>' for i in range(5)) + f'</span><span class="sr">{n} of 5</span>'

concepts = [
 ("A", "The forward O", "concept-a-forward-o.svg", None,
  "The name carries the idea: one letter changes its point of view, and the word around it stays steady.",
  "A custom geometric sans with wide, even proportions. Stems are 17 units on a 100-unit cap height, horizontals optically thinner at 15. The O is a ring cut on a horizontal line just above centre (44% of cap height) with a 5-unit gap. Only the upper half slides 8 units forward, in the reading direction. The lower half stays where it is, on the baseline.",
  "The stepped O. It's the only modified letter, so it shows at a glance and the word still reads instantly.",
  "It puts discovery (the view moves ahead) and reassurance (the footing stays put) in a single letter, without a globe, plane or pin. And it makes the name itself the asset.",
  "Custom capitals. X, Z and A share a forward diagonal rhythm; E, L and P carry the calm horizontals and verticals.",
  "One colour first: deep pine. Clay, paper and mist support it in the wider system.",
  "Website header, signage, documents. The O alone works as an app and social icon.",
  "The cut O on its own can recall a refresh icon or a stencil letter at icon sizes. That needs a dedicated small-size cut and careful use."),
 ("B", "Overlap window", "concept-b-overlap-window.svg", "concept-b-mark.svg",
  "Two views overlap, and where they meet a new opening appears.",
  "Two equal rounded squares (corner radius about 37% of the side), offset on the diagonal by 30/70 of their size. The overlap is cut out (even-odd fill), leaving a window with soft corners. The symbol sits beside an unmodified wordmark with wider tracking.",
  "The negative-space window where the two forms cross.",
  "It reads as an opening into something new, works as a solid shape at 16 px, and needs no literal travel imagery.",
  "The same custom capitals with a plain O; the symbol carries the personality.",
  "Pine symbol and wordmark; clay could fill one of the two squares in secondary uses.",
  "App icon, social avatar, pattern system.",
  "Overlapping-tile symbols are common in software and collaboration brands. Recognition depends on the symbol, not the name."),
 ("C", "The corner", "concept-c-the-corner.svg", "concept-c-mark.svg",
  "A journey is the moment you turn a corner.",
  "One broad band (36% of its height thick) runs flat from the left, then turns down through a single quarter-round (outer radius 60, inner 24) and ends in a square cut. It's heavy, grounded and has exactly one turn.",
  "The single generous outer curve set against square ends.",
  "Movement with purpose: one decisive turn, with no swoosh, ribbon or plane tail.",
  "The same plain capitals; the mark adds the energy.",
  "Pine, with clay as an active accent for campaigns.",
  "Signage and large-format graphics, where the bold form has room.",
  "On its own the shape is generic: it can read as a bracket, a pipe or a lowercase r. It's also the least connected to the name."),
]

def concept_html(c):
    k, name, lock, mark, idea, constr, detail, why, typo, colour, best, weak = c
    m = f'<div class="art sq">{s(mark)}</div>' if mark else f'<div class="art sq">{s("exploza-mark-black.svg")}</div>'
    rows = [("Central idea", idea), ("Construction", constr), ("Recognisable detail", detail), ("Why it suits EXPLOZA", why),
            ("Typography", typo), ("Colour direction", colour), ("Best application", best), ("Main weakness", weak)]
    return f'''<article class="concept"><h3>Direction {k}: {name}</h3>
<div class="artrow"><div class="art wide">{s(lock)}</div>{m}</div>
<dl>{''.join(f"<dt>{a}</dt><dd>{b}</dd>" for a,b in rows)}</dl></article>'''

def research_html():
    out = []
    for name, version, intent, interp, lesson, avoid, links in research:
        out.append(f'''<tr><td><b>{name}</b><br><small>{version}</small></td><td>{intent}</td><td>{interp}</td><td>{lesson}</td><td>{avoid}</td>
<td>{"<br>".join(f'<a href="{u}">{html.escape(t)}</a>' for t,u in links)}</td></tr>''')
    return ''.join(out)

score_html = '<table class="score"><thead><tr><th>Criterion</th>' + ''.join(f'<th>{n}</th>' for n,_ in scores) + '</tr></thead><tbody>' + \
    ''.join(f'<tr><td>{c}</td>' + ''.join(f'<td>{dots(v[i])}</td>' for _,v in scores) + '</tr>' for i,c in enumerate(crit)) + '</tbody></table>'

checks = [
 ("A. Name check", "Performed", "Every letter is unambiguous; the O stays an O. I rendered the wordmark at 72, 96, 120, 160 and 220 px wide at 1× pixel density. It reads from 72 px, where the cut softens but the letter is still clear, and is crisp from 96 px."),
 ("B. Brand specificity", "Judgement", "The intervention sits on a letter of this name, not on a travel symbol. Another company can't use the O without spelling a word with an O, and even then the construction is specific."),
 ("C. One colour", "Performed", "Drawn and checked in solid black first. The idea is a shape, not a colour."),
 ("D. Reverse", "Performed", "Rendered in white on pine and on near-black. The 5-unit gap stays open at header sizes."),
 ("E. Small size", "Performed", "Compact mark rendered at 16, 24, 32 and 48 px. The standard cut loses its step below 32 px, so I drew a small-size cut (11-unit gap, 13-unit slide, heavier ring) that holds at 16 and 24 px."),
 ("F. Practical", "Simulated", "Flat mock-ups below: header, social, chat avatar, itinerary, card, sign, luggage tag, ad, app icon. No print or physical tests were made."),
 ("G. Similarity", "Partial", "Compared against the researched identities and common icon conventions; findings and revisions are listed below. No trademark search was done."),
 ("H. Explanation", "Judgement", "Without the story, it reads as a confident wordmark with one surprising, well-made letter. The story adds meaning but isn't needed for it to work."),
]

similar = [
 ("Sunrise / horizon symbols (e.g. Skyscanner)", "A clay top half over a pine bowl read as a sunrise.", "Revised: the logo is always one colour. Clay never splits the O."),
 ("Refresh / sync icons", "My first cut was vertical with opposite shifts, giving 180° rotational symmetry. That read as a reload arrow.", "Revised: a horizontal cut, with only the top half moving, so there's no rotational symmetry. Some risk remains at icon size; avoid placing the mark next to UI controls."),
 ("Stencil typefaces", "A cut letter can look like a stencil font.", "Mitigated: only one letter is cut, and its halves are offset, not just separated."),
 ("Expedia Group 'own the e'", "Same strategy: one owned letter.", "Different letter, construction and meaning. No change needed."),
 ("Explora Journeys / 'Exploreza' template", "Search found these similar names; no company named EXPLOZA was found.", "Naming proximity is a legal question, not a design one. I couldn't inspect their logos; compare before adoption."),
]

apps = f'''
<div class="apps">
 <figure class="app web"><div class="hdr"><span class="hl">{s("exploza-wordmark-pine.svg")}</span><nav>Explore<span>Plan</span><span>About</span><span>Contact</span></nav></div><div class="heroblank"></div><figcaption>Website header, wordmark 28 px tall</figcaption></figure>
 <figure class="app social"><div class="circle">{s("exploza-avatar.svg")}</div><div class="who"><b>EXPLOZA</b><small>Profile name (sample)</small></div><figcaption>Social profile image (circular crop)</figcaption></figure>
 <figure class="app chat"><div class="row"><div class="circle sm">{s("exploza-icon-small.svg")}</div><div><b>EXPLOZA</b><small>Sample message preview</small></div></div><div class="row"><div class="circle sm" style="background:#ccc"></div><div><b>Contact</b><small>Sample</small></div></div><figcaption>Chat-app business avatar, 40 px, small-size cut</figcaption></figure>
 <figure class="app doc"><div class="page"><div class="dh">{s("exploza-travels-horizontal-pine.svg")}</div><h4>Travel proposal</h4><p class="ph">Prepared for: client name</p><div class="ln"></div><div class="ln s"></div><div class="ln"></div><div class="ln s"></div></div><figcaption>Itinerary / proposal document (sample content)</figcaption></figure>
 <figure class="app cards"><div class="card front">{s("exploza-wordmark-white.svg")}</div><div class="card back"><div class="bm">{s("exploza-mark-pine.svg")}</div><p><b>Name Surname</b><br>Role<br><br>phone · email · web</p></div><figcaption>Business card, 85 × 55 mm, front and back (sample details)</figcaption></figure>
 <figure class="app sign"><div class="fascia">{s("exploza-wordmark-white.svg")}</div><figcaption>Office signage, flat elevation</figcaption></figure>
 <figure class="app tag"><div class="lt"><div class="hole"></div><div class="tm">{s("exploza-mark-white.svg")}</div><div class="tl"><span></span><span></span><span></span></div></div><figcaption>Luggage tag</figcaption></figure>
 <figure class="app ad"><div class="sq1"><p>Sample headline for a campaign</p><div class="aw">{s("exploza-wordmark-white.svg")}</div></div><figcaption>Digital ad, 1:1 (placeholder copy)</figcaption></figure>
 <figure class="app icon"><div class="ic">{s("exploza-app-icon.svg")}</div><div class="ics">{"".join(f'<span style="width:{n}px;display:block">{s("exploza-icon-small.svg")}</span>' for n in (32,24,16))}</div><figcaption>Possible app icon; 32, 24 and 16 px use the small-size cut</figcaption></figure>
</div>'''

prompt = ("A flat vector logo on a plain white background, centred with generous margins. The logo is the single word EXPLOZA "
"in custom uppercase sans-serif capitals, spelled exactly E-X-P-L-O-Z-A, set in one solid colour, deep pine green #12352E. "
"The letters are geometric but warm, with wide, even proportions and a confident, medium-bold weight: vertical stems about 17% of the cap height, "
"horizontal strokes slightly thinner at about 15%, flat square terminals, no serifs, no slant. The E has three arms, the middle one slightly shorter; "
"the P has a round, generous bowl that closes at just under 60% of the cap height; the L has a long foot; the X, Z and A share a forward diagonal rhythm; "
"the A has a narrow flat apex and a crossbar placed low, at about 63% of the cap height. The O is the only modified letter: a slightly upright ring of the same "
"stroke weight, cut cleanly on a horizontal line just above its middle, with a thin gap between the halves about 5% of the cap height. The upper half "
"of the ring is shifted to the right by about 8% of the cap height, while the lower half stays in place on the baseline, so the O shows a small, crisp step on "
"both sides. Even, carefully balanced letter spacing, slightly open for capitals. Nothing else in the image: no symbol, no tagline, no extra words, no "
"shadow, gradient, texture, outline, 3D effect, mockup or background scene.")

page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXPLOZA identity</title>
<meta name="claude:search" content="A brand identity presentation for EXPLOZA, a travel business: research into travel brand identities, three logo directions, a recommended custom wordmark with a stepped O, colour palette, specification and application mock-ups. Flat vector logo artwork on white and deep green panels, like a design studio's identity case study.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#F5F0E6,#0d211c);--ink:light-dark(#12352E,#ECE7DC);--soft:light-dark(#4b5f59,#a9b8b2);--line:light-dark(#d9d3c6,#2a443d);--card:light-dark(#fff,#132c26)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
svg{{display:block}} a{{color:inherit}}
.w{{max-width:1240px;margin:0 auto;padding:0 20px}}
header.hero{{background:{PINE};color:{PAPER};padding:56px 0 64px}}
.hero .lm{{width:min(760px,92%);margin:30px 0 40px}} .hero .lm svg{{width:100%;height:auto}}
.hero h1{{font-size:clamp(32px,4.4vw,48px);line-height:1.05;margin:0 0 14px;font-weight:600;max-width:20ch}}
.hero p{{max-width:66ch;color:#d5ddd8;margin:0 0 10px}}
.toc{{background:{PINE};border-top:1px solid #2a4d44}} .toc .w{{display:flex;gap:22px;overflow-x:auto;padding:12px 20px}}
.toc a{{color:{PAPER};text-decoration:none;white-space:nowrap;font-size:14px;opacity:.85}}
@media(min-width:900px){{.toc{{position:sticky;top:0;z-index:5}}}}
section{{padding:64px 0;border-bottom:1px solid var(--line)}}
h2{{font-size:clamp(28px,3.4vw,40px);line-height:1.08;margin:0 0 18px;font-weight:600}}
h3{{font-size:22px;margin:0 0 16px;font-weight:600}}
p.lead{{max-width:70ch;font-size:17px}} .soft{{color:var(--soft)}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:24px}}
.box{{background:var(--card);border-radius:6px;padding:22px}}
.box h4{{margin:0 0 8px;font-size:16px}} .box ul{{margin:0;padding-left:18px}}
.scroll{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:14px;background:var(--card)}}
th,td{{text-align:left;vertical-align:top;padding:12px;border-bottom:1px solid var(--line)}} th{{font-weight:600}}
table.research{{min-width:1100px}} small{{color:var(--soft)}}
.concept{{margin:0 0 56px}} .artrow{{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,1fr);gap:16px;margin-bottom:20px}}
.art{{background:#fff;border-radius:4px;display:flex;align-items:center;justify-content:center;padding:clamp(20px,5vw,56px);min-height:220px}}
.art svg{{width:100%;height:auto;max-height:150px}} .art.sq svg{{max-width:120px}}
dl{{display:grid;grid-template-columns:minmax(0,190px) minmax(0,1fr);gap:8px 22px;margin:0;max-width:980px}} dt{{font-weight:600}} dd{{margin:0}}
@media(max-width:640px){{dl{{grid-template-columns:1fr}} dd{{margin-bottom:8px}} .artrow{{grid-template-columns:1fr}}}}
.dots{{display:inline-flex;gap:4px}} .dots i{{width:11px;height:11px;border-radius:50%;border:1.5px solid currentColor;display:inline-block}} .dots i.on{{background:currentColor}}
.sr{{position:absolute;left:-9999px}}
table.score{{min-width:560px}}
.rec{{background:{PINE};color:{PAPER}}} .rec .soft{{color:#c4d0cb}} .rec h2{{color:{PAPER}}}
.panels{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:16px}}
.panel{{border-radius:4px;padding:clamp(28px,6vw,64px);display:flex;align-items:center;justify-content:center;min-height:240px;position:relative}}
.panel svg{{width:100%;height:auto;max-height:130px}} .panel.m svg{{max-width:150px;max-height:150px}}
.panel span{{position:absolute;left:14px;bottom:10px;font-size:13px;opacity:.75}}
.pal{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:12px}}
.sw{{border-radius:4px;overflow:hidden;background:var(--card)}} .sw div{{height:110px}} .sw p{{margin:0;padding:12px;font-size:14px}}
.apps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:20px}}
figure{{margin:0}} figcaption{{font-size:13px;color:var(--soft);margin-top:8px}}
.apps{{align-items:start}} .app>div:first-child{{border-radius:4px;overflow:hidden}} .app .circle{{border-radius:50% !important}} .app .ic{{border-radius:40px !important}}
.web .hdr{{background:#fff;display:flex;align-items:center;justify-content:space-between;padding:16px 20px;color:{PINE};font-size:13px;flex-wrap:wrap;gap:10px}}
.web .hl svg{{height:28px;width:auto}} .web nav span{{margin-left:16px}} .web .heroblank{{height:120px;background:{MIST}}}
.social{{background:var(--card);padding:28px;display:flex;align-items:center;gap:18px;border-radius:4px}}
.circle{{width:120px;height:120px;border-radius:50%;overflow:hidden;flex:none}} .circle svg{{width:100%;height:100%}}
.circle.sm{{width:40px;height:40px}} .who b{{display:block;font-size:18px;color:var(--ink)}}
.social figcaption{{display:none}} .social::after{{content:""}}
.chat{{background:var(--card);border-radius:4px;padding:10px 16px}} .chat .row{{display:flex;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}} .chat b{{display:block;font-size:14px}}
.doc .page{{background:#fff;color:{PINE};padding:26px;aspect-ratio:1/1.1}} .doc .dh svg{{height:22px;width:auto}} .doc h4{{margin:30px 0 6px;font-size:20px}} .doc .ph{{font-size:12px;color:#667}}
.doc .ln{{height:8px;background:{MIST};margin:12px 0;border-radius:2px}} .doc .ln.s{{width:62%}}
.cards{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} .cards figcaption{{grid-column:1/-1}}
.card{{aspect-ratio:85/55;border-radius:3px;display:flex;align-items:center;justify-content:center;padding:14%}}
.card.front{{background:{PINE}}} .card.front svg{{width:100%;height:auto}}
.card.back{{background:#fff;color:{PINE};justify-content:space-between;align-items:flex-start;flex-direction:column;padding:9% 10%;font-size:10px;line-height:1.35}} .card.back .bm svg{{height:22px;width:auto}} .card p{{margin:0}}
.sign .fascia{{background:{PINE};padding:34px 9%;}} .sign svg{{width:100%;height:auto}}
.tag .lt{{background:{CLAY};width:180px;height:300px;border-radius:14px 14px 14px 14px;margin:0 auto;padding:22px;display:flex;flex-direction:column;align-items:center;gap:30px}}
.tag .hole{{width:26px;height:26px;border-radius:50%;background:var(--bg)}} .tag .tm{{background:{PINE};width:100%;padding:20px;border-radius:6px}} .tag .tm svg{{height:56px;width:auto;margin:0 auto}}
.tag .tl{{width:100%;display:grid;gap:12px}} .tag .tl span{{height:2px;background:{PINE};opacity:.6}}
.ad .sq1{{aspect-ratio:1;background:{PINE};color:{PAPER};padding:10%;display:flex;flex-direction:column;justify-content:space-between}} .ad p{{font-size:clamp(22px,3vw,32px);line-height:1.1;margin:0;max-width:12ch;font-weight:600}} .ad .aw svg{{width:55%;height:auto}}
.ad .sq1{{background:linear-gradient({CLAY},{CLAY}) bottom/100% 0 no-repeat,{PINE}}}
.icon .ic{{width:180px;height:180px;border-radius:40px;overflow:hidden}} .icon .ic svg{{width:100%;height:100%}} .icon .ics{{display:flex;gap:14px;align-items:center;margin-top:14px}}
pre{{background:var(--card);padding:18px;border-radius:4px;white-space:pre-wrap;font:14px/1.55 ui-monospace,Menlo,monospace;max-width:80ch}}
button{{font:inherit;background:{PINE};color:{PAPER};border:0;border-radius:4px;padding:10px 16px;min-height:44px;cursor:pointer}} button:focus-visible{{outline:3px solid {CLAY};outline-offset:2px}}
.spec td:first-child{{font-weight:600;width:200px}}
.note{{font-size:14px;color:var(--soft);max-width:80ch}}
</style></head><body>
<header class="hero"><div class="w">
<div class="lm">{s("exploza-wordmark-white.svg")}</div>
<h1>An O that looks ahead, in a name that stands firm.</h1>
<p>Recommended identity for EXPLOZA, a travel business. A custom wordmark in which one letter changes its point of view: the upper half of the O slides forward while the lower half keeps its footing. That's discovery with confidence, drawn into the name itself.</p>
<p>Everything here is a working proposal: the positioning, audience and descriptors come from the brief's stated assumptions. No claims are made about the company's services, history or reach.</p>
</div></header>
<nav class="toc"><div class="w"><a href="#understanding">Understanding</a><a href="#research">Research</a><a href="#opportunity">Opportunity</a><a href="#concepts">Three directions</a><a href="#evaluation">Evaluation</a><a href="#recommendation">Recommendation</a><a href="#identity">Refined identity</a><a href="#applications">Applications</a><a href="#spec">Specification</a><a href="#prompt">Rendering prompt</a></div></nav>

<section id="understanding"><div class="w">
<h2>EXPLOZA should feel like an open door held by a steady hand.</h2>
<p class="lead">The brief asks for a travel identity that sparks curiosity and gives people the confidence to take the next step, without narrowing the business to one product, price level or region. The working position, <b>discovery with confidence</b>, is a design direction, not a slogan.</p>
<div class="grid2">
<div class="box"><h4>What the identity must do</h4><ul><li>Make the seven-letter name itself memorable, spelled exactly EXPLOZA.</li><li>Balance excitement (curious, adventurous) with reassurance (confident, refined, welcoming).</li><li>Work from a 16 px avatar to a shop fascia, in one colour.</li><li>Stay broad enough for any kind of travel service.</li></ul></div>
<div class="box"><h4>Working assumptions used</h4><ul><li>Audience: people planning international travel, including independent travellers, couples, families and groups.</li><li>No home country, tagline, palette or existing assets.</li><li>"International level" is treated as a quality bar, not a claim.</li><li>TRAVELS is an optional, removable descriptor.</li></ul></div>
</div></div></section>

<section id="research"><div class="w">
<h2>Research: the category rewards one simple, ownable idea.</h2>
<p class="lead">Seven identities, chosen for what they teach EXPLOZA. Documented intent comes from the cited sources. Statements marked [interpretation] are my own reading.</p>
<p class="note"><b>Limits of this research.</b> Web search worked, but direct page fetches to the agency and brand sites (further.co.uk, pentagram.com, skyscanner.net, intrepidtravel.com, brand.booking.com) were blocked by this session's network. Quotes therefore come from search-result summaries of those pages and from trade press, not from reading the full case studies. I could not open or inspect the artwork itself in this session, so the visual descriptions of the references come from my prior familiarity and should be checked against current official materials. Small-size behaviour of the references was not tested.</p>
<div class="scroll"><table class="research"><thead><tr><th>Identity · version · designer</th><th>Documented intent</th><th>Distinctive decision / recognition</th><th>Principle for EXPLOZA</th><th>Feature to avoid reproducing</th><th>Sources</th></tr></thead><tbody>{research_html()}</tbody></table></div>
<p class="note">Name check: a web search for "Exploza" travel found no company using the name; it found similar names (Explora Journeys, a cruise line, and a website template called "Exploreza"). Nothing from them was imported.</p>
</div></section>

<section id="opportunity"><div class="w">
<h2>The opportunity: let the name do what others give to a symbol.</h2>
<div class="grid2">
<div class="box"><h4>Conventions that dominate</h4><p>Blue (trust, sky) and warm red-orange (energy); compact symbols built for app icons; rounded geometric sans wordmarks; journey lines, pins, planes, globes and suns.</p></div>
<div class="box"><h4>Conventions worth keeping</h4><p>Clean sans lettering for international readability, a strong single brand colour, and a compact form planned for phones.</p></div>
<div class="box"><h4>Motifs that have become predictable</h4><p>Globe-O, compass-X, plane-A, location pins, sunrise arcs, swooshes and route lines threaded through letters, plus blue-orange or tropical gradients.</p></div>
<div class="box"><h4>What makes EXPLOZA distinctive and credible</h4><p>One deliberate intervention in custom lettering, set in a colour space the leaders don't occupy (deep green, not blue), applied with discipline. Priority traits: <b>confident</b> and <b>curious</b> first, with welcoming warmth in proportion and colour.</p></div>
</div>
<p class="lead" style="margin-top:28px"><b>Central question:</b> how can EXPLOZA express the invitation to discover something new while feeling confident, welcoming and professionally composed? Each direction below answers it with a single primary idea: a change of perspective (A), an opening into the unfamiliar (B), movement with purpose (C).</p>
</div></section>

<section id="concepts"><div class="w">
<h2>Three directions, shown flat in black at comparable scale.</h2>
<p class="lead">All three were drawn as real vector outlines, then rendered and inspected. The rejected attempts along the way are recorded in the process notes at the end.</p>
{''.join(concept_html(c) for c in concepts)}
</div></section>

<section id="evaluation"><div class="w">
<h2>Evaluation: A wins on name recognition and on balance.</h2>
<p class="lead">This is design judgement, not measured consumer preference.</p>
<div class="scroll">{score_html}</div>
<h3 style="margin-top:40px">Checks on the recommended direction</h3>
<div class="scroll"><table><thead><tr><th>Check</th><th>Status</th><th>Result</th></tr></thead><tbody>{''.join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a,b,c in checks)}</tbody></table></div>
<h3 style="margin-top:40px">Similarity check and revisions</h3>
<div class="scroll"><table><thead><tr><th>Compared with</th><th>Finding</th><th>Action</th></tr></thead><tbody>{''.join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a,b,c in similar)}</tbody></table></div>
<p class="note">This is not a trademark clearance or a claim of worldwide uniqueness. A professional trademark search in the intended markets is needed before adoption.</p>
</div></section>

<section id="recommendation" class="rec"><div class="w">
<h2>Recommendation: Direction A, the forward O.</h2>
<div class="grid2">
<div><p class="lead">It answers the brief most directly: the name becomes the recognisable asset, and the single change to the O holds both halves of the positioning. The view moves ahead (curiosity, possibility) while the base stays exactly where it was (confidence, reassurance). It needs no travel clichés, works in one colour, and gives a compact mark that is still recognisably EXPLOZA.</p></div>
<div><p class="lead"><b>Main tradeoff.</b> Recognition depends on one detail that is small at small sizes. That means a separate small-size cut, a minimum size, and discipline: the O must never be split into two colours, animated as a spinner, or shown next to UI controls where it could read as a refresh icon.</p></div>
</div>
<p class="soft" style="margin-top:20px">Refinements made from the first concept to the final: the cut moved from vertical to horizontal; only the upper half now moves; the cut line was raised to 44% so the base is the larger part; the O was narrowed from 104 to 97 units to sit in the word's rhythm; LO and OZ spacing was re-set around the step; the A's crossbar was rebuilt so its ends sit inside the legs; and a small-size cut was added.</p>
</div></section>

<section id="identity"><div class="w">
<h2>The refined identity</h2>
<div class="panels">
<div class="panel" style="background:#fff">{s("exploza-wordmark-pine.svg")}<span style="color:#555">Primary · pine on white</span></div>
<div class="panel" style="background:#fff">{s("exploza-wordmark-black.svg")}<span style="color:#555">Solid black</span></div>
<div class="panel" style="background:{PINE}">{s("exploza-wordmark-white.svg")}<span style="color:#cfd8d4">Reversed white</span></div>
<div class="panel" style="background:{PAPER}">{s("exploza-wordmark-pine.svg")}<span style="color:#555">Recommended colour · pine on paper</span></div>
<div class="panel" style="background:{CLAY}">{s("exploza-wordmark-pine.svg")}<span style="color:{PINE}">Pine on clay (campaign use)</span></div>
<div class="panel" style="background:{INK}">{s("exploza-wordmark-white.svg")}<span style="color:#bbb">White on near-black</span></div>
<div class="panel m" style="background:#fff">{s("exploza-mark-pine.svg")}<span style="color:#555">Compact mark · standard (48 px and up)</span></div>
<div class="panel m" style="background:#fff">{s("exploza-mark-small-pine.svg")}<span style="color:#555">Compact mark · small-size cut (32 px and below)</span></div>
<div class="panel" style="background:#fff">{s("exploza-travels-stacked-pine.svg")}<span style="color:#555">Secondary lockup · stacked with TRAVELS</span></div>
<div class="panel" style="background:#fff">{s("exploza-travels-horizontal-pine.svg")}<span style="color:#555">Secondary lockup · horizontal with TRAVELS</span></div>
<div class="panel" style="background:#fff">{s("exploza-wordmark-clearspace.svg").replace('<path', '<rect x="-50" y="-52" width="644" height="204" fill="none" stroke="#E08A62" stroke-width="1.5" stroke-dasharray="6 5"/><path', 1)}<span style="color:#555">Clear space = half the cap height on every side</span></div>
<div class="panel" style="background:{PINE}">{s("exploza-travels-stacked-white.svg")}<span style="color:#cfd8d4">Stacked, reversed</span></div>
</div>
<h3 style="margin-top:44px">Palette</h3>
<div class="pal">
<div class="sw"><div style="background:{PINE}"></div><p><b>Pine</b> · primary<br>#12352E · RGB 18, 53, 46</p></div>
<div class="sw"><div style="background:{PAPER};border-bottom:1px solid var(--line)"></div><p><b>Paper</b> · ground<br>#F5F0E6 · RGB 245, 240, 230</p></div>
<div class="sw"><div style="background:{CLAY}"></div><p><b>Clay</b> · warm accent<br>#E08A62 · RGB 224, 138, 98</p></div>
<div class="sw"><div style="background:{MIST}"></div><p><b>Mist</b> · quiet support<br>#DCE5DF · RGB 220, 229, 223</p></div>
<div class="sw"><div style="background:{INK}"></div><p><b>Ink</b> · mono / text<br>#141414 · RGB 20, 20, 20</p></div>
</div>
<p class="note" style="margin-top:14px"><b>Why these colours.</b> The leaders researched cluster in blue and in warm red-orange. A deep pine green reads calm and dependable (the reassurance half of the brief) while standing apart from both clusters. Clay adds human warmth and energy (the discovery half) without using the familiar blue-orange pairing. Measured contrast: pine on paper 11.7:1, pine on white 13.3:1, pine on clay 5.1:1. Clay on white is only 2.6:1, so it's never used for text or the logo on white. The green carries no sustainability claim.</p>
</div></section>

<section id="applications"><div class="w">
<h2>Applications: tested as flat simulations</h2>
<p class="lead">Representative settings from the brief, built as flat mock-ups (not claims about existing company assets). The wordmark leads wherever there is width; the compact O takes over in squares and circles.</p>
{apps}
</div></section>

<section id="spec"><div class="w">
<h2>Specification</h2>
<div class="scroll"><table class="spec"><tbody>
<tr><td>Exact text</td><td>EXPLOZA, uppercase, seven letters. Optional descriptor: TRAVELS, always smaller and removable. No other words in the logo.</td></tr>
<tr><td>Palette</td><td>Pine #12352E (18, 53, 46) · Paper #F5F0E6 (245, 240, 230) · Clay #E08A62 (224, 138, 98) · Mist #DCE5DF (220, 229, 223) · Ink #141414 (20, 20, 20). The logo is always one solid colour.</td></tr>
<tr><td>Lettering</td><td>Custom-drawn capitals (vector outlines, no font required). On a 100-unit cap height: stems 17, horizontals 15, diagonals 16; O ring walls 19 (sides) and 16.5 (top and bottom). The O is cut at 44 units with a 5-unit gap; the upper half slides +8. Spacing between letter boxes: EX 9, XP 10, PL 14, LO 6, OZ 8, ZA 7 (4-unit tracking included).</td></tr>
<tr><td>Descriptor &amp; supporting type</td><td>TRAVELS is set in Inter SemiBold (SIL Open Font License), outlined, tracked +420/1000, cap height 22% of the wordmark's. Inter is a sound interim typeface for documents and web. A warmer licensed grotesk is worth evaluating at the next stage.</td></tr>
<tr><td>Clear space</td><td>Half the cap height on every side (the drawn rectangle above). For the compact mark, a quarter of its width.</td></tr>
<tr><td>Proposed minimum sizes</td><td>Wordmark: 96 px wide on screen (readable down to 72 px in testing), 20 mm wide in print (proposed, not print-tested). Compact mark: standard cut from 48 px; small-size cut for 16–32 px; 6 mm in print (proposed).</td></tr>
<tr><td>Don'ts</td><td>Don't split the O into two colours, rotate or animate it as a spinner, re-space letters, add effects, swap the custom letters for a font, or place the compact mark next to refresh or sync controls.</td></tr>
<tr><td>Files</td><td>SVG vector masters (outlined paths, transparent background) in <code>exploza-identity/svg/</code>; transparent PNG exports in <code>exploza-identity/png/</code>; geometry source in <code>exploza-identity/tools/</code>.</td></tr>
<tr><td>Remaining production work</td><td>Review the spacing and curves with a type designer, replacing circular arcs with hand-tuned Bézier curves in the P and O; add optical overshoot to the A apex and the X; print and signage proofs at real sizes; test the app icon under platform masks; run a trademark search; decide whether TRAVELS should be redrawn to match the custom capitals.</td></tr>
</tbody></table></div>
</div></section>

<section id="prompt"><div class="w">
<h2>Final rendering prompt</h2>
<p class="lead">A single, self-contained prompt describing the resolved design. The SVG files are the masters; image generators rarely reproduce custom lettering exactly, so use this for visualisation only and check any output against the vectors.</p>
<pre id="pr">{prompt}</pre>
<button id="cp" type="button">Copy prompt</button> <span id="cs" class="soft"></span>
<h3 style="margin-top:48px">Process notes</h3>
<p class="note">Rejected along the way, after rendering: an O with an off-centre counter (it read as a heavy ring or a crescent moon), a vertically cut O (it read as a refresh icon), a curved-diagonal Z (it read as a 2), a stepped band (it read as a ramp or road) and a bent upright band (it read as a pipe elbow). The two-colour O was rejected for its sunrise reading.</p>
</div></section>
<script>{{const b=document.getElementById('cp'),st=document.getElementById('cs');b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(document.getElementById('pr').textContent);st.textContent='Copied.'}}catch(e){{st.textContent='Copy was blocked; select the text above instead.'}}}})}}</script>
</body></html>'''
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print("page bytes", len(page))
