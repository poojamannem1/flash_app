from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import random, time

app = Flask(__name__)
app.secret_key = "math_flash_secret"

# Difficulty levels (rounds)
LEVELS = [(1, 8), (1, 10), (1, 14), (1, 18), (1, 20)]

@app.route("/")
def index():
    session.clear()
    return render_template("index.html")

@app.route("/start/<int:level>")
def start(level):
    if level >= len(LEVELS):
        return render_template("congrats.html")

    session["level"] = level
    session["score"] = 0
    session["start_time"] = time.time()
    session["questions"] = generate_questions(level)
    session["current"] = 0
    return redirect(url_for("quiz"))

@app.route("/quiz")
def quiz():
    questions = session.get("questions", [])
    if not questions:
        return redirect(url_for("index"))
    return render_template("quiz.html", questions=questions, level=session.get("level", 0))

@app.route("/check_answer_ajax", methods=["POST"])
def check_answer_ajax():
    data = request.get_json()
    current = session.get("current", 0)
    questions = session.get("questions", [])
    if current >= len(questions):
        return jsonify({"done": True})

    q = questions[current]
    ans = data.get("answer")
    try:
        ans = int(ans)
        correct = ans == q["ans"]
    except:
        correct = False

    session["current"] += 1
    if correct:
        session["score"] += 1

    return jsonify({
        "correct": correct,
        "correct_answer": q["ans"],
        "next_question": session["current"] < len(questions)
    })

@app.route("/result")
def result():
    total = len(session.get("questions", []))
    score = session.get("score", 0)
    elapsed = int(time.time() - session.get("start_time", time.time()))
    level = session.get("level", 0)

    # Feedback message
    if score >= 8:
        msg = "🌟 Great job!"
    elif score >= 5:
        msg = "👍 Good effort!"
    else:
        msg = "💪 Keep practicing!"

    # Check if next round exists
    next_round = None
    if level + 1 < len(LEVELS):
        next_round = level + 1

    return render_template(
        "result.html", score=score, total=total, msg=msg,
        level=level, elapsed=elapsed, next_round=next_round
    )


def generate_questions(level):
    low, high = LEVELS[level]
    questions = []
    ops = ["+", "-", "*", "/"]  # division instead of %

    for _ in range(10):
        op = random.choice(ops)
        a = random.randint(low, high)
        b = random.randint(low, high)

        if op == "/":
            # Ensure exact integer division
            b = random.randint(1, high)  # avoid zero
            a = b * random.randint(low, high)  # makes a divisible by b
            ans = a // b
        elif op == "-":
            if a < b:
                a, b = b, a
            ans = a - b
        else:
            ans = eval(f"{a}{op}{b}")

        ans = int(ans)  # ensure integer for all
        questions.append({"a": a, "b": b, "op": op, "ans": ans})

    return questions


if __name__ == "__main__":
    app.run(debug=True)
