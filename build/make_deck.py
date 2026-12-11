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
OUT = f"{ROOT}/SIEVE_Research_Presentation.pptx"
FIG = f"{ROOT}/SIEVE_Experimental_Results/figures"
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
# amber + green accent block on the right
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
for i, line in enumerate(["Presented by: Niranjan Rao",
                          "Course: Data Structures and Programming Fundamentals (DSPF)",
                          "Date: 11 December 2026"]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.font.size = Pt(13.5); p.font.color.rgb = RGBColor(0xE8, 0xEC, 0xF6); p.font.name = FONT
notes(s, "Good morning. This is a reproduction and improvement study of SIEVE, a cache eviction "
         "algorithm published at NSDI 2024. The talk follows the course format: introduction, "
         "baseline paper, research motivation, proposed methodology, improvements, experimental "
         "results, conclusion and future work.")

# =============================================================== 2 agenda
s = content_slide("Presentation outline", None, "The eight required sections and what each one covers",
                  kicker="DSPF  ·  PRESENTATION FORMAT AND STRUCTURE")
rows = [["#", "Section", "What it covers", "Slides"]]
plan = [
    ("1", "Introduction", "Web caching, eviction, why the miss ratio matters", "3–4"),
    ("2", "Baseline Paper", "SIEVE: algorithm, data structures, reported results", "5–8"),
    ("3", "Research Motivation", "Why reproduce it; the weakness the evidence exposed", "9–10"),
    ("4", "Proposed Methodology", "Pipeline, reconstruction, validation, experiment design", "11–13"),
    ("5", "Improvements", "Four candidates, SIEVE-G design, parameter selection", "14–16"),
    ("6", "Experimental Results", "Reproduction, mechanism, honest negatives, improvement", "17–21"),
    ("7", "Conclusion", "What the project establishes", "22"),
    ("8", "Future Work", "What to do next", "23"),
]
for p_ in plan:
    rows.append(list(p_))
table(s, rows, col_widths=[0.7, 3.0, 7.4, 1.1], size=12.5, top=1.95, row_h=0.52)
notes(s, "Eight sections as required. Sections 1 and 2 set up the problem and the paper; 3 and 4 "
         "explain what I did and why; 5 and 6 are the contribution and the evidence; 7 and 8 close.")

# =============================================================== 3 introduction
s = content_slide("A cache is a bet on the future", 0)
bullets(s, [
    "Web caches — CDN edge nodes and in-memory key-value stores (Memcached, Pelikan, CacheLib) — "
    "serve repeated requests without touching the origin",
    "Every request is a hit (served from memory) or a miss (fetched from the backend)",
    "Efficiency is measured by the object miss ratio = misses / requests; the byte miss ratio "
    "weights each request by object size",
    "Throughput and scalability decide how much traffic one machine can serve",
    "When the cache is full, every miss forces a choice: which object to throw away",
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
notes(s, "Two axes matter: efficiency (miss ratio) and throughput. The second slide of this section "
         "explains why the efficiency problem is hard.")

# =============================================================== 4 introduction
s = content_slide("Why eviction is hard on web traffic", 0)
bullets(s, [
    "Popularity follows a generalised Zipf law: the object of rank i is requested with relative "
    "frequency 1/i^α, with α between 0.55 and 1.5",
    "Most objects are requested once; a few are requested constantly",
    "A one-hit wonder and a mildly popular object look identical until you have seen them twice",
    "Scans and loops flush a recency-based cache; popularity also moves as new content appears",
], width=12.2, size=14.5)
callout(s, "Consequence for design: what pays off is not perfect ordering of the popular objects, "
           "but cheap, fast removal of the ones that will never come back.",
        0.55, 3.55, 12.2, 0.8, accent=ORANGE, size=13.5)
rows = [["Algorithm family", "Idea", "Cost"],
        ["FIFO / CLOCK", "insertion order + one reference bit", "cheap, 16–17 B per object"],
        ["LRU", "recency; promote on every hit", "list surgery + lock on every hit"],
        ["ARC, LIRS, TwoQ, SLRU", "several queues, ghost lists, adaptation", "17 B + ghosts, tuned partitions"],
        ["LHD, LeCaR, CACHEUS, GLCache", "learning a decision rule", "40–54 B per object, many parameters"]]
table(s, rows, col_widths=[3.6, 4.6, 4.0], size=12, top=4.55, row_h=0.42)
notes(s, "This is the fact the whole paper rests on. It also explains the design space in the table: "
         "each row buys efficiency with complexity, and production chose the cheap rows.")

# =============================================================== 5 baseline paper
s = content_slide("The baseline paper", 1,
                  "SIEVE is Simpler than LRU: an Efficient Turn-Key Eviction Algorithm for Web Caches")
rows = [["Item", "Detail"],
        ["Authors", "Yazhuo Zhang, Juncheng Yang, Yao Yue, Ymir Vigfusson, K. V. Rashmi"],
        ["Venue", "USENIX NSDI 2024 (21st Symposium on Networked Systems Design and Implementation)"],
        ["Artefacts", "Simulator + prototypes: github.com/cacheMon/NSDI24-SIEVE (Apache-2.0)"],
        ["Claim 1 — simpler", "one queue, one bit, one hand; 4 / 9 / 3 lines; 17 B per object"],
        ["Claim 2 — deployable", "patched into five production libraries, < 20 lines on average"],
        ["Claim 3 — efficient", "beats 9 state-of-the-art algorithms on > 45 % of 1,559 traces"],
        ["Claim 4 — scalable", "2× throughput of an optimised 16-thread LRU; +17 % at one thread"],
        ["Claim 5 — a primitive", "ARC-SIEVE cuts ARC's miss ratio by 3.7 % mean, up to 62.5 %"]]
table(s, rows, col_widths=[3.1, 9.1], size=12.5, top=1.95, row_h=0.46)
callout(s, "The paper is the authority for the algorithm and for every number quoted in this talk; "
           "our own measurements are labelled separately.", 0.55, 6.30, 12.2, 0.55,
        accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Five claims, each of which the project tests against what an environment without the "
         "production traces can actually verify.")

# =============================================================== 6 baseline paper
s = content_slide("SIEVE: one queue, one bit, one hand", 1)
x0, y0, cw, ch = 0.62, 2.30, 1.62, 0.80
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
tb = s.shapes.add_textbox(Inches(x0), Inches(1.98), Inches(5.0), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "head — new objects enter here"
p.font.size = Pt(11.5); p.font.bold = True; p.font.color.rgb = AMBER_TXT; p.font.name = FONT
tb = s.shapes.add_textbox(Inches(x0 + 5 * cw - 1.3), Inches(3.16), Inches(2.0), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "tail — oldest"
p.font.size = Pt(11); p.font.color.rgb = NAVY; p.font.name = FONT
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x0 + 0.9), Inches(3.42), Inches(6.1), Inches(0.24))
ar.fill.solid(); ar.fill.fore_color.rgb = NAVY; ar.line.fill.background(); ar.shadow.inherit = False
tb = s.shapes.add_textbox(Inches(x0), Inches(3.74), Inches(7.4), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "the hand walks from the tail towards the head, clearing visited bits"
p.font.size = Pt(11); p.font.color.rgb = GREY; p.font.name = FONT
bullets(s, [
    "Hit: set the visited bit. Nothing moves. No lock.",
    "Miss with room: insert at the head, visited = 0",
    "Miss when full: the hand clears bits of survivors and evicts the first clear one",
    "A survivor keeps its position — the single difference from CLOCK",
], top=4.35, width=12.2, size=13.5, space=6)
notes(s, "The queue self-partitions: new objects cluster at the head, proven objects drift towards the "
         "tail, and the hand sweeps through the proven ones quickly because their bits are set.")

# =============================================================== 7 baseline paper
s = content_slide("How it operates, and a six-request trace", 1)
code_box(s, [
    "if x in T:                 # hit",
    "    x.visited = 1",
    "else:                      # miss",
    "    if |T| == C:           # full",
    "        o = hand if hand else tail",
    "        while o.visited == 1:",
    "            o.visited = 0",
    "            o = o.prev     # towards head",
    "            if o is NULL: o = tail",
    "        hand = o.prev",
    "        evict(o)",
    "    insert_head(x); x.visited = 0",
], 0.55, 1.85, 5.1, 3.55, size=11)
rows = [["#", "req", "result", "queue (head first)"],
        ["1", "1", "miss", "[1]"],
        ["2", "2", "miss", "[2, 1]"],
        ["3", "3", "miss", "[3, 2, 1]"],
        ["4", "1", "hit", "[3, 2, 1*]"],
        ["5", "4", "miss", "[4, 3, 1*]"],
        ["6", "5", "miss", "[5, 4, 1*]"]]
table(s, rows, left=6.05, top=1.85, width=6.6, col_widths=[0.6, 0.9, 1.5, 3.6], size=12, row_h=0.4)
bullets(s, [
    "Capacity 3. Request 4 is a hit: the bit is set, nothing moves (lazy promotion)",
    "Request 5: the hand skips the reused object 1 and evicts 2, which was never reused (sifting)",
    "O(1) per hit; O(1) amortised per miss — every hand step clears a bit a hit must re-set",
], left=6.05, top=4.75, width=6.6, size=12, space=5)
notes(s, "The trace is asserted in the test suite and printed by the notebook, so this table is "
         "verified output rather than a hand-drawn picture.")

# =============================================================== 8 baseline paper
s = content_slide("What the authors report", 1, "Values quoted from the paper; none of them are measured here")
rows = [["Measurement", "Reported value"],
        ["SIEVE vs FIFO, mean miss-ratio reduction (CDN1, large cache)", "21 % (p10: > 42 %)"],
        ["CLOCK vs FIFO, same setting", "15 %"],
        ["SIEVE vs ARC", "1.5 % mean lower, up to 63.2 %"],
        ["ARC vs LRU", "6.3–6.7 % mean"],
        ["Best algorithm on the most traces", "SIEVE on > 45 %; runner-up TwoQ on 15 %"],
        ["Lines of code, SIEVE hit / evict / insert", "4 / 9 / 3 (LRU: 5 / 4 / 3)"],
        ["Metadata per object", "17 B (LRU: 16 B; CACHEUS: 54 B)"],
        ["With perfect future knowledge (Belady)", "SIEVE best on 97 % / 94 % of traces"]]
table(s, rows, col_widths=[7.6, 4.6], size=12.5, top=1.95, row_h=0.45)
callout(s, "Evaluation: 1,559 traces from 7 datasets, 247 billion requests, 14.9 billion objects. "
           "Two of the datasets are proprietary CDNs — which shapes what this project can reproduce.",
        0.55, 6.05, 12.2, 0.62, accent=ORANGE, size=12)
notes(s, "Note the last line: the paper is explicit that SIEVE loses at very small cache sizes and is "
         "not scan-resistant. Those admissions matter later.")

# =============================================================== 9 motivation
s = content_slide("Why reproduce this paper, and what I set out to test", 2)
bullets(s, [
    "Objective 1 — rebuild SIEVE faithfully in Python, with an explicit mapping from the paper's "
    "pseudocode to code",
    "Objective 2 — validate the rebuild independently, not by inspection",
    "Objective 3 — reproduce the experiments the environment allows, and label each with a tier",
    "Objective 4 — probe behaviour the paper does not report (churn, scans, loops, uniform traffic)",
    "Objective 5 — find a limitation from evidence and fix it without giving up simplicity",
], width=7.1, size=13.5)
callout(s, "Research questions\nRQ1 Is the reconstruction faithful?\n"
           "RQ2 Does the efficiency advantage reproduce?\nRQ3 Do the mechanistic claims reproduce?\n"
           "RQ4 Where does SIEVE actually lose?\nRQ5 Can a cheap change remove that loss?\n"
           "RQ6 What does it cost?",
        7.95, 1.85, 4.8, 2.95, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
callout(s, "Constraint that shaped everything: the paper's traces are hundreds of GB to TB, and two "
           "datasets are proprietary. Production-trace experiments are therefore out of reach.",
        0.55, 5.35, 7.1, 1.15, accent=ORANGE, size=12.5)
notes(s, "Motivation is not only 'reproduce a paper'. Half the value is in asking where the algorithm "
         "fails, because that is what a reproduction can find and a paper cannot admit.")

# =============================================================== 10 motivation
s = content_slide("The evidence that set the direction", 2,
                  "SIEVE loses to plain LRU on exactly two of nine synthetic workload families")
rows = [["Workload", "Cache", "LRU", "SIEVE", "SIEVE vs LRU"],
        ["bursty (popularity churn)", "1 %", "0.685", "0.632", "−7.7 %"],
        ["bursty (popularity churn)", "10 %", "0.258", "0.299", "+15.9 %"],
        ["phase (distribution change)", "1 %", "0.569", "0.475", "−16.5 %"],
        ["phase (distribution change)", "10 %", "0.311", "0.361", "+15.8 %"],
        ["zipf 1.0 (stationary)", "10 %", "0.306", "0.268", "−12.4 %"]]
table(s, rows, col_widths=[4.6, 1.6, 2.0, 2.0, 2.4], size=12.5, top=1.95, row_h=0.44)
bullets(s, [
    "Both losses are popularity-churn workloads at a 10 % cache — and both are predicted by the "
    "phase-change spike the paper itself reports",
    "Author-acknowledged in §4.2 (new objects cannot prove popularity), §7.2 (no ghost cache) and "
    "§5.3 (larger spike after a change)",
    "Inferred from the design: SIEVE's eviction is information-rich, its admission is information-free",
], top=4.75, width=12.2, size=13, space=6)
callout(s, "A policy that gains 2 % on stationary traffic and loses 16 % under churn is a risky default.",
        0.55, 6.30, 12.2, 0.5, accent=ORANGE, size=13)
notes(s, "This slide is the pivot of the talk: the improvement is a response to measured evidence, not "
         "to a preference for novelty.")

# =============================================================== 11 methodology
s = content_slide("The research pipeline", 3)
stages = [("Understand", "read the paper,\nextract Alg. 1,\nTable 1, Table 3"),
          ("Reconstruct", "Python package:\n7 algorithms,\n5 variants"),
          ("Validate", "request-by-request\nvs a naive\ntranscription"),
          ("Reproduce", "6 experiments,\ntiered 1–3,\nCSV results"),
          ("Improve", "4 candidates,\nablation,\nbenchmark")]
x, y, w, h, gap = 0.55, 2.05, 2.25, 1.35, 0.28
for i, (name, desc) in enumerate(stages):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + i * (w + gap)), Inches(y),
                            Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = NAVY if i % 2 == 0 else RGBColor(0x2A, 0x25, 0x6E)
    sh.line.fill.background(); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = f"{i + 1}. {name}"; p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(14); p.font.bold = True; p.font.color.rgb = WHITE; p.font.name = FONT
    p2 = tf.add_paragraph(); p2.text = desc; p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(10); p2.font.color.rgb = RGBColor(0xD5, 0xD9, 0xEA); p2.font.name = FONT
    if i < len(stages) - 1:
        ch = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + i * (w + gap) + w + 0.03),
                                Inches(y + h / 2 - 0.11), Inches(0.22), Inches(0.22))
        ch.fill.solid(); ch.fill.fore_color.rgb = ORANGE
        ch.line.fill.background(); ch.shadow.inherit = False
rows = [["Deliverable", "Purpose"],
        ["src/sievesim/ (7 modules)", "algorithms, variants, workloads, replay driver, experiments, figures"],
        ["tests/test_algorithms.py", "11 validation groups, including the 35,000-request comparison"],
        ["SIEVE_Experimental_Results/", "14 CSV result files and 9 figures — every number in this talk"],
        ["Report, notebooks, deck", "report PDF, two executed notebooks, this presentation"]]
table(s, rows, col_widths=[4.4, 7.8], size=12, top=3.75, row_h=0.42)
callout(s, "Rule followed throughout: paper-reported, reproduced and newly measured numbers are never "
           "mixed, and every table states its tier.", 0.55, 6.35, 12.2, 0.5,
        accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Five stages. The important one for credibility is stage 3: validation before measurement.")

# =============================================================== 12 methodology
s = content_slide("Reconstruction and validation method", 3)
bullets(s, [
    "Queue = slot arena: parallel prev / next / obj arrays, so no object is allocated per request; "
    "prev points towards the head, exactly as the pseudocode walks",
    "visited = one bytearray element; hand = an integer slot, with −1 standing for the paper's NULL",
    "A single hook, _initial_visited(), returns 0 in SIEVE — variants change only admission, never "
    "the original algorithm",
], width=6.3, size=13)
code_box(s, [
    "for cap in (1,2,3,5,8,16,32):",
    "  fast, ref = SIEVE(cap), NaiveSIEVE(cap)",
    "  for x in random_trace:",
    "    assert fast.access(x) == ref.access(x)",
    "    assert fast.evictions == ref.evictions",
    "    assert set(fast.keys()) == set(ref.visited)",
    "    assert fast_hand_id == ref.hand",
], 7.1, 1.85, 5.65, 2.0, size=10.5)
callout(s, "Result: 35,000 requests compared with a naive transcription of Algorithm 1 — identical "
           "hit/miss, evictions, cache contents and hand position, zero mismatches.",
        7.1, 4.0, 5.65, 1.0, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
bullets(s, [
    "Tests also cover empty cache, capacity 1, repeated requests, duplicate entries, and agreement "
    "of LRU and FIFO with list models",
    "Two real bugs were found by these tests: an ARC ghost-entry deletion ordering bug at capacity 1, "
    "and an S3-FIFO capacity overshoot",
], left=0.55, top=4.55, width=6.3, size=12.5, space=6)
notes(s, "The decisive test is the middle box: the same behaviour as the paper's own pseudocode, "
         "request by request, including where the hand points. That is what makes later measurements "
         "trustworthy.")

# =============================================================== 13 methodology
s = content_slide("Experimental design", 3)
rows = [["Element", "Choice", "Why"],
        ["Workloads", "Zipf α ∈ {0.6, 0.8, 1.0, 1.2}, uniform, scan, loop, phase change, bursty",
         "the paper's own model, plus the cases it warns about"],
        ["Traces", "100,000–200,000 requests over 20,000 objects, fixed seeds",
         "large enough for the miss ratio to stabilise"],
        ["Cache sizes", "0.2 % to 80 % of the object population; 1 % and 10 % for the grid",
         "matches the paper's 0.1 % / 10 % reporting points"],
        ["Algorithms", "SIEVE + FIFO, LRU, CLOCK, LFU, ARC, S3-FIFO; four candidate variants",
         "three external baselines, not only the parent"],
        ["Metrics", "object and byte miss ratio, popular-object ratio, interval miss ratio, "
                    "ns/request, metadata", "efficiency, mechanism, and cost"],
        ["Fairness", "identical trace array, capacity and sizes for every algorithm; 3 seeds",
         "a comparison may differ only in the algorithm"],
        ["Reproduction tier", "1 exact, 2 close (synthetic trace), 3 approximation",
         "states honestly what was and was not reproduced"]]
table(s, rows, col_widths=[2.5, 6.5, 3.4], size=11.5, top=1.90, row_h=0.545)
callout(s, "Not reproducible here: §4.2 (1,559 production traces) and §4.3 (CacheLib throughput). "
           "Both are reported as such, never approximated and relabelled.",
        0.55, 6.45, 12.2, 0.45, accent=ORANGE, size=11.5)
notes(s, "Seven design decisions, each with a reason. The tier column is what keeps the results "
         "section honest.")

# =============================================================== 14 improvements
s = content_slide("From gap to candidate", 4,
                  "Four candidates, one fixed selection rule: better mean, no material regression, "
                  "significant, at most one parameter, no per-object metadata")
rows = [["Candidate", "Mechanism", "Addresses", "Cost"],
        ["SIEVE-G", "bounded ghost of evicted ids; a ghost hit is admitted with visited = 1",
         "blind admission; churn", "1 hash probe per miss, no per-object metadata, 1 parameter"],
        ["SIEVE-F", "2-bit saturating visit counter instead of one bit", "coarse visit bit",
         "1 extra bit per object, longer sweeps"],
        ["SIEVE-Seg", "10 % admission FIFO + main SIEVE queue + ghost (S3-FIFO shape)",
         "small-cache admission", "2 structures, 2 parameters, ~90 lines"],
        ["SIEVE-AR", "reset the hand to the tail when the windowed miss ratio jumps",
         "phase-change spike", "3 integers per cache, 1 parameter, discards position"]]
table(s, rows, col_widths=[2.0, 5.2, 2.4, 3.6], size=11.5, top=2.05, row_h=0.79)
callout(s, "SIEVE-GAR (G + AR) is also evaluated, to test whether the two mechanisms are complementary.",
        0.55, 6.22, 12.2, 0.45, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "The selection rule was written before the experiments. The last clause — one parameter and no "
         "per-object metadata — is what stops this from simply rebuilding ARC under a new name.")

# =============================================================== 15 improvements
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
], 0.55, 1.85, 5.0, 2.75, size=12)
bullets(s, [
    "A re-reference inside the ghost window is direct evidence that the object is not a one-hit wonder",
    "One extra sweep is exactly the chance SIEVE never gives a returning object",
    "Not ARC: one queue, one hand, one bit, no adaptive target size, hit path unchanged",
    "The ghost holds ids, not data, and lives outside the cache",
], left=5.85, top=1.85, width=6.9, size=13, space=7)
callout(s, "Implementation detail found by a unit test: decide admission BEFORE the eviction pushes the "
           "victim into the ghost — otherwise a full ghost evicts the very id being looked up.",
        0.55, 4.85, 12.2, 0.75, accent=ORANGE, size=12.5)
callout(s, "Default ghost size: 0.25 × C ids, i.e. 2 B amortised per cached object, and no reduction of "
           "the cache itself.", 0.55, 5.80, 12.2, 0.55,
        accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Two lines of algorithm plus a ghost structure. Because the hit path is untouched, the "
         "no-locking property that made SIEVE deployable survives.")

# =============================================================== 16 improvements
s = content_slide("Choosing the parameters on evidence", 4)
tb = s.shapes.add_textbox(Inches(0.55), Inches(1.80), Inches(6.0), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "Ablation 1 — ghost size (cache = 1 % of population)"
p.font.size = Pt(12); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
rows = [["ghost size (× C)", "0", "0.25", "0.5", "1", "2", "4"],
        ["zipf 1.0", "0.4643", "0.4623", "0.4662", "0.4707", "0.4789", "0.4899"],
        ["scan", "0.5703", "0.5670", "0.5689", "0.5725", "0.5772", "0.5858"],
        ["phase", "0.4864", "0.4690", "0.4720", "0.4750", "0.4829", "0.4926"]]
table(s, rows, left=0.55, top=2.15, width=6.05, col_widths=[1.9, 1.1, 1.1, 1.1, 1.1, 1.1, 1.1],
      size=11, row_h=0.4)
tb = s.shapes.add_textbox(Inches(6.95), Inches(1.80), Inches(5.8), Inches(0.3))
p = tb.text_frame.paragraphs[0]
p.text = "Ablation 2 — reset threshold β (cache = 10 %)"
p.font.size = Pt(12); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
rows2 = [["β", "SIEVE", "1.15", "1.25", "1.35", "1.5", "2.0"],
         ["bursty", "0.2931", "0.2442", "0.2442", "0.2712", "0.2839", "0.2931"],
         ["phase", "0.3595", "0.3260", "0.3260", "0.3260", "0.3260", "0.3260"],
         ["zipf 1.0", "0.2675", "0.2675", "0.2675", "0.2675", "0.2675", "0.2675"]]
table(s, rows2, left=6.95, top=2.15, width=5.8, col_widths=[1.6, 1.1, 1.1, 1.1, 1.1, 1.0, 1.0],
      size=11, row_h=0.4)
bullets(s, [
    "A small ghost wins: at 4 × C the ghost becomes a second cache and is worse than having none",
    "The two tightest reset thresholds tie exactly; the detector never fires on stationary traffic "
    "(asserted in the test suite)",
    "Frozen before the final comparison: ghost = 0.25 C, β = 1.25, window = 2,000 requests — no "
    "tuning on the test set",
], top=3.90, width=12.2, size=13.5, space=8)
callout(s, "Frozen for every later experiment: ghost = 0.25 × C ids  ·  β = 1.25  ·  window = 2,000 "
           "requests  ·  floor = 0.25", 0.55, 5.30, 12.2, 0.5,
        accent=GREEN, size=12.5, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "The U-shape in the first table is the interesting part: too small and you forget the object, "
         "too large and you keep re-admitting weak ones.")

# =============================================================== 17 results
s = content_slide("Reproduction: efficiency and object selection", 5)
figure(s, "fig_r1_miss_ratio_vs_size.png", 0.55, 1.85, 5.85,
       "Fig. 1 — miss ratio vs cache size (Zipf α = 1, 200k requests). Tier 2 reproduction of the "
       "paper's Fig. 8a.")
figure(s, "fig_r2_popular_ratio_vs_size.png", 6.90, 1.85, 5.85,
       "Fig. 2 — popular-object ratio: the fraction of the cache holding the C most requested objects.")
callout(s, "At a 10 % cache: SIEVE 0.257 vs LRU 0.304 (15.5 % lower), and popular-object ratio "
           "0.683 vs 0.481. SIEVE tracks ARC and both sit clearly below LRU and FIFO.",
        0.55, 6.28, 12.2, 0.62, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Both figures are our data. The second one is the paper's own metric and it separates the "
         "policies far more sharply than the miss ratio does.")

# =============================================================== 18 results
s = content_slide("Mechanism confirmed: the hand, and the spike", 5)
figure(s, "fig_r5_hand_movement.png", 0.55, 1.82, 5.15,
       "Fig. 3 — hand position counted from the tail. It sits in the top quarter of the queue 76.7 % "
       "of the time.")
figure(s, "fig_r6_phase_change.png", 6.55, 1.82, 5.15,
       "Fig. 4 — interval miss ratio across a popularity change at request 100,000.")
bullets(s, [
    "Quick demotion is visible: the hand lingers where new objects arrive, so a one-hit wonder is "
    "examined within about one sweep",
    "Peak after the changeover: SIEVE 0.684, LFU 0.734 (never recovers), ARC 0.502, LRU 0.448",
    "SIEVE's spike is larger than LRU's because the hand is parked near the head while stale objects "
    "sit near the tail — exactly as the paper describes",
], top=5.62, width=12.2, size=12, space=3)
notes(s, "These two figures are the mechanism evidence: the paper's claims about quick demotion and "
         "about the phase-change penalty both reproduce.")

# =============================================================== 19 results
s = content_slide("Two results that went against the paper", 5,
                  "Reported because a reproduction that only confirms is not a reproduction")
callout(s, "1. SIEVE did not beat ARC in this environment", 0.55, 1.95, 6.0, 0.5,
        accent=ORANGE, size=13)
bullets(s, [
    "On stationary synthetic Zipf, ARC is 0.3–1.8 % better on most configurations",
    "SIEVE is best on 0 of 18 grid configurations (a perfect LFU wins 12, ARC 6)",
    "Reasons: stationary traces suit ARC's adaptation; our traces are 100–200k, not billions; our ARC "
    "has full-size ghost lists",
], left=0.65, top=2.55, width=5.9, size=12.5, space=6)
callout(s, "2. SIEVE was not hurt by one-off scans", 6.75, 1.95, 6.0, 0.5, accent=ORANGE, size=13)
bullets(s, [
    "SIEVE stayed ahead of LRU at every scan fraction from 0 % to 50 %",
    "One-off scan objects are precisely what quick demotion discards cheaply",
    "The paper's block traces contain re-scanned ranges; our loop workload is closer, and there SIEVE "
    "is still ahead of LRU but behind ARC",
], left=6.85, top=2.55, width=5.9, size=12.5, space=6)
callout(s, "The bounded claim: on stationary synthetic traffic SIEVE is about as efficient as ARC and "
           "clearly better than LRU, FIFO and CLOCK. The paper's production-trace advantage cannot be "
           "tested here.", 0.55, 4.90, 12.2, 0.85, accent=NAVY, size=13, fill=LIGHT)
notes(s, "An examiner will ask what failed. This slide is the answer, and it is deliberate: the "
         "comparison is bounded by the traces we can run, and we say so.")

# =============================================================== 20 results
s = content_slide("Improvement: SIEVE-G is the best of nine algorithms", 5)
figure(s, "fig_i1_candidates_vs_sieve.png", 0.55, 1.82, 7.0,
       "Fig. 5 — every candidate against the original SIEVE, per workload and cache size.")
rows = [["Algorithm", "Mean miss ratio"],
        ["SIEVE-G", "0.5039"],
        ["SIEVE-GAR", "0.5049"],
        ["ARC", "0.5062"],
        ["S3-FIFO", "0.5064"],
        ["SIEVE", "0.5161"],
        ["LRU", "0.5667"]]
table(s, rows, left=7.95, top=1.85, width=4.75, col_widths=[2.4, 2.3], size=11, row_h=0.34)
tb = s.shapes.add_textbox(Inches(7.95), Inches(4.30), Inches(4.75), Inches(1.2))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = ("16 workload/cache configurations × 3 seeds = 486 replays.\n"
          "Paired t-test on 48 pairs: t = −4.92, p = 1.0 × 10⁻⁵.")
p.font.size = Pt(11.5); p.font.color.rgb = GREY; p.font.name = FONT
callout(s, "bursty at 10 % cache: −16.2 % · phase at 10 % cache: −17.4 % · stationary Zipf: −1 to −2 % "
           "· uniform: unchanged", 0.55, 6.35, 12.2, 0.5,
        accent=GREEN, size=12.5, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "The gain lands exactly where the loss was: the two churn workloads. On stationary traffic the "
         "change is a consistent one to two percent, and on uniform traffic nothing happens — which is "
         "the correct behaviour.")

# =============================================================== 21 results
s = content_slide("Cost and trade-offs", 5)
rows = [["", "ns per request (1 % cache)", "ns per request (10 % cache)", "Metadata per object"],
        ["LRU", "1,391", "1,237", "16 B"],
        ["SIEVE", "2,157", "1,845", "17 B"],
        ["ARC", "2,467", "2,339", "17 B + 2 ghosts"],
        ["SIEVE-G", "2,820", "2,516", "17 B + 0.25 C ids, outside the cache"],
        ["S3-FIFO", "2,896", "2,730", "17 B + ghost"]]
table(s, rows, col_widths=[2.2, 3.2, 3.2, 3.6], size=12, top=1.95, row_h=0.45)
bullets(s, [
    "31–36 % more Python CPU per request: one hash probe and one push on the miss path only",
    "Zero extra metadata inside the cache — the ghost stores ids, not objects, so the data area is "
    "untouched",
    "The hit path is byte-identical to SIEVE, so the no-locking property survives",
    "In C a hash probe is nanoseconds; this harness cannot show that, so no throughput claim is made",
], top=4.55, width=12.2, size=13, space=7)
callout(s, "Rejected on cost: SIEVE-Seg adds 4.6 % at zipf 1.2 / 10 %; SIEVE-AR adds 3.2 % on scans; "
           "SIEVE-F is a no-op (+0.24 %).", 0.55, 6.30, 12.2, 0.5,
        accent=ORANGE, size=12)
notes(s, "Be blunt about the cost. The Python number overstates a hash probe, but the honest statement "
         "is that throughput was not measured.")

# =============================================================== 22 conclusion
s = content_slide("What this project establishes", 6)
bullets(s, [
    "The reconstruction is faithful: 35,000 requests identical to a naive transcription of Algorithm 1, "
    "including the hand position",
    "SIEVE's efficiency reproduces: 14.3 % mean reduction of FIFO's miss ratio against 8.3 % for CLOCK",
    "Its mechanism reproduces: hand in the top quarter 76.7 % of the time; popular-object ratio 0.683 "
    "vs LRU's 0.481; phase spike larger than LRU's",
    "Its weakness is real and measurable: about 16 % worse than LRU on popularity-churn workloads",
    "A two-line change fixes it: SIEVE-G — −3.20 % mean miss ratio, −16.2 % on bursty, −17.4 % on "
    "phase, p = 10⁻⁵, zero extra per-object metadata",
    "It is the best of nine algorithms on the evaluation grid, ahead of ARC and S3-FIFO",
], width=7.6, size=13, space=8)
callout(s, "The larger lesson\nA paper's headline claim is several claims at once.\n"
           "Faithfulness can be proved in a sandbox.\n"
           "Efficiency claims need the paper's traces.\n"
           "A limitation can still be found, measured\nand repaired without them.",
        8.35, 1.90, 4.4, 3.3, accent=GREEN, size=12, fill=RGBColor(0xEC, 0xF6, 0xEE))
notes(s, "Close on method, not only on the number: what a reproduction can and cannot establish.")

# =============================================================== 23 future work
s = content_slide("Future work", 7)
rows = [["Next step", "Why it matters"],
        ["Run SIEVE-G on the paper's public traces with libCacheSim",
         "a drop-in change: one hook on eviction, one on admission — converts a synthetic result into "
         "a claim about real traffic"],
        ["Replace the FIFO ghost with a counting or Bloom-filter ghost",
         "test whether re-reference count beats re-reference presence"],
        ["Make the ghost size adaptive from the ghost hit rate",
         "removes the last parameter and restores the 'zero parameter' property"],
        ["Combine with segmentation only at small caches",
         "SIEVE-Seg helped there; gate it on the ghost hit rate instead of the cache size"],
        ["Measure throughput in C / CacheLib",
         "prices the extra hash probe and re-tests the multi-threaded claim with the ghost in place"],
        ["Re-run the paper's Belady experiment with SIEVE-G as the primitive",
         "the ghost is a cheap oracle-like hint; the combination may close part of the remaining gap"]]
table(s, rows, col_widths=[5.6, 6.6], size=12, top=1.95, row_h=0.68)
notes(s, "The first item is the one that turns this into a claim about production traffic.")

# =============================================================== 24 references
s = content_slide("References and artefacts", None)
bullets(s, [
    "Zhang, Yang, Yue, Vigfusson, Rashmi. SIEVE is Simpler than LRU. USENIX NSDI 2024.",
    "cacheMon. NSDI24-SIEVE: simulator, traces, prototypes (Apache-2.0). github.com/cacheMon/NSDI24-SIEVE",
    "Yang et al. FIFO Queues are All You Need for Cache Eviction. ACM SOSP 2023 (S3-FIFO).",
    "Megiddo, Modha. ARC: A Self-Tuning, Low Overhead Replacement Cache. USENIX FAST 2003.",
    "Johnson, Shasha. 2Q. VLDB 1994.  ·  Jiang, Zhang. LIRS. SIGMETRICS 2002.",
    "Belady. A Study of Replacement Algorithms for a Virtual-Storage Machine. IBM Systems Journal, 1966.",
], width=7.5, size=12.5, space=7)
callout(s, "Artefacts\ngithub.com/Niranjan5638/DSPF-Lab\n\nReport (37 pages) · two executed notebooks · "
           "14 CSV result files · 9 figures", 8.25, 1.90, 4.5, 1.9,
        accent=NAVY, size=12, fill=LIGHT)
callout(s, "Every number in this deck comes from a CSV in SIEVE_Experimental_Results/. Published values "
           "are quoted from the paper and always labelled as such.",
        0.55, 5.55, 12.2, 0.7, accent=ORANGE, size=12)
tb = s.shapes.add_textbox(Inches(0.55), Inches(6.40), Inches(9.0), Inches(0.5))
tf = tb.text_frame
p = tf.paragraphs[0]
p.text = "Thank you — questions welcome."
p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = NAVY; p.font.name = FONT
logo(s, 11.85, 6.25, 0.72)
notes(s, "Thank the panel. Likely questions: why ARC wins here, how the ghost differs from ARC, what "
         "the cost is, and what would change with the real traces.")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides._sldIdLst))
