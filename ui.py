"""Look and feel of the upload page: styles and static page sections.

Fonts are the ones already installed on Windows, so the page loads nothing
from the internet.
"""

from urllib.parse import urlsplit


def is_local(url: str | None) -> bool:
    """True only when the page is open on the computer that runs the app.

    Anything else, including an unknown address, gets no privacy promise.
    """
    return urlsplit(url or "").hostname in {"localhost", "127.0.0.1", "::1"}

CSS = """
<style>
:root {
  --green: #16573a; --green-soft: #f4faf6; --green-line: #9ccdb0;
  --ink: #111514; --muted: #5f6b66; --line: #e6eae8;
  --serif: Constantia, Cambria, Georgia, serif;
}
header[data-testid="stHeader"] { display: none; }
.block-container { max-width: 1160px; padding: 0 1.5rem 4rem; }
h1, h2, h3 { font-family: var(--serif); letter-spacing: -0.01em; color: var(--ink); }

.nav { display: flex; align-items: center; justify-content: space-between;
  padding: 18px 0; border-bottom: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: 10px;
  font: 600 1.35rem var(--serif); color: var(--ink); }
.brand i { color: var(--green); font-style: normal; }
.logo { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 9px;
  background: var(--green); color: #fff; font: 700 1.15rem sans-serif; }
.pill { background: var(--green); color: #fff; border-radius: 99px;
  padding: 8px 18px; font-size: .85rem; font-weight: 600; }

.hero { text-align: center; padding: 48px 0 30px; }
.eyebrow { color: var(--green); font-size: .78rem; font-weight: 700;
  letter-spacing: .12em; text-transform: uppercase; }
.eyebrow::before { content: ""; display: inline-block; width: 24px; height: 1px;
  background: var(--green); margin-right: 10px; vertical-align: middle; }
.hero .title { font: 400 clamp(2rem, 4.6vw, 3.5rem)/1.12 var(--serif);
  margin: 14px 0 18px; color: var(--ink); }
.accent { color: var(--green); font-style: italic; white-space: nowrap; padding-bottom: 10px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 12' preserveAspectRatio='none'%3E%3Cpath d='M2 8C50 2 120 11 198 4' fill='none' stroke='%2316573a' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E") bottom / 100% 12px no-repeat; }
.lead { color: var(--muted); font-size: 1.1rem; line-height: 1.7;
  max-width: 660px; margin: 0 auto; }

.flow { display: flex; align-items: flex-start; justify-content: center; gap: 22px; padding-top: 14px; }
.flow figure { margin: 0; text-align: center; }
.flow figcaption { margin-top: 10px; font-weight: 600; font-size: .92rem; color: var(--ink); }
.flow figcaption small { display: block; font-weight: 400; color: var(--muted); }
.sheet { border: 1px solid var(--line); border-radius: 14px; padding: 14px; background: #fff;
  box-shadow: 0 8px 24px rgba(16, 40, 28, .07);
  display: grid; grid-template-columns: repeat(4, 34px); grid-auto-rows: 15px; gap: 5px; }
.sheet b { background: #e8ebea; border-radius: 3px; }
.sheet .bad { background: #e0675c; } .sheet .warn { background: #f4c653; }
.sheet .gap { background: #fff; border: 1px dashed #cfd5d2; }
.sheet .head { background: var(--green); } .sheet .ok { background: #e4f2e9; }
.arrow { color: var(--green); font-size: 2rem; margin-top: 30px; }

[data-testid="stFileUploader"] { background: #fff; border: 1px solid var(--line);
  border-radius: 22px; padding: 20px; box-shadow: 0 14px 40px rgba(16, 40, 28, .08); }
[data-testid="stFileUploaderDropzone"] { background: var(--green-soft);
  border: 2px dashed var(--green-line); border-radius: 16px; min-height: 170px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; text-align: center; }
[data-testid="stFileUploaderDropzone"]::before { content: "Drag & drop your file here";
  font: 1.35rem var(--serif); color: var(--green); }
[data-testid="stFileUploaderDropzone"] > * { margin: 0; flex: 0 0 auto; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--green); }

.stats { display: grid; grid-template-columns: repeat(4, 1fr); text-align: center;
  border-top: 1px solid var(--line); border-bottom: 1px solid var(--line);
  padding: 26px 0; margin-top: 36px; }
.stats strong { display: block; font: 400 2rem var(--serif); color: var(--green); }
.stats span { font-size: .75rem; letter-spacing: .07em; text-transform: uppercase; color: var(--muted); }

.section { text-align: center; padding: 56px 0 22px; }
.section .title { font: 400 2.3rem/1.2 var(--serif); margin-top: 8px; color: var(--ink); }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 18px; }
.card { background: #fafcfb; border: 1px solid var(--line); border-radius: 18px; padding: 22px; }
.card strong { display: block; font: 600 1.15rem var(--serif); margin-bottom: 8px; color: var(--ink); }
.card p { color: var(--muted); font-size: .93rem; line-height: 1.6; margin: 0; }
.card em { display: block; font: italic 1.6rem var(--serif); color: var(--green); margin-bottom: 8px; }

.results { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 14px; margin: 6px 0 10px; }
.result { border: 1px solid var(--line); border-radius: 16px; padding: 16px 18px; background: #fff; }
.result strong { display: block; font: 400 2.1rem var(--serif); color: var(--ink); }
.result span { color: var(--muted); font-size: .85rem; }
.result.good { background: var(--green-soft); border-color: var(--green-line); }
.result.good strong { color: var(--green); }
.result.review { background: #fff8e6; border-color: #f1d48a; }

.stDownloadButton button, .stButton button { border-radius: 99px; padding: .55rem 1.4rem; font-weight: 600; }

@media (max-width: 700px) {
  .stats { grid-template-columns: repeat(2, 1fr); row-gap: 18px; }
  .flow { gap: 8px; } .sheet { grid-template-columns: repeat(4, 22px); padding: 10px; }
}
</style>
"""

_NAV = """
<div class="nav">
  <div class="brand"><span class="logo">&#10003;</span><span>Sheet<i>Tidy</i></span></div>
  <div class="pill">{pill}</div>
</div>
"""


def nav(local: bool) -> str:
    return _NAV.format(pill="Runs on your computer" if local else "Online demo")


DEMO_NOTICE = (
    "This is an online demo: files you upload are sent to the server that hosts it. "
    "Use the sample data or made-up files, not real customer data."
)

HERO = """
<div class="hero">
  <div class="eyebrow">Excel &amp; CSV cleaning</div>
  <div class="title">Messy spreadsheet in, <span class="accent">clean file out</span></div>
  <p class="lead">Upload a sales, stock or customer file. Duplicates are removed, dates,
  phone numbers and amounts are put into one format, and anything unclear is set aside for you
  to check.</p>
</div>
"""


def _sheet(cells: str) -> str:
    names = {"x": "bad", "w": "warn", "g": "gap", "h": "head", "o": "ok", ".": ""}
    return '<div class="sheet">' + "".join(f'<b class="{names[c]}"></b>' for c in cells) + "</div>"


ILLUSTRATION = f"""
<div class="flow">
  <figure>{_sheet("x.g..w.xg.w..g..")}
    <figcaption>Your messy file<small>duplicates, blanks, mixed formats</small></figcaption></figure>
  <div class="arrow">&#8594;</div>
  <figure>{_sheet("hhhhoooooooooooo")}
    <figcaption>One clean table<small>plus flagged rows and a report</small></figcaption></figure>
</div>
"""

_STATS = """
<div class="stats">
  <div><strong>0</strong><span>Sign-ups needed</span></div>
  <div><strong>&lt;30 s</strong><span>For 10,000 rows</span></div>
  <div><strong>3</strong><span>File types: sales, stock, customers</span></div>
  <div><strong>{word}</strong><span>{caption}</span></div>
</div>
"""


def stats(local: bool) -> str:
    word, caption = (("Private", "Files stay on this computer") if local
                     else ("Demo", "Use made-up data only"))
    return _STATS.format(word=word, caption=caption)

DETAILS = """
<div class="section"><div class="eyebrow">What it fixes</div>
  <div class="title">The weekly copy-and-paste jobs</div></div>
<div class="cards">
  <div class="card"><strong>Duplicate rows</strong>
    <p>Exact copies are removed and the first one is kept.</p></div>
  <div class="card"><strong>Dates and phones</strong>
    <p>Dates become YYYY-MM-DD. Phone numbers get one format with a country code.</p></div>
  <div class="card"><strong>Amounts and text</strong>
    <p>Currency symbols and commas are removed. Names and cities get consistent capitals.</p></div>
  <div class="card"><strong>Nothing silently lost</strong>
    <p>Rows that cannot be fixed go to a Flagged sheet. Your original file is never changed.</p></div>
</div>
<div class="section"><div class="eyebrow">How it works</div>
  <div class="title">Three steps</div></div>
<div class="cards">
  <div class="card"><em>01</em><strong>Upload</strong><p>Drop a .csv or .xlsx file into the box above.</p></div>
  <div class="card"><em>02</em><strong>Review</strong><p>See what was fixed and which rows need a person.</p></div>
  <div class="card"><em>03</em><strong>Download</strong><p>Get an Excel file with Clean, Flagged, Report and Changes sheets.</p></div>
</div>
"""


def result_cards(received: int, duplicates: int, fixed: int, flagged: int, clean: int) -> str:
    cards = [
        ("", received, "rows received"),
        ("good", clean, "clean rows"),
        ("", duplicates, "duplicates removed"),
        ("", fixed, "values fixed"),
        ("review", flagged, "rows to check"),
    ]
    return '<div class="results">' + "".join(
        f'<div class="result {kind}"><strong>{int(value):,}</strong><span>{label}</span></div>'
        for kind, value, label in cards
    ) + "</div>"
