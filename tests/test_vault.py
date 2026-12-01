import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VAULT=ROOT/"scripts/vault.py"
RESUME=ROOT/"scripts/resume.py"
MATCH=ROOT/"scripts/match_jd.py"
SAMPLE=ROOT/"examples/sample-experiences.json"

class VaultIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=Path(tempfile.mkdtemp(prefix="belle-vault-test-")); self.vault=self.tmp/"vault"
        (self.vault/"data").mkdir(parents=True); (self.vault/"history").mkdir()
        shutil.copy(SAMPLE,self.vault/"data/experiences.json")
    def tearDown(self): shutil.rmtree(self.tmp)
    def run_vault(self,*args,ok=True):
        p=subprocess.run([sys.executable,str(VAULT),"--vault",str(self.vault),*args],capture_output=True,text=True)
        if ok and p.returncode: self.fail(p.stderr+p.stdout)
        return p
    def test_validate_list_and_show_complete_data(self):
        self.assertIn("VALID",self.run_vault("validate").stdout)
        self.assertIn("Sample Inventory Dashboard",self.run_vault("list").stdout)
        self.assertIn("synthetic sample",self.run_vault("show","EXP-001").stdout)
    def test_add_update_delete_persists_with_rollback(self):
        rec=json.loads((ROOT/"examples/sample-experiences.json").read_text())['experiences'][0]
        rec.update(id="EXP-002",name="Second Synthetic Project")
        add=self.tmp/"add.json"; add.write_text(json.dumps(rec))
        self.run_vault("add","--record-json",str(add))
        self.assertIn("Second Synthetic Project",(self.vault/"data/experiences.json").read_text())
        patch=self.tmp/"patch.json"; patch.write_text(json.dumps({"status":"in_progress"}))
        self.run_vault("update","EXP-002","--patch-json",str(patch))
        data=json.loads((self.vault/"data/experiences.json").read_text())
        self.assertEqual(next(x for x in data['experiences'] if x['id']=='EXP-002')['status'],'in_progress')
        snaps=sorted((self.vault/"history/snapshots").glob("*.json")); self.assertTrue(snaps)
        restore=next(s for s in snaps if '"id": "EXP-002"' in s.read_text())
        self.run_vault("delete","EXP-002","--confirm-record","EXP-002")
        self.assertNotIn("EXP-002",(self.vault/"data/experiences.json").read_text())
        self.run_vault("rollback",restore.name)
        self.assertIn("EXP-002",(self.vault/"data/experiences.json").read_text())
        self.assertTrue((self.vault/"history/changes.jsonl").exists())
    def test_delete_requires_exact_confirmation(self):
        self.assertNotEqual(self.run_vault("delete","EXP-001","--confirm-record","wrong",ok=False).returncode,0)
    def test_duplicate_experience_is_flagged(self):
        data=json.loads((self.vault/"data/experiences.json").read_text())
        row=dict(data["experiences"][0]); row["id"]="EXP-002"; data["experiences"].append(row)
        (self.vault/"data/experiences.json").write_text(json.dumps(data))
        result=self.run_vault("validate",ok=False)
        self.assertIn("possible duplicate records",result.stdout)
    def test_skills_certificates_awards_and_portfolio_crud(self):
        entry=self.tmp/"certificate.json"; entry.write_text(json.dumps({"name":"Synthetic Certificate","issuer":"Example Org"}))
        self.run_vault("collection-add","certificates","--entry-json",str(entry))
        data=json.loads((self.vault/"data/experiences.json").read_text()); cert=data["certificates"][0]
        self.assertTrue(cert["id"] and cert["created_at"] and cert["updated_at"])
        patch=self.tmp/"certificate-patch.json"; patch.write_text(json.dumps({"issuer":"Example Institute"}))
        self.run_vault("collection-update","certificates",cert["id"],"--patch-json",str(patch))
        self.assertIn("Example Institute",(self.vault/"data/experiences.json").read_text())
        self.run_vault("collection-delete","certificates",cert["id"],"--confirm-entry",cert["id"])
        self.assertNotIn("Synthetic Certificate",(self.vault/"data/experiences.json").read_text())
    def test_jd_match_reports_evidence_and_cautions(self):
        jd=self.tmp/"jd.txt"; jd.write_text("Python data dashboard inventory",encoding="utf-8")
        p=subprocess.run([sys.executable,str(MATCH),str(jd),"--vault",str(self.vault)],capture_output=True,text=True,check=True)
        self.assertIn("Sample Inventory Dashboard",p.stdout); self.assertIn("not a model score",p.stdout)
    def test_chinese_english_and_docx_pdf_exports(self):
        zh=self.tmp/"zh.md"; en=self.tmp/"en.md"
        zh_draft=self.tmp/"zh-draft.md"; zh_draft.write_text("# 示例候选人\n\n## 项目经历\n\n- 使用 Python 构建库存看板。\n",encoding="utf-8")
        en.write_text("# Alex Example\n\n## Experience\n\nBuilt a sample inventory dashboard.\n",encoding="utf-8")
        subprocess.run([sys.executable,str(RESUME),"--vault",str(self.vault),"--language","zh","--format","md","--output",str(zh)],check=True)
        self.assertIn("相关经历",zh.read_text())
        docx=self.tmp/"resume.docx"
        subprocess.run([sys.executable,str(RESUME),"--vault",str(self.vault),"--language","en","--format","docx","--draft-md",str(en),"--output",str(docx)],check=True)
        self.assertTrue(docx.is_file() and docx.stat().st_size>500)
        with zipfile.ZipFile(docx) as z: self.assertIn("Alex Example",z.read("word/document.xml").decode())
        pdf=self.tmp/"resume.pdf"
        subprocess.run([sys.executable,str(RESUME),"--vault",str(self.vault),"--language","en","--format","pdf","--draft-md",str(en),"--output",str(pdf)],check=True)
        self.assertTrue(pdf.is_file() and pdf.stat().st_size>500)
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b",pdf.read_bytes())),1)
        zh_docx=self.tmp/"resume-zh.docx"; zh_pdf=self.tmp/"resume-zh.pdf"
        subprocess.run([sys.executable,str(RESUME),"--vault",str(self.vault),"--language","zh","--format","docx","--draft-md",str(zh_draft),"--output",str(zh_docx)],check=True)
        subprocess.run([sys.executable,str(RESUME),"--vault",str(self.vault),"--language","zh","--format","pdf","--draft-md",str(zh_draft),"--output",str(zh_pdf)],check=True)
        with zipfile.ZipFile(zh_docx) as z: self.assertIn("示例候选人",z.read("word/document.xml").decode())
        self.assertTrue(zh_pdf.stat().st_size>500)
    def test_resume_keeps_status_boundaries(self):
        data=json.loads((self.vault/"data/experiences.json").read_text())
        ongoing=dict(data["experiences"][0]); ongoing.update(id="EXP-002",name="In Progress Sample",status="in_progress")
        planned=dict(data["experiences"][0]); planned.update(id="EXP-003",name="Planned Sample",status="planned")
        offer=dict(data["experiences"][0]); offer.update(id="EXP-004",name="Offer Sample",status="offer_pending")
        data["experiences"] += [ongoing,planned,offer]
        vaultfile=self.vault/"data/experiences.json"; vaultfile.write_text(json.dumps(data))
        output=self.tmp/"status-resume.md"
        subprocess.run([sys.executable,str(RESUME),"--vault",str(self.vault),"--language","en","--format","md","--output",str(output)],check=True)
        rendered=output.read_text()
        self.assertIn("In progress",rendered); self.assertIn("Offer pending",rendered); self.assertNotIn("Planned Sample",rendered)

if __name__=="__main__": unittest.main()
