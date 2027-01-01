"""Doc file JUnit XML (PHPUnit hoac pytest), xuat CSV va in thong ke theo module.

Dung: python tong_hop_ket_qua.py ket_qua.xml ket_qua.csv
PASS / FAIL / ERROR lay tu log that. Test bi skip duoc ghi BLOCKED, kem ly do.
"""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

TRACE = {  # lop test Bai 1 -> muc SRS
    "CreditLoadPolicy": "3", "ScheduleConflictChecker": "4", "PrerequisiteChecker": "5",
    "TuitionCalculator": "6", "InstallmentCalculator": "7",
    "RegistrationEligibilityService": "8", "InvoiceQuotationService": "9",
}


def status(case):
    for tag, name in (("failure", "FAIL"), ("error", "ERROR"), ("skipped", "BLOCKED")):
        node = case.find(tag)
        if node is not None:
            text = (node.get("message") or node.text or "").strip()
            return name, text.splitlines()[0][:300] if text else ""
    return "PASS", ""


def main(src, dst):
    rows, stats = [], defaultdict(Counter)
    for case in ET.parse(src).iter("testcase"):
        module = re.split(r"[.\\]", case.get("classname") or case.get("class") or "")[-1]
        name = case.get("name", "")
        ids = re.findall(r"B\d-\d\d-TC\d\d", name)
        ids += [p.get("value") for p in case.iter("property") if p.get("name") == "tc"]
        muc = next((v for k, v in TRACE.items() if module.startswith(k)), "")
        st, reason = status(case)
        rows.append([" ".join(ids), module, muc, name, st, reason])
        stats[module][st] += 1
    with open(dst, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Ma TC", "Module", "Muc SRS Bai 1", "Ten test", "Ket qua", "Ly do"])
        w.writerows(rows)
    print(f"{'Module':45}{'Tong':>6}{'PASS':>6}{'FAIL':>6}{'ERROR':>7}{'BLOCKED':>9}")
    for m, c in sorted(stats.items()):
        print(f"{m:45}{sum(c.values()):>6}{c['PASS']:>6}{c['FAIL']:>6}{c['ERROR']:>7}{c['BLOCKED']:>9}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
