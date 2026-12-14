import glob, html, os
from playwright.sync_api import sync_playwright

FONT = "/tmp/fonts/NotoSansDevanagari.ttf"
OUT_PDF = "/home/user/Constitution_Practice_Questions_HI_EN.pdf"
OUT_HTML = "/tmp/qbank/questions.html"

GROUPS = [
    ("PRE", "प्रस्तावना / Preamble"),
    ("P1", "भाग I – संघ और उसका क्षेत्र (Art 1–4) / Part I"),
    ("P2", "भाग II – नागरिकता (Art 5–11) / Part II"),
    ("P3", "भाग III – मौलिक अधिकार (Art 12–35) / Part III"),
    ("P4", "भाग IV – नीति निदेशक तत्व (Art 36–51) / Part IV"),
    ("P4a", "भाग IVA – मूल कर्तव्य (Art 51A) / Part IVA"),
    ("P5", "भाग V – संघ (Art 52–151) / Part V"),
    ("P6", "भाग VI – राज्य (Art 152–237) / Part VI"),
    ("P8", "भाग VII (हटाया गया) और भाग VIII – केंद्र शासित प्रदेश (Art 239–242) / Part VII & VIII"),
    ("P9", "भाग IX और IXB – पंचायत, सहकारिता / Part IX & IXB"),
    ("P10", "भाग X – अनुसूचित और जनजातीय क्षेत्र (Art 244) / Part X"),
    ("P11", "भाग XI – संघ-राज्य संबंध (Art 245–263) / Part XI"),
    ("P12", "भाग XII – वित्त, संपत्ति, अनुबंध (Art 264–300A) / Part XII"),
    ("P13", "भाग XIII – व्यापार और वाणिज्य (Art 301–307) / Part XIII"),
    ("P14", "भाग XIV और XIVA – सेवाएँ, न्यायाधिकरण / Part XIV & XIVA"),
    ("P15", "भाग XV – चुनाव (Art 324–329) / Part XV"),
    ("P16", "भाग XVI – विशेष वर्ग (Art 330–342) / Part XVI"),
    ("P17", "भाग XVII – राजभाषा (Art 343–351) / Part XVII"),
    ("P18", "भाग XVIII – आपातकालीन प्रावधान (Art 352–360) / Part XVIII"),
    ("P19", "भाग XIX – विविध (Art 361–367) / Part XIX"),
    ("P20", "भाग XX – संशोधन (Art 368) और संशोधन सूची / Part XX & Amendments"),
    ("P21", "भाग XXI – अस्थायी और विशेष प्रावधान (Art 369–392) / Part XXI"),
    ("P22", "भाग XXII – संक्षिप्त नाम, प्रारंभ, हिंदी पाठ, निरसन (Art 393–395) / Part XXII"),
    ("SCH", "अनुसूचियाँ (1–12) / Schedules"),
]
GROUP_TITLE = dict(GROUPS)
GROUP_ORDER = [g for g, _ in GROUPS]

def split_opt(s):
    if "~" in s:
        hi, en = s.split("~", 1)
        return hi.strip(), en.strip()
    return s.strip(), s.strip()

questions = []
for path in sorted(glob.glob("/tmp/qbank/[a-e]_*.txt")):
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("|")
            assert len(parts) == 8, (path, len(parts), line[:80])
            code, qhi, qen = parts[0], parts[1], parts[2]
            opts = [split_opt(x) for x in parts[3:7]]
            ans = int(parts[7])
            assert 1 <= ans <= 4, line[:80]
            assert code in GROUP_TITLE, code
            questions.append((code, qhi, qen, opts, ans))

# order by group order, keep file order within group
questions.sort(key=lambda q: GROUP_ORDER.index(q[0]))
total = len(questions)
print("total questions:", total)

LET = ["(a)", "(b)", "(c)", "(d)"]

def esc(s):
    return html.escape(s, quote=False)

rows_html = []
qno = 0
cur = None
for code, qhi, qen, opts, ans in questions:
    if code != cur:
        cur = code
        rows_html.append(f'<h2 class="grp">{esc(GROUP_TITLE[code])}</h2>')
    qno += 1
    opt_lines = []
    for i, (hi, en) in enumerate(opts):
        opt_lines.append(
            f'<div class="opt"><span class="let">{LET[i]}</span> '
            f'<span class="hi">{esc(hi)}</span>'
            + ("" if hi == en else f' <span class="en">/ {esc(en)}</span>')
            + "</div>"
        )
    rows_html.append(
        f'<div class="q">'
        f'<div class="qhi"><b>{qno}.</b> {esc(qhi)}</div>'
        f'<div class="qen">{esc(qen)}</div>'
        + "".join(opt_lines)
        + f'<div class="ans">उत्तर / Answer: {LET[ans-1]}</div>'
        + "</div>"
    )

# answer key
key_rows = []
for i, (code, qhi, qen, opts, ans) in enumerate(questions, 1):
    key_rows.append(f"<tr><td>{i}</td><td>{LET[ans-1]}</td></tr>")
half = (len(key_rows) + 1) // 2
key_table = (
    '<h2 class="grp">उत्तर-कुंजी / Answer Key</h2>'
    '<div class="keys"><table>' + "".join(key_rows[:half]) + "</table>"
    '<table>' + "".join(key_rows[half:]) + "</table></div>"
)

doc = f"""<!doctype html><html lang="hi"><head><meta charset="utf-8">
<style>
@font-face {{ font-family: 'NotoDev'; src: url('file://{FONT}'); }}
@page {{ size: A4; margin: 16mm 14mm 18mm 14mm; }}
body {{ font-family: 'NotoDev', sans-serif; font-size: 11pt; color: #111; line-height: 1.45; }}
.cover {{ text-align: center; padding-top: 60mm; page-break-after: always; }}
.cover h1 {{ font-size: 24pt; margin: 0 0 6mm 0; }}
.cover h3 {{ font-size: 15pt; font-weight: normal; color: #333; margin: 0 0 10mm 0; }}
.cover p {{ font-size: 11pt; color: #444; margin: 2mm 0; }}
h2.grp {{ font-size: 13pt; border-bottom: 1.5px solid #333; padding-bottom: 2mm; margin: 8mm 0 4mm 0; page-break-after: avoid; }}
.q {{ margin: 0 0 4mm 0; padding: 2mm 0 3mm 0; border-bottom: 0.5px solid #ccc; page-break-inside: avoid; }}
.qhi {{ font-size: 11.5pt; font-weight: bold; }}
.qen {{ font-size: 10.5pt; color: #333; margin: 0.5mm 0 1.5mm 6mm; }}
.opt {{ margin-left: 6mm; font-size: 10.5pt; }}
.opt .let {{ display: inline-block; width: 9mm; color: #555; }}
.opt .en {{ color: #555; }}
.ans {{ margin: 1mm 0 0 6mm; font-size: 9.5pt; color: #0a5c2e; font-weight: bold; }}
.keys {{ display: flex; gap: 10mm; }}
.keys table {{ border-collapse: collapse; font-size: 10pt; width: 50%; }}
.keys td {{ border: 0.5px solid #bbb; padding: 1mm 2mm; }}
.note {{ font-size: 9.5pt; color: #444; border: 0.8px solid #999; padding: 3mm; margin-top: 6mm; }}
</style></head><body>
<div class="cover">
  <h1>भारतीय संविधान – अभ्यास प्रश्न</h1>
  <h3>Constitution of India – Practice Questions (Hindi &amp; English)</h3>
  <p>कुल प्रश्न / Total questions: <b>{total}</b></p>
  <p>भाग-वार (Part-wise), SSC स्तर के बहुविकल्पीय (MCQ) / SSC-level multiple-choice</p>
  <p>हर प्रश्न हिंदी और अंग्रेज़ी दोनों में है। उत्तर हर प्रश्न के नीचे और अंत में उत्तर-कुंजी में हैं।</p>
  <p>Each question is in Hindi and English. Answers are given under each question and in the key at the end.</p>
  <div class="note">
    <b>सावधानी / Note:</b> ये प्रश्न "Constitution_SSC_Study_Guide.md" और संविधान के आधिकारिक PDF के article numbers पर आधारित हैं।
    अनुच्छेदों की संख्या, कट-ऑफ तारीखें और संशोधनों के वर्ष परीक्षा से पहले official text से एक बार ज़रूर मिला लें।<br>
    Based on the study guide and the official Constitution text (article numbers). Verify dates and amendment years against the official text before the exam.
  </div>
</div>
{''.join(rows_html)}
{key_table}
</body></html>"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(doc)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto("file://" + OUT_HTML, wait_until="load")
    pg.wait_for_timeout(500)
    pg.pdf(
        path=OUT_PDF,
        format="A4",
        print_background=True,
        display_header_footer=True,
        header_template="<span></span>",
        footer_template=(
            '<div style="font-size:8px;width:100%;text-align:center;color:#666;'
            'font-family:sans-serif;"><span class="pageNumber"></span> / '
            '<span class="totalPages"></span></div>'
        ),
        margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"},
    )
    b.close()
print("written", OUT_PDF)
