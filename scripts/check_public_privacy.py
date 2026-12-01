#!/usr/bin/env python3
"""Scan the public skill tree and Git history for common private-data leaks."""
import argparse
import re
import subprocess
import json
from pathlib import Path

PATTERNS = [("email-like value", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)), ("Chinese mobile number", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")), ("token-like value", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,})\b")), ("credential assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password)\s*[:=]\s*[^\s\"']{8,}"))]

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("public_dir",type=Path); ap.add_argument("--vault",type=Path); a=ap.parse_args()
    root=a.public_dir.resolve(); findings=[]
    vault=a.vault.expanduser().resolve() if a.vault else root.parent/"belle-experience-vault"
    markers=set()
    data_file=vault/"data/experiences.json"
    if data_file.is_file():
        data=json.loads(data_file.read_text(encoding="utf-8"))
        profile=data.get("profile",{})
        for key in ("display_name",):
            value=profile.get(key)
            if value: markers.add(str(value))
        for row in data.get("experiences",[]):
            for key in ("name",):
                if row.get(key): markers.add(str(row[key]))
            markers.update(row.get("links",[]))
        for row in data.get("portfolio",[]):
            if row.get("url"): markers.add(row["url"])
        for src in profile.get("sources",[]): markers.add(Path(src).name)
    markers={m for m in markers if len(m)>7}
    for p in root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts: continue
        try: body=p.read_text(encoding="utf-8")
        except (UnicodeDecodeError,OSError): continue
        for marker in markers:
            if marker.casefold() in body.casefold(): findings.append("{}: private marker {}".format(p.relative_to(root),marker))
        for label,pattern in PATTERNS:
            if pattern.search(body): findings.append("{}: {}".format(p.relative_to(root),label))
    git=root/".git"
    if git.exists():
        commits=subprocess.run(["git","-C",str(root),"rev-list","--all"],capture_output=True,text=True,check=False).stdout.splitlines()
        for commit in commits:
            r=subprocess.run(["git","-C",str(root),"show","--format=","--no-ext-diff",commit],capture_output=True,text=True,check=False)
            for marker in markers:
                if marker.casefold() in r.stdout.casefold(): findings.append("Git history {} contains private marker {}".format(commit[:8],marker))
    if findings:
        print("PRIVACY REVIEW FAILED\n"+"\n".join(sorted(set(findings)))); return 1
    print("PRIVACY REVIEW PASSED: scanned {} files; checked {} private markers plus email-like values and common tokens.".format(sum(1 for p in root.rglob("*") if p.is_file() and ".git" not in p.parts),len(markers)))
    return 0
if __name__=="__main__": raise SystemExit(main())
