"""DSA Learning Platform - Stage 1: project skeleton, database, and all page routes."""
import json
import sqlite3
from datetime import date, timedelta
from pathlib import Path
import os
import shutil

from flask import Flask, abort, g, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent

SOURCE_DATABASE = BASE_DIR / "database.db"

if os.environ.get("VERCEL"):
    DATABASE = Path("/tmp/dsa_forest.db")
else:
    DATABASE = SOURCE_DATABASE
USER_ID = 1  # single local learner until accounts are added

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-before-deploying"

TOPICS = [
    "Arrays", "Strings", "Linked Lists", "Stacks", "Queues", "Hashing", "Two Pointers",
    "Sliding Window", "Binary Search", "Recursion", "Trees", "Graphs",
    "Dynamic Programming", "Sorting",
]
LEVELS = ["Beginner", "Intermediate", "Advanced"]

ROADMAP = [
    {"level": "Beginner", "summary": "Learn to read problems and handle basic data structures.",
     "topics": [
         ("Arrays", "Indexing, iteration, and in-place updates."),
         ("Strings", "Character handling, slicing, and comparison."),
         ("Hashing", "Dictionaries and sets for fast lookups."),
         ("Sorting", "Built-in sorting and the idea behind classic algorithms."),
     ]},
    {"level": "Intermediate", "summary": "Combine data structures with standard techniques.",
     "topics": [
         ("Linked Lists", "Pointer manipulation and reversal."),
         ("Stacks", "Last-in-first-out problems such as matching brackets."),
         ("Queues", "First-in-first-out processing and BFS foundations."),
         ("Two Pointers", "Scan from both ends or at different speeds."),
         ("Sliding Window", "Maintain a moving range over a sequence."),
         ("Binary Search", "Halve the search space on sorted or monotonic data."),
     ]},
    {"level": "Advanced", "summary": "Break big problems into smaller ones and explore structures.",
     "topics": [
         ("Recursion", "Base cases, recursive calls, and call stacks."),
         ("Trees", "Traversals and recursive tree problems."),
         ("Graphs", "BFS, DFS, and connectivity."),
         ("Dynamic Programming", "Overlapping subproblems and memoization."),
     ]},
]

PATTERNS = [
    ("Two Pointers", "Move two indexes through the data, usually from opposite ends.",
     "Sorted arrays, palindromes, pair sums.", "Valid Palindrome"),
    ("Sliding Window", "Keep a window over a sequence and update it as it moves.",
     "Longest or shortest subarray or substring with a condition.", "Maximum Subarray"),
    ("Prefix Sum", "Precompute running totals so any range sum takes constant time.",
     "Repeated range-sum queries, subarray sums equal to k.", "Range Sum Query"),
    ("Hashing", "Store seen values in a dictionary or set for constant-time lookups.",
     "Counting, duplicates, complements.", "Two Sum"),
    ("Binary Search", "Cut the search space in half each step.",
     "Sorted data or any yes/no condition that flips once.", "Binary Search"),
    ("Fast and Slow Pointers", "Two pointers moving at different speeds.",
     "Cycle detection, middle of a linked list.", "Linked List Cycle"),
    ("Matrix Traversal", "Walk a grid with direction arrays and bounds checks.",
     "Islands, flood fill, shortest path on grids.", "Number of Islands"),
    ("Backtracking", "Build a solution step by step and undo choices that fail.",
     "Permutations, subsets, combinations.", "Subsets"),
    ("Greedy", "Take the locally best choice at each step.",
     "Intervals, scheduling, jump problems.", "Jump Game"),
    ("Dynamic Programming", "Store answers to subproblems to avoid recomputing them.",
     "Counting ways, optimal values, overlapping subproblems.", "Climbing Stairs"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS problems (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL UNIQUE,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK (difficulty IN ('Beginner','Intermediate','Advanced')),
    description TEXT NOT NULL,
    examples TEXT NOT NULL,        -- JSON list of {input, output, explanation}
    constraints TEXT NOT NULL,     -- JSON list of strings
    hints TEXT NOT NULL,           -- JSON list of strings
    function_name TEXT NOT NULL,
    starter_code TEXT NOT NULL,
    solution TEXT NOT NULL,
    test_cases TEXT NOT NULL       -- JSON list of {args, expected}
);
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    problem_id INTEGER NOT NULL REFERENCES problems(id),
    code TEXT NOT NULL,
    passed INTEGER NOT NULL DEFAULT 0,
    tests_passed INTEGER NOT NULL DEFAULT 0,
    tests_total INTEGER NOT NULL DEFAULT 0,
    submitted_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS bookmarks (
    user_id INTEGER NOT NULL REFERENCES users(id),
    problem_id INTEGER NOT NULL REFERENCES problems(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, problem_id)
);
CREATE TABLE IF NOT EXISTS progress (
    user_id INTEGER NOT NULL REFERENCES users(id),
    problem_id INTEGER NOT NULL REFERENCES problems(id),
    solved_on TEXT NOT NULL,       -- YYYY-MM-DD, used for streaks
    PRIMARY KEY (user_id, problem_id)
);
"""


def P(title, topic, difficulty, description, examples, constraints, hints, fn, starter, solution, tests):
    return dict(title=title, topic=topic, difficulty=difficulty, description=description,
                examples=examples, constraints=constraints, hints=hints, function_name=fn,
                starter_code=starter, solution=solution, test_cases=tests)


SEED_PROBLEMS = [
    P("Two Sum", "Hashing", "Beginner",
      "Given a list of integers `nums` and an integer `target`, return the indices of the two numbers that add up to `target`. Each input has exactly one solution, and you may not use the same element twice.",
      [{"input": "nums = [2,7,11,15], target = 9", "output": "[0, 1]", "explanation": "nums[0] + nums[1] == 9."}],
      ["2 <= len(nums) <= 10^4", "-10^9 <= nums[i] <= 10^9", "Exactly one valid answer exists."],
      ["A brute force check of every pair works but is slow.", "For each number, what value would complete the sum?", "Store numbers you have seen in a dictionary."],
      "two_sum", "def two_sum(nums, target):\n    # write your solution here\n    pass\n",
      "def two_sum(nums, target):\n    seen = {}\n    for i, n in enumerate(nums):\n        if target - n in seen:\n            return [seen[target - n], i]\n        seen[n] = i\n",
      [{"args": [[2, 7, 11, 15], 9], "expected": [0, 1]}, {"args": [[3, 2, 4], 6], "expected": [1, 2]}, {"args": [[3, 3], 6], "expected": [0, 1]}]),
    P("Valid Palindrome", "Two Pointers", "Beginner",
      "Given a string `s`, return True if it reads the same forwards and backwards after removing non-alphanumeric characters and ignoring case.",
      [{"input": "s = \"A man, a plan, a canal: Panama\"", "output": "True", "explanation": "It becomes \"amanaplanacanalpanama\"."},
       {"input": "s = \"race a car\"", "output": "False", "explanation": "It becomes \"raceacar\", which is not a palindrome."}],
      ["1 <= len(s) <= 2 * 10^5", "s contains printable ASCII characters."],
      ["Place one pointer at each end.", "Skip characters that are not letters or digits.", "Compare lowercase versions."],
      "is_palindrome", "def is_palindrome(s):\n    # write your solution here\n    pass\n",
      "def is_palindrome(s):\n    i, j = 0, len(s) - 1\n    while i < j:\n        while i < j and not s[i].isalnum():\n            i += 1\n        while i < j and not s[j].isalnum():\n            j -= 1\n        if s[i].lower() != s[j].lower():\n            return False\n        i += 1\n        j -= 1\n    return True\n",
      [{"args": ["A man, a plan, a canal: Panama"], "expected": True}, {"args": ["race a car"], "expected": False}, {"args": [" "], "expected": True}]),
    P("Maximum Subarray", "Arrays", "Intermediate",
      "Given an integer list `nums`, find the contiguous subarray with the largest sum and return that sum.",
      [{"input": "nums = [-2,1,-3,4,-1,2,1,-5,4]", "output": "6", "explanation": "The subarray [4,-1,2,1] has the largest sum."}],
      ["1 <= len(nums) <= 10^5", "-10^4 <= nums[i] <= 10^4"],
      ["Track the best sum of a subarray ending at the current index.", "If the running sum goes negative, restart from the current number."],
      "max_subarray", "def max_subarray(nums):\n    # write your solution here\n    pass\n",
      "def max_subarray(nums):\n    best = current = nums[0]\n    for n in nums[1:]:\n        current = max(n, current + n)\n        best = max(best, current)\n    return best\n",
      [{"args": [[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "expected": 6}, {"args": [[1]], "expected": 1}, {"args": [[5, 4, -1, 7, 8]], "expected": 23}]),
    P("Valid Parentheses", "Stacks", "Beginner",
      "Given a string containing only the characters `()[]{}`, return True if every opening bracket is closed by the same type of bracket in the correct order.",
      [{"input": "s = \"()[]{}\"", "output": "True", "explanation": "Every bracket is matched."},
       {"input": "s = \"(]\"", "output": "False", "explanation": "The types do not match."}],
      ["1 <= len(s) <= 10^4", "s contains only ()[]{}."],
      ["The most recent opening bracket must close first.", "Push openers on a stack and pop when you see a closer."],
      "is_valid", "def is_valid(s):\n    # write your solution here\n    pass\n",
      "def is_valid(s):\n    pairs = {')': '(', ']': '[', '}': '{'}\n    stack = []\n    for ch in s:\n        if ch in pairs:\n            if not stack or stack.pop() != pairs[ch]:\n                return False\n        else:\n            stack.append(ch)\n    return not stack\n",
      [{"args": ["()[]{}"], "expected": True}, {"args": ["(]"], "expected": False}, {"args": ["([)]"], "expected": False}, {"args": ["{[]}"], "expected": True}]),
    P("Binary Search", "Binary Search", "Beginner",
      "Given a sorted list `nums` of distinct integers and an integer `target`, return the index of `target`, or -1 if it is not in the list. Your solution must run in O(log n) time.",
      [{"input": "nums = [-1,0,3,5,9,12], target = 9", "output": "4", "explanation": "9 is at index 4."},
       {"input": "nums = [-1,0,3,5,9,12], target = 2", "output": "-1", "explanation": "2 is not in the list."}],
      ["1 <= len(nums) <= 10^4", "nums is sorted in ascending order."],
      ["Keep two bounds, low and high.", "Check the middle element and discard half of the range."],
      "search", "def search(nums, target):\n    # write your solution here\n    pass\n",
      "def search(nums, target):\n    low, high = 0, len(nums) - 1\n    while low <= high:\n        mid = (low + high) // 2\n        if nums[mid] == target:\n            return mid\n        if nums[mid] < target:\n            low = mid + 1\n        else:\n            high = mid - 1\n    return -1\n",
      [{"args": [[-1, 0, 3, 5, 9, 12], 9], "expected": 4}, {"args": [[-1, 0, 3, 5, 9, 12], 2], "expected": -1}, {"args": [[5], 5], "expected": 0}]),
    P("Climbing Stairs", "Dynamic Programming", "Intermediate",
      "You climb a staircase with `n` steps. Each move is 1 or 2 steps. Return the number of distinct ways to reach the top.",
      [{"input": "n = 3", "output": "3", "explanation": "1+1+1, 1+2, and 2+1."}],
      ["1 <= n <= 45"],
      ["The ways to reach step n come from step n-1 and step n-2.", "You only need the last two values."],
      "climb_stairs", "def climb_stairs(n):\n    # write your solution here\n    pass\n",
      "def climb_stairs(n):\n    a, b = 1, 1\n    for _ in range(n - 1):\n        a, b = b, a + b\n    return b\n",
      [{"args": [2], "expected": 2}, {"args": [3], "expected": 3}, {"args": [10], "expected": 89}]),
]


# ---------- database helpers ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():

    # Copy the original database to temporary storage on Vercel
    if os.environ.get("VERCEL") and not DATABASE.exists():
        if SOURCE_DATABASE.exists():
            shutil.copyfile(SOURCE_DATABASE, DATABASE)

    db = sqlite3.connect(DATABASE)

    db.executescript(SCHEMA)

    db.execute(
        "INSERT OR IGNORE INTO users (id, username) VALUES (?, ?)",
        (USER_ID, "Learner")
    )

    if db.execute("SELECT COUNT(*) FROM problems").fetchone()[0] == 0:
        for p in SEED_PROBLEMS:
            db.execute(
                "INSERT INTO problems (title, topic, difficulty, description, examples, constraints, hints, function_name, starter_code, solution, test_cases) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    p["title"], p["topic"], p["difficulty"],
                    p["description"], json.dumps(p["examples"]),
                    json.dumps(p["constraints"]),
                    json.dumps(p["hints"]),
                    p["function_name"], p["starter_code"],
                    p["solution"], json.dumps(p["test_cases"])
                )
            )

    db.commit()
    db.close()
if os.environ.get("VERCEL"):
    init_db()


def solved_ids():
    rows = get_db().execute("SELECT problem_id FROM progress WHERE user_id = ?", (USER_ID,)).fetchall()
    return {r["problem_id"] for r in rows}


def bookmarked_ids():
    rows = get_db().execute("SELECT problem_id FROM bookmarks WHERE user_id = ?", (USER_ID,)).fetchall()
    return {r["problem_id"] for r in rows}


def streak_days():
    rows = get_db().execute("SELECT DISTINCT solved_on FROM progress WHERE user_id = ?", (USER_ID,)).fetchall()
    days = {r["solved_on"] for r in rows}
    day = date.today()
    if day.isoformat() not in days:
        day -= timedelta(days=1)  # a streak stays alive until the end of the next day
    count = 0
    while day.isoformat() in days:
        count += 1
        day -= timedelta(days=1)
    return count


def pct(part, whole):
    return round(100 * part / whole) if whole else 0


def build_stats():
    db = get_db()
    solved = solved_ids()
    by_level = {lvl: {"solved": 0, "total": 0} for lvl in LEVELS}
    by_topic = {t: {"solved": 0, "total": 0} for t in TOPICS}
    for p in db.execute("SELECT id, topic, difficulty FROM problems"):
        for bucket in (by_level[p["difficulty"]], by_topic.setdefault(p["topic"], {"solved": 0, "total": 0})):
            bucket["total"] += 1
            bucket["solved"] += p["id"] in solved
    for bucket in list(by_level.values()) + list(by_topic.values()):
        bucket["percent"] = pct(bucket["solved"], bucket["total"])
    total = sum(b["total"] for b in by_level.values())
    return {"solved": len(solved), "total": total, "percent": pct(len(solved), total),
            "streak": streak_days(), "by_level": by_level, "by_topic": by_topic,
            "bookmarks": len(bookmarked_ids())}


def daily_challenge():
    rows = get_db().execute("SELECT * FROM problems ORDER BY id").fetchall()
    return rows[date.today().toordinal() % len(rows)] if rows else None


def parse_problem(row):
    p = dict(row)
    for key in ("examples", "constraints", "hints", "test_cases"):
        p[key] = json.loads(p[key])
    return p


# ---------- routes ----------
@app.route("/")
def index():
    return render_template("index.html", stats=build_stats(), challenge=daily_challenge(), topics=TOPICS)


@app.route("/dashboard")
def dashboard():
    recent = get_db().execute(
        "SELECT p.id, p.title, p.topic, p.difficulty, g.solved_on FROM progress g "
        "JOIN problems p ON p.id = g.problem_id WHERE g.user_id = ? "
        "ORDER BY g.solved_on DESC, p.id DESC LIMIT 5", (USER_ID,)).fetchall()
    return render_template("dashboard.html", stats=build_stats(), challenge=daily_challenge(), recent=recent)


@app.route("/problems")
def problems():
    topic = request.args.get("topic", "")
    difficulty = request.args.get("difficulty", "")
    query = request.args.get("q", "").strip()
    sql, args = "SELECT id, title, topic, difficulty FROM problems WHERE 1=1", []
    if topic in TOPICS:
        sql += " AND topic = ?"; args.append(topic)
    if difficulty in LEVELS:
        sql += " AND difficulty = ?"; args.append(difficulty)
    if query:
        sql += " AND title LIKE ?"; args.append(f"%{query}%")
    rows = get_db().execute(sql + " ORDER BY id", args).fetchall()
    return render_template("problems.html", problems=rows, topics=TOPICS, levels=LEVELS,
                           selected={"topic": topic, "difficulty": difficulty, "q": query},
                           solved=solved_ids(), bookmarked=bookmarked_ids())


@app.route("/problems/<int:problem_id>")
def problem_detail(problem_id):
    row = get_db().execute("SELECT * FROM problems WHERE id = ?", (problem_id,)).fetchone()
    if row is None:
        abort(404)
    return render_template("problem_detail.html", problem=parse_problem(row),
                           is_solved=problem_id in solved_ids(), is_bookmarked=problem_id in bookmarked_ids())


@app.route("/roadmap")
def roadmap():
    return render_template("roadmap.html", roadmap=ROADMAP, stats=build_stats())


@app.route("/patterns")
def patterns():
    return render_template("patterns.html", patterns=PATTERNS)


@app.route("/progress")
def progress():
    return jsonify(build_stats())


@app.route("/bookmarks")
def bookmarks():
    rows = get_db().execute(
        "SELECT p.id, p.title, p.topic, p.difficulty FROM bookmarks b JOIN problems p ON p.id = b.problem_id "
        "WHERE b.user_id = ? ORDER BY b.created_at DESC", (USER_ID,)).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/bookmarks/<int:problem_id>", methods=["POST"])
def toggle_bookmark(problem_id):
    db = get_db()
    if db.execute("SELECT 1 FROM problems WHERE id = ?", (problem_id,)).fetchone() is None:
        abort(404)
    exists = db.execute("SELECT 1 FROM bookmarks WHERE user_id = ? AND problem_id = ?",
                        (USER_ID, problem_id)).fetchone()
    if exists:
        db.execute("DELETE FROM bookmarks WHERE user_id = ? AND problem_id = ?", (USER_ID, problem_id))
    else:
        db.execute("INSERT INTO bookmarks (user_id, problem_id) VALUES (?, ?)", (USER_ID, problem_id))
    db.commit()
    return jsonify({"bookmarked": not exists})


@app.errorhandler(404)
def not_found(_e):
    return render_template("base.html", not_found=True), 404




if __name__ == "__main__":
    init_db()
    app.run(debug=True)
