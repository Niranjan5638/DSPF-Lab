"""Build SIEVE_Research_Presentation.pptx with python-pptx.

Design: 16:9, white ground, deep-navy text, one teal accent (SIEVE) and one
amber accent (improvement). Every slide has a title, a thin rule, a footer with
the project name and slide number, and speaker notes.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT = "/scratch/work/proj/SIEVE_Research_Presentation.pptx"
FIG = "/scratch/work/proj/SIEVE_Experimental_Results/figures"

NAVY = RGBColor(0x14, 0x21, 0x3D)
TEAL = RGBColor(0x00, 0x79, 0x8C)
AMBER = RGBColor(0xB5, 0x65, 0x76)
GREY = RGBColor(0x5A, 0x63, 0x72)
LIGHT = RGBColor(0xEE, 0xF2, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def add_slide(title=None, kicker=None, footer=True):
    s = prs.slides.add_slide(BLANK)
    if title:
        if kicker:
            tb = s.shapes.add_textbox(Inches(0.6), Inches(0.30), Inches(12.0), Inches(0.32))
            p = tb.text_frame.paragraphs[0]
            p.text = kicker.upper()
            p.font.size = Pt(11)
            p.font.color.rgb = TEAL
            p.font.bold = True
            p.font.name = FONT
        tb = s.shapes.add_textbox(Inches(0.6), Inches(0.55), Inches(12.1), Inches(0.75))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(27)
        p.font.bold = True
        p.font.color.rgb = NAVY
        p.font.name = FONT
        ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.30),
                                Inches(1.4), Pt(3))
        ln.fill.solid(); ln.fill.fore_color.rgb = TEAL; ln.line.fill.background()
        ln.shadow.inherit = False
    if footer:
        tb = s.shapes.add_textbox(Inches(0.6), Inches(7.02), Inches(9.0), Inches(0.3))
        p = tb.text_frame.paragraphs[0]
        p.text = "SIEVE — reproduction, evaluation and improvement  |  Niranjan Rao, MTech AI"
        p.font.size = Pt(9); p.font.color.rgb = GREY; p.font.name = FONT
        tb2 = s.shapes.add_textbox(Inches(11.9), Inches(7.02), Inches(0.9), Inches(0.3))
        p2 = tb2.text_frame.paragraphs[0]
        p2.text = str(len(prs.slides._sldIdLst))
        p2.alignment = PP_ALIGN.RIGHT
        p2.font.size = Pt(9); p2.font.color.rgb = GREY; p2.font.name = FONT
    return s


def bullets(s, items, left=0.7, top=1.55, width=12.0, height=None,
            size=16, color=NAVY, space=8, bullet_char="—"):
    if height is None:
        height = max(0.8, min(5.1, 6.95 - top))
    tb = s.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for it in items:
        if isinstance(it, tuple):
            text, lvl = it
        else:
            text, lvl = it, 0
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = lvl
        prefix = "" if lvl else (bullet_char + "  ")
        if lvl:
            prefix = "      ·  "
        p.text = prefix + text
        p.font.size = Pt(size - 2 * lvl)
        p.font.color.rgb = color if lvl == 0 else GREY
        p.font.name = FONT
        p.space_after = Pt(space)
    return tb


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def table(s, rows, left=0.7, top=1.6, width=12.0, col_widths=None,
          size=13, header_fill=NAVY, first_col_bold=False, row_h=0.34):
    nrows, ncols = len(rows), len(rows[0])
    shp = s.shapes.add_table(nrows, ncols, Inches(left), Inches(top),
                             Inches(width), Inches(row_h * nrows))
    t = shp.table
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            t.columns[i].width = Emu(int(Inches(width) * cw / total))
    for r, row in enumerate(rows):
        t.rows[r].height = Inches(row_h)
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.text = str(val)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(size)
            p.font.name = FONT
            if r == 0:
                p.font.bold = True
                p.font.color.rgb = WHITE
                cell.fill.solid(); cell.fill.fore_color.rgb = header_fill
            else:
                p.font.color.rgb = NAVY
                p.font.bold = (first_col_bold and c == 0)
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if r % 2 else LIGHT
    return shp


def picture(s, name, left, top, width=None, height=None):
    path = os.path.join(FIG, name)
    kw = {}
    if width: kw["width"] = Inches(width)
    if height: kw["height"] = Inches(height)
    return s.shapes.add_picture(path, Inches(left), Inches(top), **kw)


def callout(s, text, left, top, width, height, fill=LIGHT, accent=TEAL, size=14):
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                             Inches(width), Inches(height))
    box.fill.solid(); box.fill.fore_color.rgb = fill
    box.line.color.rgb = accent; box.line.width = Pt(1.2)
    box.shadow.inherit = False
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.14); tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.08); tf.margin_bottom = Inches(0.08)
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size); p.font.color.rgb = NAVY; p.font.name = FONT
    return box


# ------------------------------------------------------------------ 1 title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(2.05), Inches(0.09), Inches(2.4))
bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
tb = s.shapes.add_textbox(Inches(1.25), Inches(1.9), Inches(11.0), Inches(1.6))
p = tb.text_frame.paragraphs[0]
p.text = "SIEVE: reproducing, testing and improving\na turn-key cache eviction algorithm"
p.font.size = Pt(36); p.font.bold = True; p.font.color.rgb = WHITE; p.font.name = FONT
tb2 = s.shapes.add_textbox(Inches(1.25), Inches(3.55), Inches(10.5), Inches(1.4))
tf = tb2.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Zhang, Yang, Yue, Vigfusson, Rashmi — NSDI 2024"
p.font.size = Pt(17); p.font.color.rgb = RGBColor(0xC9, 0xD6, 0xE2); p.font.name = FONT
p2 = tf.add_paragraph()
p2.text = "Data Structures and Programming Fundamentals  ·  MTech AI, first year  ·  Niranjan Rao  ·  December 2026"
p2.font.size = Pt(13); p2.font.color.rgb = RGBColor(0x9F, 0xB2, 0xC6); p2.font.name = FONT
p3 = tf.add_paragraph()
p3.text = "Reconstruction  ·  reproduction  ·  independent simulation  ·  ghost-assisted improvement"
p3.font.size = Pt(13); p3.font.color.rgb = TEAL; p3.font.name = FONT
notes(s, "This talk walks the full research cycle on one paper: understand it, rebuild it, prove the "
         "rebuild is faithful, reproduce what the environment allows, find a real weakness from "
         "measurement, and fix it with something that is still simple.")

# ------------------------------------------------------------------ 2 roadmap
s = add_slide("What this project covers", "roadmap")
bullets(s, [
    "The paper and the problem it solves — web caches, eviction, miss ratio",
    "LRU, CLOCK and why complexity stopped paying off",
    "SIEVE: one queue, one bit, one moving hand",
    "Faithful reconstruction in Python + a request-by-request proof",
    "Reproduction: what reproduced, what could not, and why",
    "An independent simulation that found SIEVE's weak spot",
    "Four candidate improvements, one selected on evidence",
    "Costs, limits, and what to do next",
], size=17, space=12)
notes(s, "Eight blocks. The middle third is the evidence; the last third is the contribution.")

# ------------------------------------------------------------------ 3 what is a web cache
s = add_slide("A cache is a bet on the future", "background")
bullets(s, [
    "Web caches: CDN edge nodes, in-memory key-value stores (Memcached, Pelikan, CacheLib)",
    "A request is a hit (served from memory) or a miss (fetched from the origin)",
    "Object miss ratio  =  misses / requests;  byte miss ratio weights by object size",
    "Throughput and scalability matter as much as efficiency",
], top=1.55, size=16)
callout(s, "Netflix: 18,000 servers caching 14 PB.  Twitter: hundreds of clusters, hundreds of TB of DRAM.\n"
           "One percentage point of miss ratio is a real bill.", 0.7, 4.3, 6.1, 1.5, size=14)
callout(s, "When the cache is full, every miss forces a choice: which object to throw away.\n"
           "That rule — the eviction algorithm — is the whole problem.", 7.0, 4.3, 5.6, 1.5,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=14)
notes(s, "Efficiency is measured by the miss ratio; the deployment decision also depends on throughput, "
         "metadata and how much code you have to review.")

# ------------------------------------------------------------------ 4 power law
s = add_slide("Why eviction is hard: a power-law tail", "background")
bullets(s, [
    "Web popularity is generalised Zipf: object of rank i has frequency 1/i^α, α ≈ 0.55–1.5",
    "Most objects are requested once; a few are requested constantly",
    "A one-hit wonder and a mildly popular object look identical until you have seen them twice",
    "Scans and loops flush a recency-based cache",
    "Popularity moves: new content appears, old content dies",
], size=16)
callout(s, "Consequence for design: what matters is not perfect ordering of popular objects, but "
           "cheap and fast removal of the ones that will never come back.", 0.7, 5.1, 12.0, 1.0,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=14)
notes(s, "This is the fact the whole paper rests on: quick demotion of one-hit wonders buys more than "
         "smarter promotion of popular objects.")

# ------------------------------------------------------------------ 5 LRU
s = add_slide("LRU: good idea, expensive habit", "existing approaches")
bullets(s, [
    "Doubly linked list ordered by last access; the tail is always the victim",
    "A hit moves the object to the head — eager promotion",
    "That is a write to shared state on every hit: locking, contention, throughput plateau",
    "Metadata: 16 B per object; simulators report 5/4/3 lines for hit/evict/insert",
    "Weakness: recency is only a proxy for popularity, and a single scan wipes the cache",
], size=16)
notes(s, "LRU is the baseline everyone deploys and the thing SIEVE claims to beat while being simpler.")

# ------------------------------------------------------------------ 6 CLOCK
s = add_slide("CLOCK / Second Chance / FIFO-Reinsertion", "existing approaches")
bullets(s, [
    "One FIFO queue plus one reference bit per object — 17 B of metadata",
    "On eviction a hand walks from the tail, clearing bits; the first clear bit is evicted",
    "A survivor is moved back to the head, mixing it with newly inserted objects",
    "Cheap on hits, decent efficiency — CLOCK is SIEVE's real ancestor",
    "The paper's measurement: CLOCK cuts FIFO's miss ratio by 15 %, SIEVE by 21 %",
], size=16)
callout(s, "SIEVE changes exactly one decision: a survivor keeps its position.", 0.7, 5.3, 12.0, 0.95,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=15)
notes(s, "If the audience remembers one sentence from this talk, make it this one.")

# ------------------------------------------------------------------ 7 the paper
s = add_slide("The paper and what it claims", "the paper")
table(s, [
    ["Claim", "Reported evidence"],
    ["Simpler than LRU", "one queue, one bit, one hand; 4/9/3 lines; 17 B per object"],
    ["Deployable", "patched into 5 production libraries, < 20 lines on average"],
    ["More efficient", "beats 9 SOTA algorithms on > 45 % of 1,559 traces (runner-up: 15 %)"],
    ["Lower miss ratio than ARC", "1.5 % mean, up to 63.2 % (CDN1, large cache)"],
    ["Scalable", "2× throughput of optimised 16-thread LRU; +17 % at 1 thread"],
    ["A primitive, not just a policy", "ARC-SIEVE cuts ARC's miss ratio by 3.7 % mean, up to 62.5 %"],
], col_widths=[3.2, 8.8], size=14, top=1.7, row_h=0.62)
notes(s, "These are the authors' claims, not our results. The project tests each one against what the "
         "environment allows.")

# ------------------------------------------------------------------ 8 data structures
s = add_slide("SIEVE: one queue, one bit, one hand", "the algorithm")
# draw the queue
x0, y0, cw, ch = 0.9, 2.15, 1.75, 0.85
labels = ["new", "", "", "", "", "old"]
for i, lab in enumerate(labels):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x0 + i * cw), Inches(y0), Inches(cw - 0.06), Inches(ch))
    shade = [RGBColor(0xD6, 0xEC, 0xF0), RGBColor(0xE8, 0xF3, 0xF5), RGBColor(0xF2, 0xF8, 0xF9),
             RGBColor(0xE3, 0xE7, 0xEC), RGBColor(0xD5, 0xDB, 0xE3), RGBColor(0xC7, 0xCF, 0xD9)][i]
    sh.fill.solid(); sh.fill.fore_color.rgb = shade
    sh.line.color.rgb = RGBColor(0xB8, 0xC4, 0xD2); sh.shadow.inherit = False
    tf = sh.text_frame; p = tf.paragraphs[0]; p.text = lab
    p.font.size = Pt(11); p.font.color.rgb = GREY; p.font.name = FONT
    p.alignment = PP_ALIGN.CENTER
lbl = s.shapes.add_textbox(Inches(x0), Inches(1.78), Inches(4.0), Inches(0.3))
p = lbl.text_frame.paragraphs[0]; p.text = "head — new objects enter here"
p.font.size = Pt(11); p.font.color.rgb = TEAL; p.font.bold = True; p.font.name = FONT
lbl2 = s.shapes.add_textbox(Inches(x0 + 5 * cw - 1.6), Inches(3.02), Inches(2.6), Inches(0.3))
p = lbl2.text_frame.paragraphs[0]; p.text = "tail — oldest"
p.font.size = Pt(11); p.font.color.rgb = GREY; p.font.name = FONT
arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x0 + 1.0), Inches(3.35), Inches(6.4), Inches(0.28))
arrow.fill.solid(); arrow.fill.fore_color.rgb = TEAL; arrow.line.fill.background(); arrow.shadow.inherit = False
tb = s.shapes.add_textbox(Inches(x0), Inches(3.7), Inches(8.2), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "the hand walks from the tail towards the head, clearing visited bits"
p.font.size = Pt(12); p.font.color.rgb = GREY; p.font.name = FONT
bullets(s, [
    "Hit: set the visited bit. Nothing moves. No lock.",
    "Miss, room: insert at the head, visited = 0",
    "Miss, full: hand clears bits of survivors and evicts the first clear one",
    "A survivor keeps its position — that is the entire difference from CLOCK",
], top=4.35, size=15, space=6)
notes(s, "The queue self-partitions: new objects cluster at the head, proven ones drift to the tail. "
         "The hand sweeps through proven objects quickly because their bits are set, and lingers where "
         "new objects arrive.")

# ------------------------------------------------------------------ 9 pseudocode
s = add_slide("The algorithm, in eleven lines", "the algorithm")
code = ("if x in T:                      # hit\n"
        "    x.visited = 1\n"
        "else:                           # miss\n"
        "    if |T| == C:                # full\n"
        "        o = hand if hand else tail\n"
        "        while o.visited == 1:\n"
        "            o.visited = 0\n"
        "            o = o.prev          # towards head\n"
        "            if o is NULL: o = tail\n"
        "        hand = o.prev\n"
        "        evict(o)\n"
        "    insert_head(x); x.visited = 0")
box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(1.55), Inches(6.5), Inches(4.9))
box.fill.solid(); box.fill.fore_color.rgb = RGBColor(0xF4, 0xF6, 0xF9)
box.line.color.rgb = RGBColor(0xC7, 0xCF, 0xD9); box.shadow.inherit = False
tf = box.text_frame; tf.word_wrap = True
tf.margin_left = Inches(0.2); tf.margin_top = Inches(0.18)
for i, line in enumerate(code.split("\n")):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.font.size = Pt(13); p.font.name = "Consolas"
    p.alignment = PP_ALIGN.LEFT
    p.font.color.rgb = TEAL if "#" in line else NAVY
bullets(s, [
    "O(1) hit, O(1) amortised miss",
    "Amortised because every step clears a bit a hit must re-set",
    "Worst case per operation: O(C)",
    "No parameters, no ghost, no tuning",
    "17 B per object, same as CLOCK, 1 B more than LRU",
], left=7.5, top=1.7, width=5.2, size=14, space=8)
notes(s, "Point at line 2: that is the lazy promotion. Point at line 7: that is the sifting. "
         "Point at the last line: that is where our improvement will go.")

# ------------------------------------------------------------------ 10 worked example
s = add_slide("A six-request trace, by hand", "the algorithm")
table(s, [
    ["#", "request", "result", "queue (head first)", "why"],
    ["1", "1", "miss", "[1]", "not full, insert at head"],
    ["2", "2", "miss", "[2, 1]", "insert at head"],
    ["3", "3", "miss", "[3, 2, 1]", "insert at head"],
    ["4", "1", "hit", "[3, 2, 1*]", "set the bit — nothing moves"],
    ["5", "4", "miss", "[4, 3, 1*]", "hand at 1 (visited): clear, step to 2; 2 clean: evict"],
    ["6", "5", "miss", "[5, 4, 1*]", "hand at 3, clean: evict"],
], col_widths=[0.7, 1.4, 1.3, 3.0, 5.6], size=14, top=1.75, row_h=0.5)
callout(s, "Request 4 shows lazy promotion: the popular object does not move.\n"
           "Request 5 shows sifting: the hand skips the object that was reused and evicts the one that "
           "was not.", 0.7, 5.35, 12.0, 1.1, fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=14)
notes(s, "This table is asserted in the test suite and printed by the notebook, so it is verified "
         "output, not a hand-drawn picture.")

# ------------------------------------------------------------------ 11 hand movement
s = add_slide("The hand is the whole mechanism", "why it works")
picture(s, "fig_r5_hand_movement.png", 0.55, 1.55, width=7.4)
bullets(s, [
    "Hand starts at the tail when the cache fills",
    "Sweeps towards the head; survivors are cheap to pass",
    "76.7 % of sampled time is in the top quarter of the queue",
    "So new objects are examined almost immediately: quick demotion",
    "Few evictions → faster sweep → tighter popularity threshold",
], left=8.2, top=1.7, width=4.6, size=13, space=8)
notes(s, "This is our reproduction of the paper's Fig. 9c: the saw-tooth is a burst of evictions pulling "
         "the hand back; the plateaus near the top are the quick-demotion regime.")

# ------------------------------------------------------------------ 12 complexity / metadata
s = add_slide("Cost: where SIEVE sits", "the algorithm")
table(s, [
    ["Algorithm", "hit / evict / insert (lines)", "metadata / object", "parameter-free?"],
    ["FIFO", "1 / 4 / 3", "16 B", "yes"],
    ["LRU", "5 / 4 / 3", "16 B", "yes"],
    ["CLOCK", "4 / 9 / 3", "17 B", "yes"],
    ["SIEVE", "4 / 9 / 3", "17 B", "yes"],
    ["ARC", "64 / 108 / 20", "17 B + ghosts", "implicitly tuned"],
    ["CACHEUS", "168 / 140 / 150", "54 B", "many"],
], col_widths=[2.4, 4.2, 3.4, 2.6], size=14, top=1.75, row_h=0.5, first_col_bold=True)
callout(s, "Line counts are the paper's Table 3 and are reproduced in our implementation: "
           "SIEVE needs 4 lines on a hit, 9 on eviction, 3 on insertion.", 0.7, 5.75, 12.0, 0.9,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=14)
notes(s, "The interesting column is the last one: SIEVE is the only algorithm in the middle band that "
         "needs no tuning.")

# ------------------------------------------------------------------ 13 methodology
s = add_slide("How the paper evaluated it", "reproduction")
bullets(s, [
    "1,559 traces from 7 datasets: 247 billion requests, 14.9 billion objects",
    "Two proprietary CDNs (1,273 + 219 traces), plus Tencent Photo, Wiki CDN, Twitter KV, Meta KV, Meta CDN",
    "Cache sizes: eight, reported at 0.1 % and 10 % of the trace footprint",
    "Metric: miss-ratio reduction from FIFO, (mr_FIFO − mr_algo)/mr_FIFO, clipped to [−1, 1]",
    "Plus byte miss ratio, throughput (Mops), instructions per request, lines of code, metadata",
    "Simulator: libCacheSim; prototypes: CacheLib on a dual-socket Xeon, threads pinned, turbo off",
], size=15)
callout(s, "Not available to us: the traces (hundreds of GB to TB) and the C++ prototype. "
           "That fixes what can honestly be reproduced.", 0.7, 5.6, 12.0, 1.0,
        fill=RGBColor(0xFB, 0xEE, 0xF0), accent=AMBER, size=14)
notes(s, "Being explicit about the missing pieces up front is what makes the reproduction section "
         "credible.")

# ------------------------------------------------------------------ 14 published results
s = add_slide("What the paper reports", "reproduction")
table(s, [
    ["Measurement", "Reported"],
    ["SIEVE vs FIFO, mean miss-ratio reduction (CDN1, large cache)", "21 % (p10: > 42 %)"],
    ["CLOCK vs FIFO, same setting", "15 %"],
    ["SIEVE vs ARC", "1.5 % mean lower, up to 63.2 %"],
    ["ARC vs LRU", "6.3–6.7 % mean"],
    ["Best algorithm on the most traces", "SIEVE on > 45 %; runner-up TwoQ on 15 %"],
    ["With perfect future knowledge", "SIEVE best on 97 % / 94 % of traces"],
], col_widths=[8.4, 3.6], size=14, top=1.75, row_h=0.55)
notes(s, "These numbers are transcribed from the paper and are quoted, not measured. Every later slide "
         "that gives a number says whether it is ours.")

# ------------------------------------------------------------------ 15 reproduction approach
s = add_slide("What we could reproduce, and at what tier", "reproduction")
table(s, [
    ["Paper experiment", "Tier", "Status"],
    ["§4.2 efficiency on 1,559 production traces", "—", "not reproducible: traces unavailable"],
    ["§4.3 throughput / scalability (CacheLib)", "—", "not reproducible: no C++ prototype"],
    ["§4.4 lines of code, metadata", "1 exact", "reproduced"],
    ["§5.3 miss ratio & popular ratio vs cache size", "2 close", "reproduced"],
    ["§5.3 skew sweep, hand movement, phase change", "2 close", "reproduced"],
    ["§7.2 scan resistance", "3 approximate", "not observed (see later slide)"],
    ["§4.2 multi-workload grid", "3 approximate", "nine synthetic workloads"],
], col_widths=[7.0, 1.9, 3.1], size=13, top=1.7, row_h=0.5)
callout(s, "Tier 1 = same data and setup · Tier 2 = same method, substitute trace · "
           "Tier 3 = controlled approximation of the claim", 0.7, 5.9, 12.0, 0.75, size=13)
notes(s, "The tiering is the honest core of the reproduction: we never call something reproduced unless "
         "the experiment was actually run.")

# ------------------------------------------------------------------ 16 miss ratio vs size
s = add_slide("Result 1: SIEVE and ARC sit well below LRU", "reproduction")
picture(s, "fig_r1_miss_ratio_vs_size.png", 0.5, 1.5, width=7.6)
table(s, [
    ["cache", "LRU", "SIEVE", "ARC"],
    ["1 %", "0.568", "0.457", "0.469"],
    ["10 %", "0.304", "0.257", "0.259"],
    ["40 %", "0.141", "0.132", "0.133"],
], left=8.3, top=1.9, width=4.5, size=12, row_h=0.42)
tb = s.shapes.add_textbox(Inches(8.3), Inches(3.9), Inches(4.5), Inches(2.2))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = ("Tier 2 reproduction of Fig. 8a: 200k requests, 20k objects, Zipf α = 1.\n"
          "SIEVE cuts LRU's miss ratio by 15.5 % at a 10 % cache.\n"
          "All policies converge at very large caches, where compulsory misses dominate.")
p.font.size = Pt(12); p.font.color.rgb = GREY; p.font.name = FONT
notes(s, "This is our data, not the paper's. The shape matches: SIEVE tracks ARC, both well below LRU "
         "and FIFO.")

# ------------------------------------------------------------------ 17 popular ratio
s = add_slide("The metric that separates them: popular-object ratio", "reproduction")
picture(s, "fig_r2_popular_ratio_vs_size.png", 0.5, 1.5, width=7.6)
bullets(s, [
    "Fraction of the cache holding the C most requested objects",
    "At a 10 % cache: SIEVE 0.683, ARC 0.671, LRU 0.481",
    "Miss ratio compresses the difference; this metric shows it",
    "LFU leads here because it knows exact frequencies",
], left=8.3, top=1.8, width=4.5, size=13, space=8)
notes(s, "This is the paper's own metric and it is the clearest evidence that SIEVE keeps the right "
         "objects, not just a lucky number of them.")

# ------------------------------------------------------------------ 18 phase change
s = add_slide("Result 2: SIEVE spikes when popularity moves", "reproduction")
picture(s, "fig_r6_phase_change.png", 0.5, 1.5, width=7.6)
table(s, [
    ["peak after changeover", ""],
    ["LFU", "0.734"],
    ["SIEVE", "0.684"],
    ["ARC", "0.502"],
    ["LRU", "0.448"],
], left=8.4, top=1.75, width=4.2, size=12, row_h=0.4)
tb = s.shapes.add_textbox(Inches(8.4), Inches(4.0), Inches(4.4), Inches(2.2))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = ("Two Zipf populations joined at 50 % of the trace.\n"
          "SIEVE's spike is larger than LRU's — the hand is parked near the head while stale objects "
          "sit near the tail. LFU never recovers.")
p.font.size = Pt(12); p.font.color.rgb = GREY; p.font.name = FONT
notes(s, "This reproduces the paper's Fig. 10a qualitatively and it is the first clue about where the "
         "improvement should go.")

# ------------------------------------------------------------------ 19 honest negatives
s = add_slide("Two results that did not go the paper's way", "reproduction")
callout(s, "1. SIEVE did not beat ARC here.", 0.7, 1.55, 5.9, 0.6,
        fill=RGBColor(0xFB, 0xEE, 0xF0), accent=AMBER, size=15)
bullets(s, [
    "Stationary synthetic Zipf: ARC is 0.3–1.8 % better on most configurations",
    "SIEVE is best on 0 of 18 grid configurations (perfect LFU wins 12, ARC 6)",
    "Reasons: stationary traces favour ARC's adaptation; traces are 100–200k, not billions; "
    "our ARC has full-size ghosts",
], left=0.9, top=2.2, width=5.6, size=13, space=6)
callout(s, "2. SIEVE was not hurt by one-off scans.", 6.9, 1.55, 5.8, 0.6,
        fill=RGBColor(0xFB, 0xEE, 0xF0), accent=AMBER, size=15)
bullets(s, [
    "SIEVE stayed ahead of LRU at every scan fraction (0–50 %)",
    "One-off scan objects are exactly what quick demotion handles cheaply",
    "The paper's block traces contain re-scanned ranges; our loop workload is closer, and there SIEVE "
    "is still ahead of LRU",
], left=7.1, top=2.2, width=5.6, size=13, space=6)
callout(s, "Reporting these is what makes the positive results worth anything.", 0.7, 5.9, 12.0, 0.75,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=14)
notes(s, "If an examiner asks what went wrong, this slide is the answer, and it is deliberate: the "
         "comparison is bounded by the traces we can run.")

# ------------------------------------------------------------------ 20 where SIEVE loses
s = add_slide("The one place SIEVE loses to LRU", "gap")
table(s, [
    ["workload", "cache", "LRU", "SIEVE", "SIEVE vs LRU"],
    ["bursty", "1 %", "0.685", "0.632", "−7.7 %"],
    ["bursty", "10 %", "0.258", "0.299", "+15.9 %"],
    ["phase", "1 %", "0.569", "0.475", "−16.5 %"],
    ["phase", "10 %", "0.311", "0.361", "+15.8 %"],
    ["zipf 1.0", "10 %", "0.306", "0.268", "−12.4 %"],
], col_widths=[3.0, 1.8, 2.2, 2.2, 3.0], size=14, top=1.75, row_h=0.48)
callout(s, "Both losses are popularity-churn workloads at a 10 % cache — and both are predicted by the "
           "phase-change spike. A policy that gains 2 % on stationary traffic and loses 16 % under "
           "churn is a risky default.", 0.7, 5.1, 12.0, 1.1,
        fill=RGBColor(0xFB, 0xEE, 0xF0), accent=AMBER, size=14)
notes(s, "This is the evidence base for the improvement: not a hunch, not a weakness invented to "
         "justify a chapter.")

# ------------------------------------------------------------------ 21 gap analysis
s = add_slide("Three sources of evidence for the same gap", "gap")
table(s, [
    ["Category", "Evidence", "What it points at"],
    ["A. Authors admit it", "§4.2 new objects cannot prove popularity at small caches; "
                            "§7.2 no ghost, so not scan-resistant; §5.3 phase-change spike",
     "admission is blind"],
    ["B. We measured it", "SIEVE loses to LRU on bursty and phase at a 10 % cache; interval miss ratio "
                          "spikes to 0.684",
     "churn is the failure mode"],
    ["C. Inferred from design", "SIEVE's eviction is information-rich, its admission is information-free; "
                                "ARC/LIRS/TwoQ/S3-FIFO all use ghosts",
     "one cheap fix exists"],
], col_widths=[2.6, 7.4, 3.0], size=13, top=1.62, row_h=1.28)
notes(s, "Gap analysis is only useful if the three categories agree. Here they do, and they point at "
         "the same missing piece: a memory of what was just evicted.")

# ------------------------------------------------------------------ 22 candidates
s = add_slide("Four candidates, one criterion", "improvement")
table(s, [
    ["Candidate", "Mechanism", "Expected", "Cost"],
    ["SIEVE-G", "bounded ghost of evicted ids; a ghost hit is admitted with visited = 1",
     "fix churn and small caches", "1 hash probe/miss, no per-object metadata, 1 parameter"],
    ["SIEVE-F", "2-bit saturating visit counter instead of 1 bit", "protect repeated hits",
     "1 extra bit, longer sweeps"],
    ["SIEVE-Seg", "10 % admission FIFO + main SIEVE + ghost (S3-FIFO shape)", "sharper demotion",
     "2 structures, 2 parameters, more code"],
    ["SIEVE-AR", "reset the hand to the tail when windowed miss ratio jumps", "fix phase spike",
     "3 ints/cache, 1 parameter, discards position"],
], col_widths=[2.1, 5.0, 2.6, 3.3], size=12, top=1.7, row_h=0.95)
callout(s, "Selection rule, fixed in advance: better mean, no material regression, statistically "
           "significant, at most one parameter and no per-object metadata.", 0.7, 6.0, 12.0, 0.8,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=13)
notes(s, "The fourth criterion is what stops the project from simply rebuilding ARC under a new name.")

# ------------------------------------------------------------------ 23 SIEVE-G design
s = add_slide("SIEVE-G: one extra chance for a returning object", "improvement")
code = ("on hit(x):    x.visited = 1\n"
        "on evict(v):  ghost.push(v)\n"
        "on miss(x):\n"
        "    if x in ghost:\n"
        "        admit(x, visited = 1)\n"
        "        ghost.remove(x)\n"
        "    else:\n"
        "        admit(x, visited = 0)")
box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(1.6), Inches(5.6), Inches(3.0))
box.fill.solid(); box.fill.fore_color.rgb = RGBColor(0xF4, 0xF6, 0xF9)
box.line.color.rgb = RGBColor(0xC7, 0xCF, 0xD9); box.shadow.inherit = False
tf = box.text_frame; tf.word_wrap = True
tf.margin_left = Inches(0.18); tf.margin_top = Inches(0.14)
for i, line in enumerate(code.split("\n")):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.font.size = Pt(13); p.font.name = "Consolas"
    p.alignment = PP_ALIGN.LEFT
    p.font.color.rgb = AMBER if ("ghost" in line or "visited = 1" in line) else NAVY
bullets(s, [
    "Why: a re-reference inside the ghost window is direct evidence of popularity",
    "One extra sweep of protection is exactly what SIEVE never gives a returning object",
    "Not ARC: one queue, one hand, one bit, no adaptive target size",
    "Ghost holds ids, not data, and lives outside the cache",
], left=6.6, top=1.7, width=6.1, size=14, space=8)
callout(s, "A unit test caught a subtlety: decide admission BEFORE the eviction pushes the victim into "
           "the ghost, or a full ghost evicts the very id you are looking up.", 0.7, 5.35, 12.0, 1.0,
        fill=RGBColor(0xFB, 0xEE, 0xF0), accent=AMBER, size=13)
notes(s, "This is a two-line change to the algorithm plus a ghost structure. The hit path is byte-for-byte "
         "identical to SIEVE, so the no-locking property survives.")

# ------------------------------------------------------------------ 24 ablation
s = add_slide("Choosing the parameter on evidence", "improvement")
table(s, [
    ["ghost size (× C)", "0 (SIEVE)", "0.25", "0.5", "1", "2", "4"],
    ["zipf 1.0", "0.4643", "0.4623", "0.4662", "0.4707", "0.4789", "0.4899"],
    ["scan", "0.5703", "0.5670", "0.5689", "0.5725", "0.5772", "0.5858"],
    ["phase", "0.4864", "0.4690", "0.4720", "0.4750", "0.4829", "0.4926"],
], col_widths=[2.6, 1.6, 1.4, 1.4, 1.4, 1.4, 1.4], size=13, top=1.75, row_h=0.5, first_col_bold=True)
bullets(s, [
    "A small ghost wins; at 4× the cache the ghost becomes a second cache and loses to no ghost",
    "Chosen: 0.25 × C, i.e. 0.25 ids per cached object, 2 B amortised per object",
    "Adaptive-reset threshold (SIEVE-AR): tight thresholds tie; the detector never fires on "
    "stationary traffic (asserted in the tests)",
    "Parameters frozen before the final comparison — no tuning on the test set",
], top=3.9, size=14, space=8)
notes(s, "The U-shape is the interesting part: too small and you forget, too large and you keep "
         "re-admitting weak objects.")

# ------------------------------------------------------------------ 25 candidate results
s = add_slide("SIEVE-G wins, and nothing else survives", "results")
picture(s, "fig_i1_candidates_vs_sieve.png", 0.4, 1.5, width=7.9)
table(s, [
    ["mean over 16 configs", "miss ratio"],
    ["SIEVE-G", "0.5039"],
    ["SIEVE-GAR", "0.5049"],
    ["ARC", "0.5062"],
    ["S3-FIFO", "0.5064"],
    ["SIEVE", "0.5161"],
    ["LRU", "0.5667"],
], left=8.6, top=1.7, width=4.1, size=12, row_h=0.38)
notes(s, "Nine algorithms, nine workloads, two cache sizes, three seeds: 486 replays. SIEVE-G is the "
         "best of the nine, ahead of ARC and S3-FIFO.")

# ------------------------------------------------------------------ 26 where the gain is
s = add_slide("The gain lands exactly where the loss was", "results")
table(s, [
    ["workload", "cache", "SIEVE", "SIEVE-G", "change"],
    ["bursty", "10 %", "0.2952", "0.2475", "−16.2 %"],
    ["phase", "10 %", "0.3558", "0.2940", "−17.4 %"],
    ["zipf 1.0", "10 %", "0.2663", "0.2618", "−1.7 %"],
    ["scan", "10 %", "0.4137", "0.4066", "−1.7 %"],
    ["uniform", "10 %", "0.9012", "0.9010", "−0.02 %"],
    ["mean, all 16 configs", "—", "0.5161", "0.5039", "−3.20 %"],
], col_widths=[3.6, 1.8, 2.2, 2.2, 2.2], size=14, top=1.7, row_h=0.48)
callout(s, "Paired t-test on 48 configuration-seed pairs: t = −4.92, p = 1.0 × 10⁻⁵.\n"
           "On bursty at a 10 % cache SIEVE-G (0.2475) is now better than LRU (0.2573) and level with "
           "ARC (0.2446).", 0.7, 5.35, 12.0, 1.1,
        fill=RGBColor(0xE8, 0xF3, 0xF5), accent=TEAL, size=14)
notes(s, "The two red cells of the earlier slide are gone. On stationary traffic the change is a "
         "consistent one to two percent; on uniform traffic, nothing happens, which is the correct "
         "behaviour.")

# ------------------------------------------------------------------ 27 why others lost
s = add_slide("Why the other three were rejected", "results")
table(s, [
    ["Candidate", "Result", "Verdict"],
    ["SIEVE-F (2-bit counter)", "+0.24 % mean (worse); no effect on 12 of 16 configs",
     "survival depends on whether an object was hit, not how often"],
    ["SIEVE-Seg (segmented)", "−0.76 % mean but +4.6 % at zipf 1.2 / 10 % and +0.8 % on uniform",
     "the reserved segment wastes space when there is nothing to prove"],
    ["SIEVE-AR (hand reset)", "−14.7 % on bursty, but +3.2 % on scan and p = 0.069 overall",
     "a reset discards positional information that scans need"],
    ["SIEVE-GAR (G + AR)", "−3.00 % mean, better on phase, inherits the scan penalty",
     "a second parameter for no reliable gain"],
], col_widths=[2.8, 5.6, 3.6], size=13, top=1.7, row_h=1.15)
notes(s, "A rejected candidate is still a result. SIEVE-AR is the interesting one: it fixes the phase "
         "change but damages scans, which is why the ghost alone was chosen.")

# ------------------------------------------------------------------ 28 cost
s = add_slide("What it costs", "results")
table(s, [
    ["", "ns/request (1 % cache)", "ns/request (10 % cache)", "metadata per object"],
    ["LRU", "1,391", "1,237", "16 B"],
    ["SIEVE", "2,157", "1,845", "17 B"],
    ["ARC", "2,467", "2,339", "17 B + 2 ghosts"],
    ["SIEVE-G", "2,820", "2,516", "17 B + 0.25C ids, outside the cache"],
    ["S3-FIFO", "2,896", "2,730", "17 B + ghost"],
], col_widths=[2.4, 3.2, 3.2, 3.2], size=13, top=1.7, row_h=0.5, first_col_bold=True)
bullets(s, [
    "31–36 % more Python CPU per request — one hash probe and one push on the miss path",
    "Zero extra metadata in the cache: the ghost holds ids, not objects",
    "Hit path unchanged, so SIEVE's no-locking property survives",
    "In C the probe is nanoseconds; this harness cannot show that, so no throughput claim is made",
], top=4.35, size=14, space=7)
notes(s, "Be blunt about the cost. The Python number overstates a hash probe, but the honest statement is "
         "that we did not measure throughput.")

# ------------------------------------------------------------------ 29 limitations
s = add_slide("Limits of what we can claim", "limitations")
bullets(s, [
    "No production traces: the improvement is shown on synthetic workloads that follow the paper's "
    "description of web traffic, not on CDN or KV traces",
    "Python timing only: no throughput or scalability result",
    "One ghost design: FIFO, id-only; counting or Bloom-filter ghosts untested",
    "Two parameters now exist in the family (ghost size, reset threshold); SIEVE-G needs one, which "
    "weakens the 'zero parameter' property",
    "The ablation set was small and frozen; a different set could reorder SIEVE-G and SIEVE-GAR "
    "(3.20 % vs 3.00 %)",
], size=15, space=10)
notes(s, "A conditional claim is stronger than an overreaching one: if a workload has popularity churn "
         "at moderate cache sizes, a ghost-assisted admission filter should help, for the mechanistic "
         "reason we measured.")

# ------------------------------------------------------------------ 30 conclusion
s = add_slide("What this project establishes", "conclusion")
bullets(s, [
    "The reconstruction is faithful: 35,000 requests, identical hit/miss, evictions, contents and hand "
    "position against a naive transcription of Algorithm 1",
    "SIEVE's efficiency reproduces: 14.3 % mean reduction of FIFO's miss ratio vs 8.3 % for CLOCK",
    "Its mechanism reproduces: hand in the top quarter 76.7 % of the time; popular-object ratio 0.683 vs "
    "LRU's 0.481; phase spike larger than LRU's",
    "Its weakness is real and measurable: −16 % vs LRU on churn workloads",
    "A two-line change fixes it: SIEVE-G, −3.20 % mean, −16.2 % on bursty, −17.4 % on phase, p = 10⁻⁵, "
    "zero extra metadata",
    "Best of nine algorithms on the grid, ahead of ARC and S3-FIFO",
], size=15, space=10)
notes(s, "Close on the method: faithfulness can be proved in a sandbox, efficiency claims need the "
         "paper's traces, and a limitation can be found and repaired without them.")

# ------------------------------------------------------------------ 31 future work
s = add_slide("Next steps", "future work")
bullets(s, [
    "Run SIEVE-G on the paper's public traces with libCacheSim — it is a drop-in: one hook on eviction, "
    "one on admission",
    "Counting or Bloom-filter ghost: does re-reference count beat presence?",
    "Make the ghost size adaptive from the ghost hit rate, removing the last parameter",
    "Combine with segmentation only at small caches, gated on ghost hit rate",
    "Measure throughput in C / CacheLib to price the extra hash probe",
    "Re-run the paper's Belady experiment with SIEVE-G as the primitive",
], size=15, space=10)
notes(s, "The first item is the one that converts this into a claim about real traffic.")

# ------------------------------------------------------------------ 32 references
s = add_slide("Sources", "references")
bullets(s, [
    "Zhang, Yang, Yue, Vigfusson, Rashmi. SIEVE is Simpler than LRU. USENIX NSDI '24.",
    "cacheMon. NSDI24-SIEVE: simulator, traces, prototypes (Apache-2.0). github.com/cacheMon/NSDI24-SIEVE",
    "cacheMon. libCacheSim: a high-performance cache simulator.",
    "Yang et al. FIFO Queues are All You Need for Cache Eviction. ACM SOSP '23 (S3-FIFO).",
    "Megiddo, Modha. ARC: A Self-Tuning, Low Overhead Replacement Cache. USENIX FAST '03.",
    "Johnson, Shasha. 2Q. VLDB '94.   Jiang, Zhang. LIRS. SIGMETRICS '02.",
    "Belady. A Study of Replacement Algorithms for a Virtual-Storage Machine. IBM SJ, 1966.",
], size=13, space=8)
callout(s, "Full register with URLs, licences and usage: REFERENCES.md.  "
           "Every number in this deck comes from a CSV in SIEVE_Experimental_Results/.", 0.7, 5.9,
        12.0, 0.8, size=13)
notes(s, "No figure or number in this deck is invented; each traces to a CSV or to the paper, and the "
         "paper's values are always labelled.")

# ------------------------------------------------------------------ 33 backup
s = add_slide("Backup: what is in the repository", "appendix")
table(s, [
    ["Artefact", "Content"],
    ["SIEVE_Research_Report.pdf", "37-page report: analysis, implementation, reproduction, improvement"],
    ["SIEVE_Original_Implementation.ipynb", "reconstruction, 6 validation groups, experiments E1–E6"],
    ["SIEVE_Improved_Implementation.ipynb", "gap analysis, 4 candidates, ablations, benchmarking E7–E11"],
    ["SIEVE_Experimental_Results/", "11 CSV result files, 9 figures, cost and statistics tables"],
    ["src/sievesim/ + tests/", "package (7 algorithms, 5 variants) + 11 validation groups"],
    ["README.md, REFERENCES.md, requirements.txt", "setup, execution order, source register, dependencies"],
], col_widths=[4.4, 7.6], size=13, top=1.75, row_h=0.62)
notes(s, "Every claim in the deck is reproducible from these files: two notebooks, about two minutes "
         "each, fixed seeds.")

prs.save(OUT)
print("saved", OUT, len(prs.slides._sldIdLst), "slides")
