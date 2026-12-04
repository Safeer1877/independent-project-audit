"""Re-aggregate the supplied historical independent-review measurements, not new audits."""
import csv
from pathlib import Path
from statistics import mean

with Path(__file__).with_name("runs.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({r["run"] for r in rows}) == 17
print("condition | runs | found/total | false positives | mean tokens | mean seconds | mean report words | cost n")
for condition in ("plain", "v1.0", "v1.1", "v1.1-quick"):
    selected = [r for r in rows if r["condition"] == condition]
    cost = [r for r in selected if r["tokens"] and r["duration_ms"]]
    found = sum(int(r["found"]) for r in selected)
    total = sum(int(r["total"]) for r in selected)
    fp = sum(int(r["false_positives"]) for r in selected)
    print(f"{condition} | {len(selected)} | {found}/{total} | {fp} | "
          f"{mean(int(r['tokens']) for r in cost):.0f} | "
          f"{mean(int(r['duration_ms']) for r in cost)/1000:.0f} | "
          f"{mean(int(r['report_words']) for r in selected):.0f} | {len(cost)}")
