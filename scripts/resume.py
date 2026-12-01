#!/usr/bin/env python3
"""Draft a one-page resume from an authorized JSON experience vault."""
import argparse
import json
import re
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from vault import default_vault


def build(data, lang, title):
    p = data.get("profile", {})
    zh = lang == "zh"
    lines = ["# " + p.get("display_name", "Candidate"), "", "**" + (title or ("求职简历" if zh else "Resume")) + "**", ""]
    edu = [x for x in data["experiences"] if x["category"] == "education"]
    if edu:
        lines += ["## " + ("教育经历" if zh else "Education"), ""]
        for x in edu:
            lines += ["### " + x["name"] + "  |  " + date_span(x), x["background"], ""]
    rows = [x for x in data["experiences"] if x["category"] != "education" and x["status"] in {"completed", "launched", "in_progress", "offer_pending"}]
    rows.sort(key=lambda x: (x["category"] not in {"internship", "project", "research", "competition"}, x.get("start_date") or ""), reverse=True)
    labels = {"internship": "实习经历" if zh else "Experience", "project": "项目经历" if zh else "Projects", "research": "科研经历" if zh else "Research", "competition": "竞赛经历" if zh else "Competitions", "campus": "校园经历" if zh else "Leadership", "other": "其他经历" if zh else "Other"}
    lines += ["## " + ("相关经历" if zh else "Relevant Experience"), ""]
    for x in rows:
        status = {"launched": "已上线" if zh else "Launched", "in_progress": "开发中" if zh else "In progress", "offer_pending": "待入职" if zh else "Offer pending"}.get(x["status"])
        lines += ["### " + x["name"] + ("  |  " + date_span(x) if date_span(x) else "") + ("  |  " + status if status else "")]
        if x.get("background"): lines.append(x["background"])
        for bullet in x.get("responsibilities", []): lines.append("- " + bullet)
        for result in x.get("quantified_results", []): lines.append("- " + result)
        if x.get("links"): lines.append("- " + ("链接：" if zh else "Link: ") + ", ".join(x["links"]))
        lines.append("")
    skills = [x["name"] for x in data.get("skills", []) if x.get("resume_include", True)]
    if skills:
        lines += ["## " + ("技能" if zh else "Skills"), "", "、".join(skills) if zh else ", ".join(skills), ""]
    return "\n".join(lines).strip() + "\n"


def date_span(row):
    return " – ".join(str(x) for x in (row.get("start_date"), row.get("end_date")) if x) or ""


def docx_write(md, path):
    body = []
    for line in md.splitlines():
        if not line.strip(): body.append("<w:p/>"); continue
        level = len(line) - len(line.lstrip("#")) if line.startswith("#") else 0
        text = line[level:].strip() if level else line
        style = {1: "Title", 2: "Heading1", 3: "Heading2"}.get(level, "Normal")
        is_bullet = text.startswith("- ") and level == 0
        if is_bullet: text = "• " + text[2:]
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if text.startswith("**") and text.endswith("**"):
            text = "<w:r><w:rPr><w:b/></w:rPr><w:t>{}</w:t></w:r>".format(text[2:-2])
        else:
            text = "<w:r><w:t xml:space=\"preserve\">{}</w:t></w:r>".format(text)
        if is_bullet: text = "<w:pPr><w:pStyle w:val=\"ListParagraph\"/></w:pPr>" + text
        body.append("<w:p><w:pPr><w:pStyle w:val=\"{}\"/></w:pPr>{}</w:p>".format(style, text))
    document = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="720" w:right="720" w:bottom="720" w:left="720"/></w:sectPr></w:body></w:document>""".format("".join(body))
    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="PingFang SC"/><w:sz w:val="18"/></w:rPr><w:pPr><w:spacing w:after="40" w:line="240"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="PingFang SC"/><w:b/><w:sz w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:sz w:val="24"/><w:color w:val="253858"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:sz w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="360" w:hanging="180"/></w:pPr></w:style></w:styles>"""
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>"""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", """<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>""")
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", styles)
        z.writestr("word/_rels/document.xml.rels", rels)


def pdf_write(md, path):
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except ImportError as exc:
        raise SystemExit("PDF export needs reportlab. Install with: python3 -m pip install reportlab") from exc
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    with tempfile.TemporaryDirectory() as td:
        candidate=Path(td)/"candidate.pdf"
        for scale in (1.0,0.92,0.84,0.76,0.68,0.60):
            body = ParagraphStyle("Body", fontName="STSong-Light", fontSize=8.4*scale, leading=10.3*scale, spaceAfter=2*scale, wordWrap="CJK", alignment=TA_LEFT)
            h1 = ParagraphStyle("Section", parent=body, fontSize=10.2*scale, leading=12*scale, textColor=colors.HexColor("#253858"), spaceBefore=5*scale, spaceAfter=2*scale)
            h2 = ParagraphStyle("Record", parent=body, fontSize=8.8*scale, leading=10.5*scale, spaceBefore=2*scale, spaceAfter=1*scale)
            title = ParagraphStyle("Name", parent=body, fontSize=16*scale, leading=18*scale, spaceAfter=4*scale)
            story=[]
            for line in md.splitlines():
                line=line.strip()
                if not line: continue
                if line.startswith("### "): style=h2; line=line[4:]
                elif line.startswith("## "): style=h1; line=line[3:]
                elif line.startswith("# "): style=title; line=line[2:]
                else: style=body
                if line.startswith("- "): line="• " + line[2:]
                line=re.sub(r"\*\*(.*?)\*\*",r"<b>\1</b>",line)
                story.append(Paragraph(line,style))
            doc=SimpleDocTemplate(str(candidate),pagesize=A4,rightMargin=28,leftMargin=28,topMargin=24,bottomMargin=24,title="Resume")
            doc.build(story)
            page_count=len(re.findall(rb"/Type\s*/Page\b",candidate.read_bytes()))
            if page_count==1:
                with candidate.open("rb") as source, path.open("wb") as target: target.write(source.read())
                return
        raise SystemExit("The resume draft still exceeds one A4 page at the compact layout size. Shorten or select fewer bullets, then export again.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vault", type=Path, default=default_vault())
    ap.add_argument("--language", choices=["zh", "en"], default="zh")
    ap.add_argument("--title", default="")
    ap.add_argument("--draft-md", type=Path, help="Use an agent-written, reviewed resume draft (recommended for translation and JD tailoring).")
    ap.add_argument("--format", choices=["md", "docx", "pdf"], default="md")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads((args.vault.expanduser() / "data/experiences.json").read_text(encoding="utf-8"))
    md = args.draft_md.read_text(encoding="utf-8") if args.draft_md else build(data, args.language, args.title)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "md": args.output.write_text(md, encoding="utf-8")
    elif args.format == "docx": docx_write(md, args.output)
    else:
        pdf_write(md, args.output)
    print(str(args.output))


if __name__ == "__main__": main()
