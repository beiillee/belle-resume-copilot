#!/usr/bin/env python3
"""Manage a local Belle experience vault with validation and reversible history."""
import argparse
import copy
import datetime as dt
import json
import os
import re
import shutil
import sys
import uuid
from pathlib import Path

STATUSES = {"completed", "launched", "in_progress", "planned", "offer_pending", "needs_verification"}
CATEGORIES = {"education", "internship", "project", "research", "competition", "campus", "other"}
REQUIRED = {"id", "category", "name", "start_date", "end_date", "background", "responsibilities", "tech_stack", "quantified_results", "status", "links", "skill_tags", "source", "created_at", "updated_at", "notes"}


def default_vault():
    if os.environ.get("BELLE_EXPERIENCE_VAULT"):
        return Path(os.environ["BELLE_EXPERIENCE_VAULT"]).expanduser()
    return Path.home() / "Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault"


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def paths(vault):
    return vault / "data/experiences.json", vault / "history/snapshots", vault / "history/changes.jsonl"


def load(vault):
    data_file, _, _ = paths(vault)
    return json.loads(data_file.read_text(encoding="utf-8"))


def save(vault, data, action, record_id=None):
    data_file, snapshot_dir, log_file = paths(vault)
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    if data_file.exists():
        before = data_file.read_bytes()
        stamp = now().replace(":", "").replace("-", "")
        snapshot = snapshot_dir / (stamp + "-" + uuid.uuid4().hex[:8] + ".json")
        snapshot.write_bytes(before)
    data_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with log_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp": now(), "action": action, "record_id": record_id}, ensure_ascii=False) + "\n")


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["top-level value must be an object"]
    for key in ("schema_version", "profile", "skills", "certificates", "awards", "portfolio", "experiences"):
        if key not in data:
            errors.append("missing top-level field: " + key)
    rows = data.get("experiences", [])
    ids = set()
    names = {}
    for i, row in enumerate(rows):
        prefix = "experiences[{}]".format(i)
        if not isinstance(row, dict):
            errors.append(prefix + " must be an object")
            continue
        missing = REQUIRED - set(row)
        if missing:
            errors.append(prefix + " missing: " + ", ".join(sorted(missing)))
        rid = row.get("id")
        if rid in ids:
            errors.append("duplicate id: " + str(rid))
        ids.add(rid)
        if row.get("category") not in CATEGORIES:
            errors.append(prefix + " invalid category")
        if row.get("status") not in STATUSES:
            errors.append(prefix + " invalid status")
        if not isinstance(row.get("name"), str) or not row.get("name", "").strip():
            errors.append(prefix + " name must be non-empty")
        normalized = re.sub(r"\W+", "", str(row.get("name", "")).casefold())
        key = (row.get("category"), normalized)
        if normalized and key in names:
            errors.append("possible duplicate records: {} and {} ({})".format(names[key], rid, row.get("name")))
        names[key] = rid
        for key in ("responsibilities", "tech_stack", "quantified_results", "links", "skill_tags", "source"):
            if not isinstance(row.get(key), list):
                errors.append(prefix + " " + key + " must be an array")
    for collection in ("skills", "certificates", "awards", "portfolio"):
        values=data.get(collection,[])
        if not isinstance(values,list):
            errors.append(collection+" must be an array")
            continue
        seen=set()
        for i,row in enumerate(values):
            if not isinstance(row,dict): errors.append("{}[{}] must be an object".format(collection,i)); continue
            if row.get("id") and row["id"] in seen: errors.append("duplicate {} id: {}".format(collection,row["id"]))
            if row.get("id"): seen.add(row["id"])
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vault", type=Path, default=default_vault())
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("list")
    q = sub.add_parser("show"); q.add_argument("id")
    q = sub.add_parser("add"); q.add_argument("--record-json", type=Path, required=True)
    q = sub.add_parser("update"); q.add_argument("id"); q.add_argument("--patch-json", type=Path, required=True)
    q = sub.add_parser("delete"); q.add_argument("id"); q.add_argument("--confirm-record", required=True)
    q = sub.add_parser("history"); q.add_argument("--limit", type=int, default=20)
    q = sub.add_parser("rollback"); q.add_argument("snapshot", help="snapshot filename from history/snapshots")
    q = sub.add_parser("export"); q.add_argument("output", type=Path)
    q = sub.add_parser("import"); q.add_argument("input", type=Path); q.add_argument("--confirm-import", action="store_true")
    q = sub.add_parser("collection-list"); q.add_argument("collection", choices=["skills", "certificates", "awards", "portfolio"])
    q = sub.add_parser("collection-add"); q.add_argument("collection", choices=["skills", "certificates", "awards", "portfolio"]); q.add_argument("--entry-json", type=Path, required=True)
    q = sub.add_parser("collection-update"); q.add_argument("collection", choices=["skills", "certificates", "awards", "portfolio"]); q.add_argument("entry_id"); q.add_argument("--patch-json", type=Path, required=True)
    q = sub.add_parser("collection-delete"); q.add_argument("collection", choices=["skills", "certificates", "awards", "portfolio"]); q.add_argument("entry_id"); q.add_argument("--confirm-entry", required=True)
    args = p.parse_args()
    vault = args.vault.expanduser().resolve()
    if args.cmd == "import":
        if not args.confirm_import:
            p.error("import changes private records; pass --confirm-import after reviewing the source")
        data = json.loads(args.input.read_text(encoding="utf-8"))
    elif args.cmd == "rollback":
        snap = (paths(vault)[1] / args.snapshot).resolve()
        if snap.parent != paths(vault)[1].resolve() or not snap.is_file():
            p.error("snapshot not found in this vault")
        data = json.loads(snap.read_text(encoding="utf-8"))
    else:
        data = load(vault)
    if args.cmd == "validate":
        errors = validate(data)
        print("VALID" if not errors else "INVALID\n" + "\n".join(errors))
        return int(bool(errors))
    if args.cmd == "list":
        for r in data["experiences"]: print("{}\t{}\t{}\t{}".format(r["id"], r["status"], r["category"], r["name"]))
    elif args.cmd == "show":
        row = next((x for x in data["experiences"] if x["id"] == args.id), None)
        if not row: print("not found", file=sys.stderr); return 1
        print(json.dumps(row, ensure_ascii=False, indent=2))
    elif args.cmd == "history":
        log = paths(vault)[2]
        lines = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
        for line in lines[-args.limit:]: print(line)
        for f in sorted(paths(vault)[1].glob("*.json"))[-args.limit:]: print("SNAPSHOT\t" + f.name)
    elif args.cmd == "export":
        args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif args.cmd == "add":
        row = json.loads(args.record_json.read_text(encoding="utf-8")); row.setdefault("created_at", now()); row["updated_at"] = now()
        if any(r["id"] == row.get("id") for r in data["experiences"]): p.error("id already exists")
        data["experiences"].append(row)
        errors = validate(data)
        if errors: p.error("; ".join(errors))
        save(vault, data, "add", row["id"])
    elif args.cmd == "update":
        row = next((x for x in data["experiences"] if x["id"] == args.id), None)
        if not row: p.error("record not found")
        patch = json.loads(args.patch_json.read_text(encoding="utf-8"))
        if set(patch) - (REQUIRED - {"id", "created_at"}): p.error("patch contains immutable or unknown fields")
        row.update(patch); row["updated_at"] = now()
        errors = validate(data)
        if errors: p.error("; ".join(errors))
        save(vault, data, "update", args.id)
    elif args.cmd == "delete":
        if args.confirm_record != args.id: p.error("--confirm-record must exactly match the id")
        if not any(r["id"] == args.id for r in data["experiences"]): p.error("record not found")
        data["experiences"] = [r for r in data["experiences"] if r["id"] != args.id]
        save(vault, data, "delete_tombstone", args.id)
    elif args.cmd == "rollback":
        errors = validate(data)
        if errors: p.error("snapshot invalid: " + "; ".join(errors))
        save(vault, data, "rollback", args.snapshot)
    elif args.cmd == "import":
        errors = validate(data)
        if errors: p.error("import invalid: " + "; ".join(errors))
        save(vault, data, "import")
    elif args.cmd == "collection-list":
        for row in data[args.collection]: print(json.dumps(row,ensure_ascii=False))
    elif args.cmd == "collection-add":
        row=json.loads(args.entry_json.read_text(encoding="utf-8")); row.setdefault("id",uuid.uuid4().hex[:12]); row.setdefault("created_at",now()); row["updated_at"]=now()
        if any(x.get("id")==row["id"] for x in data[args.collection]): p.error("entry id already exists")
        data[args.collection].append(row); save(vault,data,"collection_add:"+args.collection,row["id"])
    elif args.cmd == "collection-update":
        row=next((x for x in data[args.collection] if x.get("id")==args.entry_id),None)
        if not row: p.error("entry not found")
        patch=json.loads(args.patch_json.read_text(encoding="utf-8"))
        if "id" in patch or "created_at" in patch: p.error("id and created_at are immutable")
        row.update(patch); row["updated_at"]=now(); save(vault,data,"collection_update:"+args.collection,args.entry_id)
    elif args.cmd == "collection-delete":
        if args.confirm_entry != args.entry_id: p.error("--confirm-entry must exactly match the entry id")
        old_len=len(data[args.collection]); data[args.collection]=[x for x in data[args.collection] if x.get("id")!=args.entry_id]
        if len(data[args.collection])==old_len: p.error("entry not found")
        save(vault,data,"collection_delete_tombstone:"+args.collection,args.entry_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
