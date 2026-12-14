"""Upgrade 'Introduction to Stocks and Stock Trading' in place: a 'Going
deeper' section per lesson (extras.py) plus checked Practice and Module Quiz
topics (practice.py). Re-run with:  python3 build.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".rl-course-build"))
import common                           # noqa: E402
from extras import EXTRAS               # noqa: E402
from practice import PRACTICE, QUIZ     # noqa: E402

NAME = "Introduction to Stocks and Stock Trading"

if __name__ == "__main__":
    sys.exit(1 if common.upgrade_course(NAME, NAME, EXTRAS, PRACTICE, QUIZ) else 0)
