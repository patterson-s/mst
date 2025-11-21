from __future__ import annotations
import json
from pathlib import Path
from typing import List, Dict

DATA_PATH = Path("contacts.json")

def load_contacts() -> List[Dict]:
    if DATA_PATH.exists():
        return json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return []

def save_contacts(contacts: List[Dict]) -> None:
    # normalize + sort
    normed = []
    seen = set()
    for c in contacts:
        name = (c.get("name") or "").strip()
        email = (c.get("email") or "").strip()
        core = bool(c.get("core", False))
        if not email:
            continue
        key = email.lower()
        if key in seen:
            # update first instance's fields if later has stronger info
            for x in normed:
                if x["email"].lower() == key:
                    if name and not x["name"]:
                        x["name"] = name
                    x["core"] = x["core"] or core
            continue
        seen.add(key)
        normed.append({"name": name, "email": email, "core": core})
    normed.sort(key=lambda c: (c["name"].lower(), c["email"].lower()))

    # write main file
    DATA_PATH.write_text(json.dumps(normed, ensure_ascii=False, indent=2), encoding="utf-8")

    # write backup
    from datetime import datetime
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = DATA_PATH.with_name(f"contacts_{stamp}.json")
    backup.write_text(json.dumps(normed, ensure_ascii=False, indent=2), encoding="utf-8")

def add_or_update(contacts: List[Dict], name: str, email: str, core: bool) -> List[Dict]:
    key = email.strip().lower()
    updated = False
    for c in contacts:
        if c.get("email","").strip().lower() == key:
            c["name"] = (name or "").strip()
            c["core"] = bool(core)
            updated = True
            break
    if not updated:
        contacts.append({"name": (name or "").strip(), "email": email.strip(), "core": bool(core)})
    return contacts
