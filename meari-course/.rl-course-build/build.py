import common, m1, m1b, m2, m3a, m3b
SUBJECT = "RL in Finance 1 - Foundations"
intro = """Part 1 of a study course on *Foundations of Reinforcement Learning with Applications in Finance*
(Ashwin Rao & Tikhon Jelvis), chapters 1–3 — the PDF is `finance_rl.pdf` in this folder's parent.

Every lesson explains the book's section in plain words with analogies, and most end with a Python
exercise (standard library only) that you implement yourself; the tests check your code against the
book's own numbers. Work through the topics in order — later exercises build on earlier ones."""
modules = [
    ("Chapter 1 - What RL Is and Why It Is Hard", m1b.place(m1.TOPICS)),
    ("Chapter 2 - Programming and Design for RL", m2.TOPICS),
    ("Chapter 3 - Markov Processes", m3a.TOPICS),
    ("Chapter 3 - Markov Reward Processes and Value Functions", m3b.TOPICS),
]
common.write_course(SUBJECT, "rl-in-finance-1-foundations",
                    "RL in Finance 1: Foundations (Ch 1-3)", "intermediate", intro, modules, SUBJECT)
