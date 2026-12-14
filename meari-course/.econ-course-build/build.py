"""Upgrade both economics courses in place: a 'Going deeper' section per
lesson plus checked Practice and Module Quiz topics. Safe to re-run:
    python3 build.py            # both courses
    python3 build.py intro      # or: intermediate
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", ".rl-course-build"))
import common  # noqa: E402


def intro():
    import intro_extras as e, intro_practice as p
    name = "Introduction to Economics"
    return common.upgrade_course(name, name, e.EXTRAS, p.PRACTICE, p.QUIZ,
        before={5: "News Literacy Checkpoint — Central Banks, Inflation & Recessions"})


def intermediate():
    import inter_extras as e, inter_practice as p
    name = "Economics (Intermediate)"
    return common.upgrade_course(name, name, e.EXTRAS, p.PRACTICE, p.QUIZ)


if __name__ == "__main__":
    which = sys.argv[1:] or ["intro", "intermediate"]
    bad = sum({"intro": intro, "intermediate": intermediate}[w]() for w in which)
    sys.exit(1 if bad else 0)
