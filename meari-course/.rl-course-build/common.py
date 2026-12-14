"""Shared helpers for building the RL-in-Finance meari course.

Each topic is a dict:
    title   str  — the note title (also the [[link]] in course.md)
    lesson  str  — markdown body
    study   dict — kind: code|essay|quiz, plus prompt/starter/tests/answer/hint/questions
"""
import json, os, re, subprocess, sys, tempfile, textwrap

# The meari-course folder this script lives in (…/meari-course/.rl-course-build/).
COURSE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def slug(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def _scalar(v, indent):
    """YAML for a string: block scalar when multi-line, JSON-quoted otherwise."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    v = str(v)
    if "\n" in v:
        pad = " " * (indent + 2)
        body = "\n".join((pad + ln) if ln.strip() else "" for ln in v.rstrip("\n").split("\n"))
        return "|-\n" + body
    return json.dumps(v, ensure_ascii=False)


def _emit(obj, indent=0):
    pad = " " * indent
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                out.append(f"{pad}{k}:")
                out.append(_emit(v, indent + 2))
            else:
                out.append(f"{pad}{k}: {_scalar(v, indent)}")
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, dict):
                first = True
                for k, v in item.items():
                    lead = f"{pad}- " if first else f"{pad}  "
                    first = False
                    if isinstance(v, (dict, list)):
                        out.append(f"{lead}{k}:")
                        out.append(_emit(v, indent + 4))
                    else:
                        out.append(f"{lead}{k}: {_scalar(v, indent + 2)}")
            else:
                out.append(f"{pad}- {_scalar(item, indent)}")
    return "\n".join(out)


def note_text(topic, subject):
    fm = {
        "id": slug(topic["title"]),
        "source": "meari-course",
        "subject": subject,
        "title": topic["title"],
    }
    study = {}
    for k in ("kind", "lang", "prompt", "starter", "tests", "answer", "hint", "questions"):
        if k in topic["study"]:
            v = topic["study"][k]
            study[k] = textwrap.dedent(v).strip("\n") if isinstance(v, str) else v
    if study.get("tests"):
        study["tests"] = [textwrap.dedent(t).strip("\n") for t in study["tests"]]
    fm["study"] = study
    body = textwrap.dedent(topic["lesson"]).strip("\n") + "\n"
    return "---\n" + _emit(fm) + "\n---\n\n" + body


def run_python(code, tests):
    """Mirror meari's executor: solution + harness marker + tests, run with python3."""
    src = code + "\n\n# --- tutor test harness ---\n" + "".join(t + "\n" for t in tests)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "solution.py")
        with open(p, "w") as f:
            f.write(src)
        try:
            r = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=5)
        except subprocess.TimeoutExpired:
            return False, "TIMEOUT"
        return r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def check_topic(topic):
    s = topic["study"]
    problems = []
    if s["kind"] == "code":
        tests = [textwrap.dedent(t).strip("\n") for t in s["tests"]]
        ok, out = run_python(textwrap.dedent(s["answer"]).strip("\n"), tests)
        if not ok:
            problems.append("ANSWER FAILS:\n" + out)
        ok, _ = run_python(textwrap.dedent(s["starter"]).strip("\n"), tests)
        if ok:
            problems.append("STARTER PASSES (tests too weak)")
    if s["kind"] == "quiz":
        for q in s["questions"]:
            if not (0 <= q["answer"] < len(q["choices"])):
                problems.append("bad quiz answer index: " + q["q"])
    return problems


def write_course(folder, course_id, title, level, intro, modules, subject):
    """modules: list of (module name, [topics])."""
    path = os.path.join(COURSE_DIR, folder)
    os.makedirs(path, exist_ok=True)
    bad = 0
    for _, topics in modules:
        for t in topics:
            probs = check_topic(t)
            if probs:
                bad += 1
                print(f"✗ {t['title']}")
                for p in probs:
                    print("   " + p.replace("\n", "\n   "))
            else:
                print(f"✓ {t['title']}  ({t['study']['kind']})")
            fname = re.sub(r'[\\/:*?"<>|]', "-", t["title"]) + ".md"
            with open(os.path.join(path, fname), "w") as f:
                f.write(note_text(t, subject))
    lines = ["---", f"id: {course_id}", f"level: {level}", "source: meari-course",
             f"title: {json.dumps(title, ensure_ascii=False)}", "---", "", intro.strip(), ""]
    for name, topics in modules:
        lines.append(f"## {name}")
        lines += [f"- [[{t['title']}]]" for t in topics]
        lines.append("")
    with open(os.path.join(path, "course.md"), "w") as f:
        f.write("\n".join(lines))
    print(f"\n{sum(len(t) for _, t in modules)} topics, {bad} with problems → {path}")
    return bad
