#!/usr/bin/env python3
"""Evidence-first JD matcher using transparent keyword overlap."""
import argparse
import json
import re
from pathlib import Path
from vault import default_vault


def tokens(text):
    found = set(re.findall(r"[a-z][a-z0-9+#.]{1,}", text.lower()))
    for chunk in re.findall(r"[\u3400-\u9fff]+", text):
        found.update(chunk[i:i+2] for i in range(len(chunk)-1))
    return found


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("jd", type=Path)
    ap.add_argument("--vault", type=Path, default=default_vault())
    ap.add_argument("--output", type=Path)
    a=ap.parse_args()
    jd=a.jd.read_text(encoding="utf-8"); jt=tokens(jd)
    data=json.loads((a.vault.expanduser()/"data/experiences.json").read_text(encoding="utf-8"))
    matches=[]; evidence_terms=set()
    for row in data["experiences"]:
        corpus=" ".join([row["name"],row["background"]," ".join(row["responsibilities"])," ".join(row["tech_stack"])," ".join(row["skill_tags"])])
        overlap=sorted(jt & tokens(corpus))
        if overlap:
            evidence_terms.update(overlap)
            matches.append({"id":row["id"],"name":row["name"],"category":row["category"],"status":row["status"],"evidence_terms":overlap,"responsibilities":row["responsibilities"],"notes":row["notes"]})
    skills=[]
    for s in data.get("skills",[]):
        if jt & tokens(s["name"]): skills.append(s["name"]); evidence_terms.update(jt & tokens(s["name"]))
    report={"method":"Transparent lexical overlap; not a model score or independent verification.","matched_experiences":matches,"matching_skills":sorted(set(skills)),"terms_without_direct_record_overlap":sorted(jt-evidence_terms),"cautions":["Check every match against the original evidence before using it.","Transferable experience and missing requirements need human or agent interpretation.","Do not convert in-progress, planned, offer-pending, or needs-verification records into completed claims."]}
    rendered=json.dumps(report,ensure_ascii=False,indent=2)+"\n"
    if a.output: a.output.write_text(rendered,encoding="utf-8")
    else: print(rendered,end="")

if __name__=="__main__": main()
