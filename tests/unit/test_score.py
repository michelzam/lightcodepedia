"""tools/score.py: one learner, two pages of a two-module course — one done (quiz won,
proof green), one opened but not done, the rest never opened. Run: python3 -m pytest tests/unit -q"""
import csv, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = "gh:uwm-build-ai/uwm-build-ai-vault/courses/demo_course/"


def test_score_counts_pages_done(tmp_path):
    course = tmp_path / "courses" / "demo_course"
    for m, pages in (("module_00", ["00_a", "01_b"]), ("module_01", ["00_c", "01_d"])):
        (course / m).mkdir(parents=True)
        for p in pages:
            (course / m / (p + ".md")).write_text("# page\n")
    bench = tmp_path / "notes" / "ada"
    bench.mkdir(parents=True)
    (bench / "__progress.txt").write_text(
        "# lc-progress v2\n"
        + "%smodule_00/00_a\t3/3\t1/1\t2026-10-20T10:00:00Z\tb\n" % V
        + "%smodule_00/01_b\t2/3\t1/1\t2026-10-21T10:00:00Z\tb\n" % V
        + "%smodule_01/00_c\t0/0\t1/1\t2026-10-19T10:00:00Z\tb\n" % V)
    (tmp_path / "notes" / "zamm-student").mkdir()
    out = tmp_path / "scores.csv"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "score.py"), "--notes", str(tmp_path / "notes"),
                        "--root", str(tmp_path), "--course", "courses/demo_course", "--max-module", "1",
                        "--exclude", "zamm-student", "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    rows = list(csv.DictReader(open(out)))
    assert [x["login"] for x in rows] == ["ada"]
    assert rows[0]["done"] == "2" and rows[0]["total"] == "4" and rows[0]["left_pct"] == "50"
    assert rows[0]["last_save"] == "2026-10-21T10:00:00Z"


def test_score_counts_module_bands_apart(tmp_path):
    """Michel, 2026-12-11: milestone 1 (modules 00–07) and the final project (08–10), counted apart"""
    course = tmp_path / "courses" / "demo_course"
    for m in ("module_00", "module_01", "module_02"):
        (course / m).mkdir(parents=True)
        (course / m / "01_a.md").write_text("# page\n")
    bench = tmp_path / "notes" / "ada"
    bench.mkdir(parents=True)
    (bench / "__progress.txt").write_text(
        "# lc-progress v2\n"
        + "%smodule_00/01_a\t1/1\t0/0\t2026-10-20T10:00:00Z\tb\n" % V
        + "%smodule_01/01_a\t1/1\t1/1\t2026-10-21T10:00:00Z\tb\n" % V
        + "%smodule_02/01_a\t0/1\t0/0\t2026-10-22T10:00:00Z\tb\n" % V)
    out = tmp_path / "scores.csv"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "score.py"), "--notes", str(tmp_path / "notes"),
                        "--root", str(tmp_path), "--course", "courses/demo_course", "--max-module", "2",
                        "--bands", "0-0,1-2", "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    row = list(csv.DictReader(open(out)))[0]
    assert row["done"] == "2" and row["done_00_00"] == "1" and row["done_01_02"] == "1", row


def test_score_counts_the_page_own_proofs_as_the_frame_does(tmp_path):
    """Michel, 2026-12-22 (Skander's 80/120): page 1 of module 09 holds the learner's feature
    proof in a pad, red by design ("red first"). 🏁 Where you are — the Canvas frame Michel grades
    from — counts the page's own proofs only, so the page is ✅; the night's read counted the pad's
    proof too, and eleven learners lost a page. A page proof never run still counts as not green."""
    course = tmp_path / "courses" / "demo_course" / "module_09"
    course.mkdir(parents=True)
    pad = "````markdown\n```gherkin\nFeature: mine\n```\n{: .feature #feature_01 }\n````\n{: .mdpad #feature_pad }\n"
    (course / "01_feature.md").write_text("# red first\n\n" + pad + "\n[proof](#)\n{: .feature #pick_proof }\n")
    (course / "03_run.md").write_text("# run\n\n" + pad + "\n[run](#)\n{: .feature #run_proof }\n")
    P = V + "module_09/"
    records = {
        # page 1: its own proof green, the pad's red → done (the old count said not done)
        "ada": "%s01_feature\t2/2\t1/2\t2026-12-10T10:00:00Z\tb\n" % P
               + "%s01_feature#pick_proof\tf\tbacklog\tgreen\t2026-12-10T09:00:00Z\t2026-12-10T09:01:00Z\t1/1\n" % P
               + "%s01_feature#feature_01\tf\t\tred\t2026-12-10T09:00:00Z\t\t3/0\n" % P,
        # page 3: only the pad's proof ran (green), the page's own never ran → not done (the old count said done)
        "bob": "%s03_run\t1/1\t1/1\t2026-12-10T11:00:00Z\tb\n" % P
               + "%s03_run#feature_01\tf\t\tgreen\t2026-12-10T10:00:00Z\t2026-12-10T10:01:00Z\t1/1\n" % P,
    }
    for who, rec in records.items():
        (tmp_path / "notes" / who).mkdir(parents=True)
        (tmp_path / "notes" / who / "__progress.txt").write_text("# lc-progress v2\n" + rec)
    out = tmp_path / "scores.csv"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "score.py"), "--notes", str(tmp_path / "notes"),
                        "--root", str(tmp_path), "--course", "courses/demo_course", "--max-module", "9",
                        "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    done = {x["login"]: x["done"] for x in csv.DictReader(open(out))}
    assert done == {"ada": "1", "bob": "0"}, done
