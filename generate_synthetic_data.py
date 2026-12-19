"""Generate deterministic, fully synthetic CivicPulse demonstration records."""
from datetime import datetime, timedelta
from pathlib import Path
import csv
import random

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data" / "synthetic_dockets.csv"

def main():
    rng = random.Random(20261219)
    categories = ["Power interruption", "Voltage variation", "Meter service", "Connection request"]
    subdivisions = ["Northfield", "Lakeview", "Greenpark", "Hillcrest", "Riverside"]
    statuses = ["CLOSED", "OPEN", "IN PROGRESS"]
    start = datetime(2025, 11, 1)
    end = datetime(2026, 10, 31, 23, 59)
    total_minutes = int((end - start).total_seconds() // 60)
    rows = []
    for i in range(1, 1801):
        logged = start + timedelta(minutes=rng.randint(0, total_minutes))
        status = rng.choices(statuses, weights=[0.82, 0.10, 0.08], k=1)[0]
        if status == "CLOSED":
            closed = logged + timedelta(hours=round(rng.uniform(0.5, 96), 2))
            closed_text = closed.isoformat(sep=" ", timespec="seconds")
            restore_hours = round((closed - logged).total_seconds() / 3600, 2)
        else:
            closed_text = ""
            restore_hours = ""
        rows.append({
            "DOCKET_NO": f"DEMO-{i:06d}",
            "logged_at": logged.isoformat(sep=" ", timespec="seconds"),
            "closed_at": closed_text,
            "nature": rng.choice(categories),
            "subdivision": rng.choice(subdivisions),
            "status": status,
            "month": logged.strftime("%Y-%m"),
            "restore_hours": restore_hours,
            "eligible": True,
        })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Created {len(rows)} synthetic records: {OUTPUT}")

if __name__ == "__main__":
    main()
