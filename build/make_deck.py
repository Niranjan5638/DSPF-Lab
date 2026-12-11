"""Build SIEVE_Research_Presentation.pptx in the DSPF course presentation format.

Required format (professor's instructions):
    1 Introduction
    2 Baseline Paper
    3 Research Motivation
    4 Proposed Methodology
    5 Improvements
    6 Experimental Results
    7 Conclusion
    8 Future Work

Design system derived from the official IIIT Bhopal logo (fetched from
iiitbhopal.ac.in): deep indigo #1A1650, green #1E8A3B, amber #F2A03D on white.
Every content slide carries the institute logo, the section number out of eight,
and a progress strip so the required format is visible on every slide.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

ROOT = "/scratch/work/proj"
OUT = "/scratch/work/repo2/SIEVE_Research_Presentation.pptx"
FIG = "/scratch/work/repo2/SIEVE_Experimental_Results/figures"
LOGO = "/scratch/work/logos/logo_b.png"

NAVY = RGBColor(0x1A, 0x16, 0x50)
NAVY_D = RGBColor(0x0E, 0x0B, 0x33)
ORANGE = RGBColor(0xF2, 0xA0, 0x3D)          # graphics only (rules, bars, fills)
AMBER_TXT = RGBColor(0x8A, 0x45, 0x00)       # amber for TEXT on light grounds (5.9:1 on white)
FOOT = RGBColor(0x55, 0x5D, 0x6B)            # footer text (7.0:1 on white)
GREEN = RGBColor(0x1E, 0x8A, 0x3B)
GREY = RGBColor(0x5A, 0x62, 0x72)
MID = RGBColor(0x8A, 0x92, 0xA2)
LIGHT = RGBColor(0xF3, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CODEBG = RGBColor(0xF5, 0xF6, 0xFA)
FONT = "Calibri"
MONO = "Consolas"

SECTIONS = [
    "Introduction",
    "Baseline Paper",
    "Research Motivation",
    "Proposed Methodology",
    "Improvements",
    "Experimental Results",
    "Conclusion",
    "Future Work",
]

W, H = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]

LOGO_AR = Image.open(LOGO).size[0] / Image.open(LOGO).size[1]   # width / height


def logo(s, left, top, height, transparency=None):
    return s.shapes.add_picture(LOGO, Inches(left), Inches(top),
                                height=Inches(height),
                                width=Inches(height * LOGO_AR))


def section_strip(s, idx):
    """Eight ticks showing which of the eight required sections we are in."""
    x, y, w, gap = 8.05, 0.30, 0.42, 0.08
    for i in range(8):
        col = ORANGE if i == idx else RGBColor(0xDD, 0xE1, 0xE8)
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + i * (w + gap)),
                                Inches(y), Inches(w), Inches(0.09))
        sh.fill.solid(); sh.fill.fore_color.rgb = col
        sh.line.fill.background(); sh.shadow.inherit = False


def content_slide(title, sec_idx, subtitle=None, kicker=None):
    """A content slide. sec_idx=None produces a neutral slide (no section number)."""
    s = prs.slides.add_slide(BLANK)
    # logo top-left
    logo(s, 0.52, 0.28, 0.52)
    # section kicker
    tb = s.shapes.add_textbox(Inches(1.20), Inches(0.30), Inches(6.7), Inches(0.28))
    p = tb.text_frame.paragraphs[0]
    if kicker is None:
        kicker = (f"SECTION {sec_idx + 1} OF 8  ·  {SECTIONS[sec_idx].upper()}"
                  if sec_idx is not None else "REFERENCES  ·  ARTEFACTS  ·  ACKNOWLEDGEMENTS")
    p.text = kicker
    p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = AMBER_TXT; p.font.name = FONT
    if sec_idx is not None:
        section_strip(s, sec_idx)
    # title
    tb = s.shapes.add_textbox(Inches(0.52), Inches(0.80), Inches(12.3), Inches(0.52))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(25); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
    if subtitle:
        tb2 = s.shapes.add_textbox(Inches(0.52), Inches(1.28), Inches(12.3), Inches(0.30))
        tf2 = tb2.text_frame; tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(12); p2.font.color.rgb = GREY; p2.font.name = FONT
    rule_y = 1.66 if subtitle else 1.52
    ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.52), Inches(rule_y), Inches(0.9), Pt(3.2))
    ln.fill.solid(); ln.fill.fore_color.rgb = ORANGE; ln.line.fill.background(); ln.shadow.inherit = False
    ln2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.42), Inches(rule_y), Inches(11.4), Pt(1.2))
    ln2.fill.solid(); ln2.fill.fore_color.rgb = RGBColor(0xD8, 0xDD, 0xE6)
    ln2.line.fill.background(); ln2.shadow.inherit = False
    # footer
    tb = s.shapes.add_textbox(Inches(0.52), Inches(7.06), Inches(10.0), Inches(0.28))
    p = tb.text_frame.paragraphs[0]
    p.text = ("SIEVE: reproduction, evaluation and improvement  ·  DSPF  ·  "
              "Niranjan Rao  ·  MTech AI, IIIT Bhopal")
    p.font.size = Pt(9); p.font.color.rgb = FOOT; p.font.name = FONT
    tb = s.shapes.add_textbox(Inches(12.2), Inches(7.06), Inches(0.65), Inches(0.28))
    p = tb.text_frame.paragraphs[0]
    p.text = str(len(prs.slides._sldIdLst))
    p.alignment = PP_ALIGN.RIGHT
    p.font.size = Pt(9.5); p.font.color.rgb = FOOT; p.font.name = FONT
    return s


def bullets(s, items, left=0.55, top=1.80, width=6.0, height=None, size=14.5,
            color=NAVY, space=7, marker="square"):
    if height is None:
        height = max(0.8, min(4.9, 6.92 - top))
    tb = s.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for it in items:
        text, lvl = (it if isinstance(it, tuple) else (it, 0))
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = lvl
        if lvl:
            p.text = "     ·  " + text
            p.font.size = Pt(size - 2)
            p.font.color.rgb = GREY
        else:
            p.text = ("▪  " if marker == "square" else "—  ") + text
            p.font.size = Pt(size)
            p.font.color.rgb = color
        p.font.name = FONT
        p.space_after = Pt(space)
    return tb


def table(s, rows, left=0.55, top=1.85, width=12.2, col_widths=None,
          size=12.5, row_h=0.36, first_col_bold=True, highlight=None):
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
            cell.margin_left = Inches(0.09); cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(size); p.font.name = FONT
            if r == 0:
                p.font.bold = True; p.font.color.rgb = WHITE
                cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
            else:
                p.font.color.rgb = NAVY
                p.font.bold = bool(first_col_bold and c == 0)
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if r % 2 else LIGHT
    return shp


def figure(s, name, left, top, width, caption=None):
    path = os.path.join(FIG, name)
    s.shapes.add_picture(path, Inches(left), Inches(top), width=Inches(width))
    if caption:
        iw, ih = Image.open(path).size
        cap_top = top + width * ih / iw + 0.05
        tb = s.shapes.add_textbox(Inches(left), Inches(cap_top), Inches(width), Inches(0.4))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = caption
        p.font.size = Pt(10); p.font.color.rgb = FOOT; p.font.name = FONT
        p.italic = True


def callout(s, text, left, top, width, height, accent=ORANGE, size=12.5, fill=None):
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                             Inches(width), Inches(height))
    box.fill.solid(); box.fill.fore_color.rgb = fill or RGBColor(0xFD, 0xF4, 0xE7)
    box.line.color.rgb = accent; box.line.width = Pt(1.1)
    box.shadow.inherit = False
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.16); tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.08); tf.margin_bottom = Inches(0.06)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = PP_ALIGN.LEFT
        p.font.size = Pt(size); p.font.color.rgb = NAVY; p.font.name = FONT
    return box


def code_box(s, lines, left, top, width, height, size=11.5):
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                             Inches(width), Inches(height))
    box.fill.solid(); box.fill.fore_color.rgb = CODEBG
    box.line.color.rgb = RGBColor(0xD8, 0xDD, 0xE6); box.line.width = Pt(1)
    box.shadow.inherit = False
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.18); tf.margin_top = Inches(0.12)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = PP_ALIGN.LEFT
        p.font.size = Pt(size); p.font.name = MONO
        p.font.color.rgb = AMBER_TXT if "#" in line else NAVY
    return box


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


# =============================================================== 1 title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background(); bg.shadow.inherit = False
acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.15), 0, Inches(0.22), prs.slide_height)
acc.fill.solid(); acc.fill.fore_color.rgb = ORANGE; acc.line.fill.background(); acc.shadow.inherit = False
acc2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.45), 0, Inches(0.10), prs.slide_height)
acc2.fill.solid(); acc2.fill.fore_color.rgb = GREEN; acc2.line.fill.background(); acc2.shadow.inherit = False
logo(s, 0.95, 0.62, 1.15)
tb = s.shapes.add_textbox(Inches(2.35), Inches(0.72), Inches(8.4), Inches(1.0))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Indian Institute of Information Technology, Bhopal"
p.font.size = Pt(17); p.font.bold = True; p.font.color.rgb = WHITE; p.font.name = FONT
p2 = tf.add_paragraph()
p2.text = "Data Structures and Programming Fundamentals  ·  MTech Artificial Intelligence, First Year"
p2.font.size = Pt(12.5); p2.font.color.rgb = RGBColor(0xD6, 0xDB, 0xEC); p2.font.name = FONT

tb = s.shapes.add_textbox(Inches(0.95), Inches(2.35), Inches(9.9), Inches(2.0))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "SIEVE: Reproducing, Evaluating\nand Improving a Turn-Key\nCache Eviction Algorithm"
p.font.size = Pt(32); p.font.bold = True; p.font.color.rgb = WHITE; p.font.name = FONT
tb = s.shapes.add_textbox(Inches(0.95), Inches(4.62), Inches(9.9), Inches(0.4))
tf = tb.text_frame; tf.word_wrap = True
p2 = tf.paragraphs[0]
p2.text = "Reproduction study of Zhang, Yang, Yue, Vigfusson & Rashmi, USENIX NSDI 2024"
p2.font.size = Pt(14); p2.font.color.rgb = ORANGE; p2.font.name = FONT
tb = s.shapes.add_textbox(Inches(0.95), Inches(5.25), Inches(9.6), Inches(1.4))
tf = tb.text_frame; tf.word_wrap = True
for i, line in enumerate(["Presented by: Cheruku Niranjan Rao",
                          "Course: Data Structures and Programming Fundamentals (DSPF)",
                          "Date: 11 December 2026"]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.font.size = Pt(13.5); p.font.color.rgb = RGBColor(0xE8, 0xEC, 0xF6); p.font.name = FONT
notes(s, "Good morning. This is a reproduction and improvement study of SIEVE, a cache eviction algorithm "
         "published at NSDI 2024. The talk follows the course format: introduction, baseline paper, "
         "research motivation, proposed methodology, improvements, experimental results, conclusion, "
         "future work.")

# =============================================================== 2 agenda
s = content_slide("Presentation outline", None, "The eight required sections and what each one covers",
                  kicker="DSPF  ·  PRESENTATION FORMAT AND STRUCTURE")
rows = [["#", "Section", "What it covers", "Slide"]]
plan = [("1", "Introduction", "Web caching, eviction, why the miss ratio matters", "3"),
        ("2", "Baseline Paper", "SIEVE: algorithm, data structures, reported results", "4–5"),
        ("3", "Research Motivation", "Why reproduce it; the weakness the evidence exposed", "6"),
        ("4", "Proposed Methodology", "Pipeline, validation, experiment design", "7–8"),
        ("5", "Improvements", "Four candidates, SIEVE-G design, parameter choice", "9–10"),
        ("6", "Experimental Results", "Reproduction, mechanism, improvement, cost", "11–13"),
        ("7", "Conclusion", "What the project establishes", "14"),
        ("8", "Future Work", "What to do next", "15")]
for p_ in plan: rows.append(list(p_))
table(s, rows, col_widths=[0.7, 3.0, 7.4, 1.1], size=13, top=1.95, row_h=0.52)
notes(s, "Eight sections as required, in fifteen slides. Sections 1 and 2 set up the problem and the paper; "
         "3 and 4 explain what I did; 5 and 6 are the contribution and the evidence.")

# =============================================================== 3 introduction
s = content_slide("A cache is a bet on the future", 0)
bullets(s, [
    "Web caches — CDN edge nodes and in-memory key-value stores (Memcached, Pelikan, CacheLib) — "
    "serve repeated requests without touching the origin",
    "Every request is a hit (served from memory) or a miss (fetched from the backend); efficiency is "
    "the object miss ratio = misses / requests, and the byte miss ratio weights each request by size",
    "When the cache is full, every miss forces a choice: which object to throw away",
    "Web popularity is Zipfian (1/i^α, α ≈ 0.55–1.5): most objects are requested once, so cheap and "
    "fast removal of one-hit wonders matters more than perfect ordering of the popular ones",
], width=7.0, size=14)
callout(s, "That choice — the eviction algorithm — is the entire problem.", 0.55, 5.55, 7.0, 0.55,
        accent=ORANGE, size=14)
callout(s, "Scale of the problem\nNetflix: 18,000 servers caching 14 PB\n"
           "Twitter: hundreds of clusters, hundreds of TB of DRAM\n"
           "One percentage point of miss ratio is a real bill",
        7.85, 1.85, 4.9, 1.75, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
callout(s, "Deployment reality\nProduction systems run FIFO, LRU or CLOCK.\n"
           "Complex policies exist but are rarely deployed.",
        7.85, 3.80, 4.9, 1.4, accent=NAVY, size=12, fill=LIGHT)
callout(s, "So the question is: better efficiency\nwithout more complexity?", 7.85, 5.40, 4.9, 0.7,
        accent=ORANGE, size=13)
notes(s, "Two axes matter: efficiency (miss ratio) and throughput. The power-law shape of web traffic is "
         "what makes quick demotion the winning idea.")

# =============================================================== 4 baseline paper
s = content_slide("The baseline paper", 1,
                  "SIEVE is Simpler than LRU: an Efficient Turn-Key Eviction Algorithm for Web Caches")
rows = [["Item", "Detail"],
        ["Authors / venue", "Zhang, Yang, Yue, Vigfusson, Rashmi  ·  USENIX NSDI 2024"],
        ["Artefacts", "simulator + prototypes: github.com/cacheMon/NSDI24-SIEVE (Apache-2.0)"],
        ["Claim 1 — simpler", "one queue, one bit, one hand; 4 / 9 / 3 lines; 17 B per object"],
        ["Claim 2 — deployable", "patched into five production libraries, < 20 lines on average"],
        ["Claim 3 — efficient", "beats 9 state-of-the-art algorithms on > 45 % of 1,559 traces"],
        ["Claim 4 — scalable", "2× throughput of an optimised 16-thread LRU; +17 % at one thread"],
        ["Claim 5 — a primitive", "ARC-SIEVE cuts ARC's miss ratio by 3.7 % mean, up to 62.5 %"]]
table(s, rows, col_widths=[3.1, 9.1], size=12.5, top=1.95, row_h=0.46)
callout(s, "Evaluation: 1,559 traces, 7 datasets, 247 billion requests. The paper is the authority for "
           "the algorithm and for every number quoted here; our own measurements are labelled separately.",
        0.55, 6.20, 12.2, 0.62, accent=GREEN, size=11.5, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Five claims, each of which the project tests against what an environment without the production "
         "traces can actually verify.")

# =============================================================== 5 algorithm
s = content_slide("SIEVE: one queue, one bit, one hand", 1)
x0, y0, cw, ch = 0.62, 2.05, 1.55, 0.72
labels = ["new", "", "", "", "", "old"]
shades = [RGBColor(0xD9, 0xDE, 0xF2), RGBColor(0xE6, 0xE9, 0xF6), RGBColor(0xF1, 0xF2, 0xF9),
          RGBColor(0xE4, 0xE7, 0xEC), RGBColor(0xD5, 0xDA, 0xE2), RGBColor(0xC6, 0xCC, 0xD8)]
for i, lab in enumerate(labels):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x0 + i * cw), Inches(y0),
                            Inches(cw - 0.06), Inches(ch))
    sh.fill.solid(); sh.fill.fore_color.rgb = shades[i]
    sh.line.color.rgb = RGBColor(0xB8, 0xC2, 0xD2); sh.shadow.inherit = False
    p = sh.text_frame.paragraphs[0]
    p.text = lab; p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
tb = s.shapes.add_textbox(Inches(x0), Inches(1.74), Inches(5.0), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "head — new objects enter here"
p.font.size = Pt(11.5); p.font.bold = True; p.font.color.rgb = AMBER_TXT; p.font.name = FONT
tb = s.shapes.add_textbox(Inches(x0 + 5 * cw - 1.3), Inches(2.86), Inches(2.0), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "tail — oldest"
p.font.size = Pt(11); p.font.color.rgb = NAVY; p.font.name = FONT
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x0 + 0.9), Inches(3.10), Inches(5.6), Inches(0.22))
ar.fill.solid(); ar.fill.fore_color.rgb = NAVY; ar.line.fill.background(); ar.shadow.inherit = False
tb = s.shapes.add_textbox(Inches(x0), Inches(3.36), Inches(6.8), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "the hand walks from the tail towards the head, clearing visited bits"
p.font.size = Pt(11); p.font.color.rgb = FOOT; p.font.name = FONT
bullets(s, [
    "Hit: set the visited bit. Nothing moves. No lock.",
    "Miss with room: insert at the head, visited = 0",
    "Miss when full: the hand clears bits of survivors and evicts the first clear one",
    "A survivor keeps its position — the single difference from CLOCK",
], left=0.55, top=3.85, width=6.6, size=12.5, space=5)
code_box(s, [
    "if x in T:            # hit",
    "    x.visited = 1",
    "else:                 # miss",
    "    if |T| == C:",
    "        o = hand or tail",
    "        while o.visited:",
    "            o.visited = 0",
    "            o = o.prev",
    "        hand = o.prev; evict(o)",
    "    insert_head(x)",
    "    x.visited = 0",
], 7.45, 1.95, 5.3, 2.75, size=10.5)
callout(s, "Trace, capacity 3: 1,2,3,1,4,5 → the hand skips the reused 1 and evicts 2, the object that "
           "was never requested again. O(1) per hit, O(1) amortised per miss.",
        7.45, 4.95, 5.3, 1.15, accent=ORANGE, size=11.5)
notes(s, "The queue self-partitions: new objects cluster at the head, proven objects drift to the tail, "
         "and the hand sweeps through the proven ones quickly. The trace is asserted in the test suite.")

# =============================================================== 6 motivation
s = content_slide("Why reproduce it — and where the evidence pointed", 2,
                  "SIEVE loses to plain LRU on exactly two of nine synthetic workload families, both with "
                  "popularity churn")
rows = [["Workload", "Cache", "LRU", "SIEVE", "SIEVE vs LRU"],
        ["bursty (popularity churn)", "10 %", "0.258", "0.299", "+15.9 %"],
        ["phase (distribution change)", "10 %", "0.311", "0.361", "+15.8 %"],
        ["zipf 1.0 (stationary)", "10 %", "0.306", "0.268", "−12.4 %"],
        ["scan (one-off scans)", "10 %", "0.464", "0.415", "−10.5 %"]]
table(s, rows, col_widths=[4.6, 1.6, 2.0, 2.0, 2.4], size=12.5, top=1.95, row_h=0.42)
bullets(s, [
    "Objectives: rebuild SIEVE faithfully, validate the rebuild independently, reproduce what the "
    "environment allows, then find a limitation from evidence and fix it without losing simplicity",
    "Author-acknowledged causes: new objects cannot prove popularity (§4.2), no ghost cache so no "
    "recognition of returning objects (§7.2), larger spike after a phase change (§5.3)",
    "Inferred from the design: SIEVE's eviction is information-rich, its admission is information-free",
], top=4.35, width=12.2, size=12.5, space=5)
callout(s, "A policy that gains 2 % on stationary traffic and loses 16 % under churn is a risky default — "
           "and the paper's own diagnosis points at the same missing piece.",
        0.55, 6.25, 12.2, 0.6, accent=ORANGE, size=12)
notes(s, "This slide is the pivot of the talk: the improvement answers measured evidence, not a preference "
         "for novelty.")

# =============================================================== 7 methodology
s = content_slide("Research pipeline, and how the rebuild was validated", 3)
stages = [("Understand", "read the paper,\nextract Alg. 1"), ("Reconstruct", "Python package:\n7 algorithms"),
          ("Validate", "request-by-request\nvs pseudocode"), ("Reproduce", "6 experiments,\ntiered 1–3"),
          ("Improve", "4 candidates,\nablation, benchmark")]
x, y, w, h, gap = 0.55, 1.80, 2.25, 1.05, 0.28
for i, (name, desc) in enumerate(stages):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + i * (w + gap)), Inches(y),
                            Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = NAVY if i % 2 == 0 else RGBColor(0x2A, 0x25, 0x6E)
    sh.line.fill.background(); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = f"{i + 1}. {name}"; p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(13.5); p.font.bold = True; p.font.color.rgb = WHITE; p.font.name = FONT
    p2 = tf.add_paragraph(); p2.text = desc; p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(10); p2.font.color.rgb = RGBColor(0xD5, 0xD9, 0xEA); p2.font.name = FONT
    if i < len(stages) - 1:
        ch_ = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + i * (w + gap) + w + 0.03),
                                 Inches(y + h / 2 - 0.11), Inches(0.22), Inches(0.22))
        ch_.fill.solid(); ch_.fill.fore_color.rgb = ORANGE
        ch_.line.fill.background(); ch_.shadow.inherit = False
code_box(s, [
    "for cap in (1,2,3,5,8,16,32):",
    "  fast, ref = SIEVE(cap), NaiveSIEVE(cap)",
    "  for x in random_trace:",
    "    assert fast.access(x) == ref.access(x)",
    "    assert fast.evictions == ref.evictions",
    "    assert set(fast.keys()) == set(ref.visited)",
    "    assert fast_hand_id == ref.hand",
], 0.55, 3.15, 6.2, 1.95, size=10)
callout(s, "35,000 requests compared with a naive transcription of Algorithm 1: identical hit/miss, "
           "evictions, cache contents and hand position — zero mismatches.",
        0.55, 5.25, 6.2, 1.0, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
bullets(s, [
    "Slot arena instead of object graph: no allocation per request, one bytearray for the visited bits",
    "A single hook changes only admission, so variants cannot contaminate the original",
    "Tests found two real bugs: ARC ghost deletion order, S3-FIFO capacity overshoot",
], left=7.05, top=3.15, width=5.7, size=12, space=6)
notes(s, "The middle box is the decisive evidence: the same behaviour as the paper's own pseudocode, "
         "request by request, including where the hand points.")

# =============================================================== 8 design
s = content_slide("Experimental design", 3)
rows = [["Element", "Choice", "Why"],
        ["Workloads", "Zipf α ∈ {0.6, 0.8, 1.0, 1.2}, uniform, scan, loop, phase change, bursty",
         "the paper's model plus the cases it warns about"],
        ["Traces", "100k–200k requests over 20,000 objects, fixed seeds",
         "long enough for the miss ratio to stabilise"],
        ["Cache sizes", "0.2 %–80 % of the population; 1 % and 10 % for the grid",
         "matches the paper's reporting points"],
        ["Algorithms", "SIEVE + FIFO, LRU, CLOCK, LFU, ARC, S3-FIFO; four variants",
         "three external baselines, not only the parent"],
        ["Metrics", "object / byte miss ratio, popular-object ratio, interval miss ratio, ns/request",
         "efficiency, mechanism and cost"],
        ["Fairness", "identical trace array, capacity and sizes; 3 seeds per configuration",
         "a comparison may differ only in the algorithm"],
        ["Tiers", "1 exact · 2 close (synthetic trace) · 3 approximation",
         "states what was and was not reproduced"]]
table(s, rows, col_widths=[2.4, 6.6, 3.4], size=11.5, top=1.90, row_h=0.55)
callout(s, "Not reproducible here: §4.2 (1,559 production traces) and §4.3 (CacheLib throughput). "
           "Both are reported as such, never approximated and relabelled.",
        0.55, 6.35, 12.2, 0.45, accent=ORANGE, size=11.5)
notes(s, "Seven design decisions, each with a reason. The tier column is what keeps the results honest.")

# =============================================================== 9 candidates
s = content_slide("From gap to candidate", 4,
                  "Four candidates, one selection rule: better mean, no material regression, significant, "
                  "at most one parameter, no per-object metadata")
rows = [["Candidate", "Mechanism", "Addresses", "Cost"],
        ["SIEVE-G", "bounded ghost of evicted ids; a ghost hit is admitted with visited = 1",
         "blind admission; churn", "1 hash probe per miss, no metadata, 1 parameter"],
        ["SIEVE-F", "2-bit saturating visit counter instead of one bit", "coarse visit bit",
         "1 extra bit, longer sweeps"],
        ["SIEVE-Seg", "10 % admission FIFO + main SIEVE + ghost (S3-FIFO shape)", "small-cache admission",
         "2 structures, 2 parameters"],
        ["SIEVE-AR", "reset the hand to the tail when the windowed miss ratio jumps", "phase-change spike",
         "3 ints per cache, 1 parameter"]]
table(s, rows, col_widths=[2.0, 5.2, 2.4, 3.6], size=12, top=2.10, row_h=0.80)
callout(s, "SIEVE-GAR (G + AR) is also evaluated, to test whether the two mechanisms are complementary.",
        0.55, 6.05, 12.2, 0.45, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "The last clause of the selection rule — one parameter, no per-object metadata — is what stops "
         "this from rebuilding ARC under a new name.")

# =============================================================== 10 SIEVE-G
s = content_slide("SIEVE-G: one extra chance for a returning object", 4)
code_box(s, [
    "on hit(x):    x.visited = 1",
    "on evict(v):  ghost.push(v)",
    "on miss(x):",
    "    if x in ghost:",
    "        admit(x, visited = 1)",
    "        ghost.remove(x)",
    "    else:",
    "        admit(x, visited = 0)",
], 0.55, 1.85, 4.9, 2.55, size=12)
bullets(s, [
    "A re-reference inside the ghost window is direct evidence the object is not a one-hit wonder; one "
    "extra sweep is exactly the chance SIEVE never gives a returning object",
    "Not ARC: one queue, one hand, one bit, no adaptive target size, hit path unchanged",
    "The ghost holds ids, not data, outside the cache — no reduction of the data area",
], left=5.75, top=1.85, width=7.0, size=12.5, space=6)
tb = s.shapes.add_textbox(Inches(0.55), Inches(4.60), Inches(6.0), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "Ablation: ghost size × C (miss ratio, 1 % cache)"
p.font.size = Pt(11.5); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
rows = [["ghost", "0", "0.25", "0.5", "1", "2", "4"],
        ["zipf 1.0", "0.4643", "0.4623", "0.4662", "0.4707", "0.4789", "0.4899"],
        ["phase", "0.4864", "0.4690", "0.4720", "0.4750", "0.4829", "0.4926"]]
table(s, rows, left=0.55, top=4.92, width=6.0, col_widths=[1.8, 1.1, 1.1, 1.1, 1.1, 1.1, 1.1],
      size=10.5, row_h=0.38)
callout(s, "A small ghost wins: at 4 × C it becomes a second cache and is worse than none. Frozen: "
           "ghost = 0.25 C, β = 1.25, window = 2,000 requests — no tuning on the test set.",
        6.75, 4.85, 6.0, 1.25, accent=ORANGE, size=11.5)
notes(s, "Decide admission before the eviction pushes the victim into the ghost — otherwise a full ghost "
         "evicts the very id being looked up. A unit test caught that.")

# =============================================================== 11 reproduction results
s = content_slide("Reproduction: efficiency and object selection", 5)
figure(s, "fig_r1_miss_ratio_vs_size.png", 0.55, 1.85, 5.85,
       "Fig. 1 — miss ratio vs cache size (Zipf α = 1, 200k requests); Tier 2 reproduction of Fig. 8a.")
figure(s, "fig_r2_popular_ratio_vs_size.png", 6.90, 1.85, 5.85,
       "Fig. 2 — popular-object ratio: the fraction of the cache holding the C most requested objects.")
callout(s, "At a 10 % cache: SIEVE 0.257 vs LRU 0.304 (15.5 % lower), and popular-object ratio 0.683 vs "
           "0.481. SIEVE tracks ARC; both sit clearly below LRU and FIFO.",
        0.55, 6.28, 12.2, 0.62, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Both figures are our data. The second metric separates the policies far more sharply than the "
         "miss ratio — that is the paper's own point.")

# =============================================================== 12 mechanism
s = content_slide("Mechanism confirmed — and the penalty it implies", 5)
figure(s, "fig_r5_hand_movement.png", 0.55, 1.82, 5.15,
       "Fig. 3 — hand position from the tail: in the top quarter 76.7 % of the time.")
figure(s, "fig_r6_phase_change.png", 6.55, 1.82, 5.15,
       "Fig. 4 — interval miss ratio across a popularity change at request 100,000.")
bullets(s, [
    "Quick demotion is visible: the hand lingers where new objects arrive, so a one-hit wonder is "
    "examined within about one sweep",
    "Peak after the changeover: SIEVE 0.684, LFU 0.734 (never recovers), ARC 0.502, LRU 0.448 — SIEVE's "
    "spike is larger because the hand is parked near the head while stale objects sit near the tail",
], top=5.62, width=12.2, size=12, space=4)
notes(s, "These two figures are the mechanism evidence, and the second one is the diagnosis behind the "
         "improvement.")

# =============================================================== 13 improvement results
s = content_slide("Improvement: SIEVE-G is the best of nine algorithms", 5)
figure(s, "fig_i1_candidates_vs_sieve.png", 0.55, 1.82, 6.9,
       "Fig. 5 — every candidate against the original SIEVE, per workload and cache size.")
rows = [["Algorithm", "Mean miss ratio"],
        ["SIEVE-G", "0.5039"],
        ["SIEVE-GAR", "0.5049"],
        ["ARC", "0.5062"],
        ["S3-FIFO", "0.5064"],
        ["SIEVE", "0.5161"],
        ["LRU", "0.5667"]]
table(s, rows, left=7.75, top=1.85, width=4.9, col_widths=[2.4, 2.3], size=11.5, row_h=0.34)
tb = s.shapes.add_textbox(Inches(7.75), Inches(4.30), Inches(4.9), Inches(1.3))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = ("16 configurations × 3 seeds = 486 replays.\n"
          "Paired t-test on 48 pairs: t = −4.92, p = 1.0 × 10⁻⁵.\n"
          "Cost: +31–36 % Python CPU per request, zero extra per-object metadata.")
p.font.size = Pt(11.5); p.font.color.rgb = FOOT; p.font.name = FONT
callout(s, "bursty at 10 %: −16.2 %  ·  phase at 10 %: −17.4 %  ·  stationary Zipf: −1 to −2 %  ·  "
           "uniform: unchanged  ·  rejected: SIEVE-F (+0.24 %), SIEVE-Seg (+4.6 % at zipf 1.2), "
           "SIEVE-AR (+3.2 % on scans)",
        0.55, 6.20, 12.2, 0.75, accent=GREEN, size=11.5, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "The gain lands exactly where the loss was. On stationary traffic it is a consistent one to two "
         "percent; on uniform traffic nothing happens, which is correct.")

# =============================================================== 14 conclusion
s = content_slide("What this project establishes", 6)
bullets(s, [
    "The reconstruction is faithful: 35,000 requests identical to a naive transcription of Algorithm 1, "
    "including the hand position",
    "SIEVE's efficiency reproduces: 14.3 % mean reduction of FIFO's miss ratio against 8.3 % for CLOCK",
    "Its mechanism reproduces: hand in the top quarter 76.7 % of the time; popular-object ratio 0.683 vs "
    "LRU's 0.481; phase spike larger than LRU's",
    "Its weakness is real and measurable: about 16 % worse than LRU on popularity-churn workloads",
    "A two-line change fixes it: SIEVE-G — −3.20 % mean miss ratio, −16.2 % on bursty, −17.4 % on phase, "
    "p = 10⁻⁵, zero extra per-object metadata, best of nine algorithms on the grid",
], width=7.6, size=12.5, space=7)
callout(s, "The larger lesson\nA paper's headline claim is several\nclaims at once.\n"
           "Faithfulness can be proved in a sandbox.\nEfficiency claims need the paper's traces.\n"
           "A limitation can still be found,\nmeasured and repaired without them.",
        8.35, 1.90, 4.4, 3.3, accent=GREEN, size=11.5, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Close on method, not only on the number: what a reproduction can and cannot establish.")

# =============================================================== 15 future work + refs
s = content_slide("Future work, references and artefacts", 7)
rows = [["Next step", "Why it matters"],
        ["Run SIEVE-G on the paper's public traces with libCacheSim",
         "a drop-in change (one hook on eviction, one on admission): converts a synthetic result into a "
         "claim about real traffic"],
        ["Replace the FIFO ghost with a counting or Bloom-filter ghost",
         "does re-reference count beat re-reference presence?"],
        ["Make the ghost size adaptive from the ghost hit rate", "removes the last parameter"],
        ["Measure throughput in C / CacheLib", "prices the extra hash probe"]]
table(s, rows, col_widths=[5.6, 6.6], size=11.5, top=1.85, row_h=0.53)
tb = s.shapes.add_textbox(Inches(0.55), Inches(4.62), Inches(7.6), Inches(1.6))
tf = tb.text_frame; tf.word_wrap = True
for i, line in enumerate([
    "References: Zhang et al., SIEVE is Simpler than LRU, NSDI 2024  ·  cacheMon, NSDI24-SIEVE (Apache-2.0)  ·",
    "Yang et al., FIFO Queues are All You Need, SOSP 2023  ·  Megiddo & Modha, ARC, FAST 2003  ·",
    "Johnson & Shasha, 2Q, VLDB 1994  ·  Jiang & Zhang, LIRS, SIGMETRICS 2002  ·  Belady, IBM SJ 1966"]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.font.size = Pt(10.5); p.font.color.rgb = FOOT; p.font.name = FONT
callout(s, "Artefacts: github.com/Niranjan5638/DSPF-Lab  —  report (37 pages), two executed notebooks, "
           "14 CSV result files, 9 figures. Every number in this deck traces to one of them.",
        8.35, 4.62, 4.4, 1.5, accent=NAVY, size=11, fill=LIGHT)
tb = s.shapes.add_textbox(Inches(0.55), Inches(6.35), Inches(9.0), Inches(0.5))
p = tb.text_frame.paragraphs[0]
p.text = "Thank you — questions welcome."
p.font.size = Pt(19); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
logo(s, 11.85, 6.20, 0.72)
notes(s, "Thank the panel. Likely questions: why ARC wins on synthetic traces, how the ghost differs from "
         "ARC, what the cost is, and what would change with the real traces.")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides._sldIdLst))
