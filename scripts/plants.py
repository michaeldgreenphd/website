"""
Plant drawings for the homepage's generated blocks: the publication vine, the
small leaves beside each research area, and the blog's fern.

Drawing only. render_snapshot.py decides what goes in and escapes every string
before it gets here. Standard library, no randomness, no clock: the same input
always gives the same markup.
"""

import math

# One shape per kind of paper, growing up from (0, 0)
_BLADE = "M0 0C6 -6 7 -17 0 -27C-7 -17 -6 -6 0 0Z"
SHAPES = {
    # published: a solid leaf with a cut-out rib
    "leaf": f'<path d="{_BLADE}"/><path class="rib" d="M0 0V-20"/>',
    # accepted: half filled in
    "opening": f'<path class="open" d="{_BLADE}"/><path d="M0 0C-6 -6 -7 -17 0 -27Z"/>',
    # under review: a closed bud
    "bud": '<path class="line" d="M0 0V-9"/>'
           '<path class="open" d="M0 -8C5.5 -11 5 -17 0 -23C-5 -17 -5.5 -11 0 -8Z"/>'
           '<path class="cup" d="M-4.6 -13.5C-3 -10 3 -10 4.6 -13.5C4.6 -10 2.5 -8 0 -7.5C-2.5 -8 -4.6 -10 -4.6 -13.5Z"/>'
           '<path class="line" d="M0 -23C-1.6 -19 -1.4 -16 0.6 -12.5"/>',
}
KIND_LABELS = (("leaf", "published"), ("opening", "accepted"), ("bud", "under review"))


def small_leaf(kind):
    return (f'<svg class="mini m-{kind}" viewBox="-8 -28 16 29" width="13" height="23" '
            f'aria-hidden="true">{SHAPES[kind]}</svg>')


def area_leaves(index, papers):
    """The link under a research area: one small leaf per paper, to the vine."""
    noun = "paper" if len(papers) == 1 else "papers"
    return (f'<a class="to-vine" href="#vine" data-area="{index}">'
            f'{"".join(small_leaf(p["kind"]) for p in papers)}<span>{len(papers)} {noun}</span></a>')


# --- The publication vine -----------------------------------------------------

BUD_STEP = 0.9


def _stem_y(u):
    return 46 + 7 * math.sin(u / 2.1)


def _leaf(paper, u, total, up):
    href = paper["href"]
    tag = "a" if href else "button"
    target = (f'href="{href}" target="_blank" rel="noopener noreferrer"' if href else 'type="button"')
    label = ", ".join(x for x in (paper["title"], paper["note"], paper["when"]) if x)
    flip = "" if up else "translate(0 -27) scale(1 -1) "
    return (
        f'<{tag} class="leaf {paper["kind"]}{"" if up else " dn"}" '
        f'style="left:{100 * u / total:.2f}%;top:{_stem_y(u):.1f}px" {target} '
        f'data-title="{paper["title"]}" data-when="{paper["when"]}" data-note="{paper["note"]}" '
        f'data-areas="{" ".join(str(i) for i in paper["areas"])}" aria-label="{label}">'
        f'<svg viewBox="-8 -29 32 31" width="32" height="31" aria-hidden="true">'
        f'<g transform="{flip}rotate(33)">{SHAPES[paper["kind"]]}</g></svg></{tag}>'
    )


def vine(papers, area_names):
    """The vine figure: papers with a year in year order, then the buds.

    Each paper is a dict of escaped strings (title, href or "", when, note)
    plus kind, year (None for a bud) and areas (indexes into area_names).
    """
    dated = [p for p in papers if p["year"] is not None]
    buds = [p for p in papers if p["year"] is None]
    first, last = min(p["year"] for p in dated), max(p["year"] for p in dated)
    count = {y: sum(p["year"] == y for p in dated) for y in range(first, last + 1)}
    width = {y: max(n, 3.2) + 0.8 for y, n in count.items()}
    total = sum(width.values()) + (0.4 + len(buds) * BUD_STEP if buds else 0) + 1.4

    x, places, labels = 0.4, [], []
    for year in range(first, last + 1):
        start = x + (width[year] - count[year]) / 2 + 0.5
        places += [start + k for k in range(count[year])]
        labels.append(f'<span class="vy" style="left:{100 * (x + width[year] / 2) / total:.2f}%">'
                      f'<span class="cent">{year // 100}</span>{year % 100:02d}</span>')
        x += width[year]
    if buds:
        spots = [x + 0.6 + k * BUD_STEP for k in range(len(buds))]
        places += spots
        labels.append(f'<span class="vy vy-bud" style="left:{100 * (spots[0] + spots[-1]) / 2 / total:.2f}%">'
                      f'under review</span>')

    steps = int((places[-1] + 0.35) * 4) + 1
    stem = "M" + "L".join(f"{1000 * q / 4 / total:.1f} {_stem_y(q / 4):.1f}" for q in range(steps))
    ordered = sorted(dated, key=lambda p: p["year"]) + buds
    kinds = {kind: sum(p["kind"] == kind for p in papers) for kind, _ in KIND_LABELS}
    key = "".join(f'<span class="ki">{small_leaf(kind)}{kinds[kind]} {word}</span>'
                  for kind, word in KIND_LABELS if kinds[kind])
    newest = [p for p in ordered if p["kind"] == "leaf"][-1]
    title = newest["title"]
    if newest["href"]:
        title = f'<a href="{newest["href"]}" target="_blank" rel="noopener noreferrer">{title}</a>'
    venue = f' — <span class="journal">{newest["note"]}</span>' if newest["note"] else ""

    lines = [
        '<div class="vine-plot" role="group" aria-label="Papers by year, one leaf each, with papers '
        'under review as buds at the tip. Use the arrow keys to move between them.">',
        '    <svg class="stem" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true">'
        f'<path d="{stem}" vector-effect="non-scaling-stroke"/></svg>',
    ]
    lines += [f"    {_leaf(p, u, total, n % 2 == 0)}" for n, (p, u) in enumerate(zip(ordered, places))]
    lines += [
        f'    {"".join(labels)}',
        "</div>",
        f'<p class="vine-key">{key}</p>',
        '<div class="lights" role="group" aria-label="Light the papers from one research area">',
    ]
    for i, name in enumerate(area_names):
        n = sum(i in p["areas"] for p in papers)
        lines.append(f'    <button type="button" aria-pressed="false" data-area="{i}">'
                     f'<span class="ln">{n}</span> {name}</button>')
    lines += [
        "</div>",
        '<div class="vine-out">',
        f'    <p id="vine-out" aria-live="polite"><span class="meta">{newest["when"]}</span> {title}{venue}</p>',
        '    <span class="vine-nav"><button type="button" id="vine-prev" aria-label="Previous paper">←</button>'
        '<button type="button" id="vine-next" aria-label="Next paper">→</button></span>',
        "</div>",
    ]
    return "\n".join(lines)


# --- The blog's fern ----------------------------------------------------------

FERN_BOX = "0 104 476 262"
STEM_LENGTH, STEM_STEPS = 545, 1100


def _lobe(x, y, angle, length, width):
    c, s = math.cos(angle), math.sin(angle)

    def at(a, b):
        return f"{x + a * c - b * s:.1f} {y + a * s + b * c:.1f}"

    return (f"M{at(0, -width * .55)}C{at(length * .35, -width * 1.05)} {at(length * .85, -width * .9)} "
            f"{at(length, 0)}C{at(length * .85, width * .75)} {at(length * .35, width * .8)} "
            f"{at(0, width * .55)}Z")


def _leaflet():
    """One leaflet, 100 long, bending toward the tip of the frond."""
    lobes, d = 11, ""
    for i in range(lobes):
        t = (i + .55) / (lobes + .3)
        x, y, heading = 100 * t, -10 * t * t, math.atan2(-20 * t, 100)
        length, width = 21 * (1 - t) ** .62 + 3.5, 4.1 * (1 - t) ** .3 + .8
        d += _lobe(x, y, heading - 1.02, length, width) + _lobe(x - 1.5, y, heading + 1.08, length * .92, width)
    return d + "M0 -1.5L55 -4.2L98 -11.4L103 -10.4L98 -8.8L55 -1.6L0 1.5Z"


def _fern_stem():
    """Points along the stem: a slow bend, then a coil that tightens."""
    points, x, y, angle, step = [], 6.0, 330.0, math.radians(-40), STEM_LENGTH / STEM_STEPS
    for i in range(STEM_STEPS + 1):
        s = STEM_LENGTH * i / STEM_STEPS
        points.append((x, y, angle))
        x += math.cos(angle) * step
        y += math.sin(angle) * step
        angle += (.00155 if s < 420 else .00155 + (s - 420) ** 1.5 * .000115) * step
    return points


def fern(count, live):
    """One leaflet per post, the newest nearest the curled tip.

    The newest `live` leaflets carry data-i (0 is the newest) so the page's
    script can match them to the posts listed below.
    """
    points = _fern_stem()

    def at(s):
        return points[round(s / STEM_LENGTH * STEM_STEPS)]

    def path(first, last):
        return "M" + "L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in points[first:last:8])

    crowd = min(1, (26 / count) ** .5)  # past 26 posts the leaflets shrink to fit
    leaflets = []
    for j in range(count):
        u = j / (count - 1) if count > 1 else 1
        x, y, angle = at(48 + 370 * u)
        up = j % 2 == 0
        size = 1.18 * crowd * (.62 + .38 * math.sin(math.pi * min(1, u * 1.15 + .22))) * (1 - .36 * u ** 2.2)
        turn = math.degrees(angle) + (-1 if up else 1) * (66 - 16 * u)
        age = count - 1 - j
        mark = f'class="fl new" data-i="{age}"' if age < live else 'class="fl"'
        leaflets.append(f'<use href="#fl" {mark} transform="translate({x:.1f} {y:.1f}) rotate({turn:.1f}) '
                        f'scale({size:.2f} {size if up else -size:.2f})"/>')
    curl = ""
    for q in range(15):
        x, y, angle = at(430 + 7.2 * q)
        r = 3.9 - .19 * q
        curl += (f'<circle cx="{x + r * 1.5 * math.sin(angle):.1f}" '
                 f'cy="{y - r * 1.5 * math.cos(angle):.1f}" r="{r:.1f}"/>')
    return "\n".join([
        f'<svg class="fern" id="fern" viewBox="{FERN_BOX}" aria-hidden="true">',
        f'    <defs><path id="fl" d="{_leaflet()}"/></defs>',
        *(f"    {leaflet}" for leaflet in leaflets),
        f'    <g class="curl">{curl}</g>',
        f'    <path class="st" stroke-width="4.6" d="{path(0, 420)}"/>',
        f'    <path class="st" stroke-width="3.6" d="{path(400, 860)}"/>',
        f'    <path class="st" stroke-width="3" d="{path(840, STEM_STEPS + 1)}"/>',
        "</svg>",
    ])
