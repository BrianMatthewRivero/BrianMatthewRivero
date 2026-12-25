#!/usr/bin/env python3
"""
Appends a sanitized visitor entry to guestbook.json and updates the
<!-- GUESTBOOK:START --> ... <!-- GUESTBOOK:END --> terminal log in README.md.
"""
import argparse
import datetime
import json
import os
import re
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUESTBOOK_PATH = os.path.join(ROOT, "guestbook.json")
README_PATH = os.path.join(ROOT, "README.md")

START_MARKER = "<!-- GUESTBOOK:START -->"
END_MARKER = "<!-- GUESTBOOK:END -->"
MAX_ENTRIES = 8


def sanitize(text: str, max_len: int = 72) -> str:
    # Strip newlines, backticks, and control chars so the terminal code block stays clean
    cleaned = re.sub(r"[\r\n\t`]+", " ", text or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def render_log_block(entries: list) -> str:
    lines = ["```text"]
    for entry in entries[:MAX_ENTRIES]:
        date = entry.get("date", "----")
        user = f"@{entry.get('user', 'guest')}"
        msg = entry.get("message", "")
        lines.append(f"[{date}] {user:<20} :: {msg}")
    lines.append("```")
    return "\n".join(lines)


def update_readme(entries: list) -> None:
    if not os.path.exists(README_PATH):
        return
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    if START_MARKER not in content or END_MARKER not in content:
        return

    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        flags=re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{render_log_block(entries)}\n{END_MARKER}"
    updated = pattern.sub(lambda _: replacement, content, count=1)

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(updated)


def main():
    parser = argparse.ArgumentParser(description="Update /var/log/visitors.log guestbook.")
    parser.add_argument("--user", help="GitHub username signing the guestbook")
    parser.add_argument("--message", help="Guestbook message")
    args = parser.parse_args()

    entries = []
    if os.path.exists(GUESTBOOK_PATH):
        with open(GUESTBOOK_PATH, "r", encoding="utf-8") as f:
            entries = json.load(f)

    if args.user and args.message:
        msg = sanitize(args.message)
        user = sanitize(args.user.lstrip("@"), max_len=24) or "visitor"
        if msg:
            today = datetime.datetime.now(ZoneInfo("Asia/Manila")).strftime("%Y-%m-%d")
            entries.insert(0, {"date": today, "user": user, "message": msg})
            entries = entries[:MAX_ENTRIES]
            with open(GUESTBOOK_PATH, "w", encoding="utf-8") as f:
                json.dump(entries, f, indent=2)
                f.write("\n")

    update_readme(entries)
    print(f"Synced guestbook ({len(entries)} entries).")


if __name__ == "__main__":
    main()
