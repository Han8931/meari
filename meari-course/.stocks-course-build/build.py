"""Upgrade 'Introduction to Stocks and Stock Trading' in place.

* appends a 'Going deeper' section (extras.py) to each original lesson,
  replacing any section a previous run added;
* writes the Practice and Module Quiz topics (practice.py), each one checked
  first: the answer must pass its tests and the starter must fail them;
* adds those topics to the end of their module in course.md.

Re-run with:  python3 build.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".rl-course-build"))
import common                      # noqa: E402
from extras import EXTRAS  # noqa: E402

# Everything from this heading on is regenerated; each extra starts with it.
MARKER = "## Going deeper"
OLD_MARKER = "<!-- going-deeper"  # an earlier run's marker, removed on sight
from practice import PRACTICE, QUIZ  # noqa: E402

COURSE = os.path.join(os.path.dirname(HERE), "Introduction to Stocks and Stock Trading")
SUBJECT = "Introduction to Stocks and Stock Trading"


def fname(title):
    return re.sub(r'[\\/:*?"<>|]', "-", title) + ".md"


def main():
    bad = 0
    for stem, extra in EXTRAS.items():
        path = os.path.join(COURSE, stem + ".md")
        text = open(path).read()
        text = text.split(OLD_MARKER)[0].split("\n" + MARKER)[0].rstrip("\n")
        with open(path, "w") as f:
            f.write(text + "\n\n" + extra.strip("\n") + "\n")
        print(f"+ deeper  {stem}")

    added = {}
    for m in range(5):
        topics = PRACTICE[m] + ([QUIZ[m]] if m in QUIZ else [])
        added[m] = [t["title"] for t in topics]
        for t in topics:
            probs = common.check_topic(t)
            if probs:
                bad += 1
                print(f"✗ {t['title']}\n   " + "\n   ".join(probs))
            else:
                print(f"✓ {t['title']}  ({t['study']['kind']})")
            with open(os.path.join(COURSE, fname(t["title"])), "w") as f:
                f.write(common.note_text(t, SUBJECT))

    # course.md: put each module's new links at the end of that module's list.
    lines = open(os.path.join(COURSE, "course.md")).read().split("\n")
    new_titles = {t for ts in added.values() for t in ts}
    lines = [l for l in lines if not (l.startswith("- [[") and l[4:-2] in new_titles)]
    out, module = [], -1
    for i, l in enumerate(lines):
        out.append(l)
        if l.startswith("## ") and l != "## Quick Summary":
            module += 1
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if module >= 0 and l.startswith("- [[") and not nxt.startswith("- [["):
            out += [f"- [[{t}]]" for t in added.get(module, [])]
    with open(os.path.join(COURSE, "course.md"), "w") as f:
        f.write("\n".join(out))
    print(f"\n{len(EXTRAS)} lessons deepened, {len(new_titles)} topics added, {bad} with problems")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
