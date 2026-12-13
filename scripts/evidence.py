"""Offline file receipts, SBOM triage and C2PA JSON triage. No trust decisions."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()


def inventory(doc):
    if doc.get("bomFormat") != "CycloneDX":
        raise ValueError("expected CycloneDX JSON")
    pending = list(doc.get("components", []))
    total = 0
    flagged = []
    while pending:
        item = pending.pop()
        total += 1
        pending.extend(item.get("components", []))
        labels = []
        for entry in item.get("licenses", []):
            lic = entry.get("license", {})
            labels.append(entry.get("expression") or lic.get("id") or lic.get("name") or "")
        if not labels or any(s.strip().upper() in ("", "NOASSERTION", "NONE", "UNKNOWN")
                             for s in labels) or not item.get("name"):
            flagged.append(total)
    return {"components": total, "check_reverse_order_positions": flagged,
            "action": "missing" if flagged or not total else "manual_review"}


def provenance(doc):
    active = doc.get("active_manifest")
    found = isinstance(active, str) and active in doc.get("manifests", {})
    state = str(doc.get("validation_state", "unknown"))
    failures = []

    def scan(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key in ("failure", "failures", "validation_status") and value:
                    failures.append(key)
                scan(value)
        elif isinstance(obj, list):
            for child in obj:
                scan(child)
    scan(doc)
    return dict(active_present=found, state=state, flagged_sections=len(failures),
                action="manual_review" if found and not failures and
                state.lower() in ("valid", "trusted") else "hold")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["sha256", "sbom", "c2pa"])
    p.add_argument("file", type=Path)
    p.add_argument("--expect", help="expected file SHA-256 (sha256 mode)")
    a = p.parse_args()
    if a.mode == "sha256":
        value = digest(a.file)
        print(value)
        raise SystemExit(int(a.expect is not None and value != a.expect.lower()))
    if a.expect:
        p.error("--expect requires sha256")
    data = json.loads(a.file.read_text(encoding="utf-8-sig"))
    result = (inventory if a.mode == "sbom" else provenance)(data)
    print(json.dumps(result))
    raise SystemExit(int(result["action"] != "manual_review"))
