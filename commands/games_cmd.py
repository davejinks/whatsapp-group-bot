import json
import random
import threading
from datetime import datetime, timedelta
from difflib import SequenceMatcher
import time
import requests
from sqlalchemy import func
from commands.leaderboard_cmd import MEDALS, TOP_N
from commands.router import command
from commands.trivia_topics import MAIN_TOPICS, TOPICS
from config import GROQ_API_KEY
from models import Member, TriviaQuestion, TriviaSession, XPTransaction
from database import SessionLocal
from utils.helpers import send_whatsapp_message
from commands.trivia_topics import (
    MAIN_TOPICS, TOPICS, BIG_COUNTRIES, COUNTRIES, BIG_CLUBS, CLUBS,
    RECENT_DECADES, DECADES, QUESTION_STYLES,
)

MODEL = "openai/gpt-oss-120b"
ANSWER_SECONDS = 10
GRACE_SECONDS = 5
LETTERS = ["A", "B", "C", "D"]
DIFFICULTIES = ["easy", "medium", "hard"]
DIFFICULTY_WEIGHTS = [30, 50, 20]  # easy, medium, hard
DIFFICULTY_LABELS = {"easy": "🟢 Easy", "medium": "🟡 Medium", "hard": "🔴 Hard"}
TRIVIA_XP = {"easy": 5, "medium": 8, "hard": 12}

MAX_TRIES = 3
SIMILARITY_LIMIT = 0.7   # 1.0 = identical text
RECENT_ANSWERS = 10      # how many past answers can't be reused

# Who has already guessed on each question: {session_id: {member_id, ...}}
guesses = {}

PROMPT = """Write ONE football (soccer) trivia question for casual football fans in Nigeria.

Difficulty: {difficulty}
- easy: something almost every football fan knows (a recent World Cup winner, a famous player's country or club, a famous trophy).
- medium: a keen fan would know it (a famous final, a well-known record, a famous manager's team).
- hard: only a dedicated fan would know it, but it must still be a famous, well-documented fact.

Topic: {topic}
  Angle: {angle} (connect the question to this if it fits the topic naturally; otherwise ignore the angle)
  Style: {style}

Rules:
- Use only well-established facts that will not change: history, records, past tournament results.
- Do NOT ask about the last 3 years, current squads, transfers or league standings.
- Do NOT ask about obscure details: exact attendances or capacities, minor leagues, little-known referees or commentators.
- There must be exactly one clearly correct answer and three believable wrong answers.
- Keep the question under 25 words and each answer under 6 words.
- Do NOT repeat or closely copy any of these recent questions:
{avoid}

Reply with ONLY this JSON and nothing else:
{{"question": "...", "correct": "...", "wrong": ["...", "...", "..."]}}"""


def normalize(text):
    return "".join(ch for ch in text.lower() if ch.isalnum() or ch == " ").strip()


def is_repeat(data, recent):
    new_question = normalize(data["question"])
    new_answer = normalize(data["correct"])

    for index, (old_question, old_answer) in enumerate(recent):
        similarity = SequenceMatcher(None, new_question, normalize(old_question)).ratio()
        if similarity >= SIMILARITY_LIMIT:
            return True
        if index < RECENT_ANSWERS and new_answer == normalize(old_answer):
            return True
    return False

def pick_angle(difficulty):
    if difficulty == "easy":
        pool = BIG_COUNTRIES + BIG_CLUBS + RECENT_DECADES
    else:
        pool = COUNTRIES + CLUBS + DECADES
    return random.choice(pool)

def ask_model(difficulty, avoid):
    topics = MAIN_TOPICS if difficulty == "easy" else TOPICS
    prompt = PROMPT.format(
        difficulty=difficulty,
        topic=random.choice(topics),
        angle=pick_angle(difficulty),
        style=random.choice(QUESTION_STYLES),
        avoid=avoid,
    )

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 1,
        },
        timeout=20,
    )
    response.raise_for_status()

    text = response.json()["choices"][0]["message"]["content"]
    data = json.loads(text[text.find("{"):text.rfind("}") + 1])

    if len(data["wrong"]) != 3:
        raise ValueError("Expected exactly three wrong answers")
    return data


def generate_question(db, difficulty):
    recent = (
        db.query(TriviaQuestion.question, TriviaQuestion.correct_answer)
        .order_by(TriviaQuestion.id.desc())
        .limit(40)
        .all()
    )
    avoid = "\n".join(f"- {row[0]}" for row in recent[:30]) or "- (none yet)"

    for attempt in range(1, MAX_TRIES + 1):
        data = ask_model(difficulty, avoid)
        if not is_repeat(data, recent):
            return data
        print(f"TRIVIA: repeat spotted, retrying ({attempt}/{MAX_TRIES})")

    raise ValueError("Only repeats came back")


def build_options(question):
    options = json.loads(question.wrong_answers) + [question.correct_answer]
    random.Random(question.id).shuffle(options)
    return options


def record_trivia_answer(text, member, db, timestamp=None):
    letter = text.strip().strip(".)!").upper()
    if letter not in LETTERS:
        return

    # Debug prints: remove once answers are recorded reliably
    if timestamp:
        lag = time.time() - timestamp
        print(f"[TRIVIA] {member.name} sent {letter!r} (arrived {lag:.1f}s after it was sent)")
    else:
        print(f"[TRIVIA] {member.name} sent {letter!r}")

    now = datetime.utcnow()
    session = (
        db.query(TriviaSession)
        .filter(
            TriviaSession.group_id == member.group_id,
            TriviaSession.status == "active",
            TriviaSession.expires_at > now,
        )
        .order_by(TriviaSession.started_at.desc())
        .first()
    )
    if not session:
        latest = (
            db.query(TriviaSession)
            .filter(TriviaSession.group_id == member.group_id)
            .order_by(TriviaSession.started_at.desc())
            .first()
        )
        if latest is None:
            print(f"[TRIVIA] no open session for group {member.group_id}")
        else:
            seconds_over = (now - latest.expires_at).total_seconds()
            print(
                f"[TRIVIA] no open session: latest is {latest.status!r}, closed {seconds_over:.1f}s before this answer (negative = still open)")
            return


    already_guessed = guesses.setdefault(session.id, set())
    if member.id in already_guessed:
        print(f"[TRIVIA] {member.name} already answered")
        return
    already_guessed.add(member.id)

    if session.winner_id:
        print(f"[TRIVIA] winner already set, ignoring {member.name}")
        return

    question = db.query(TriviaQuestion).filter(
        TriviaQuestion.id == session.question_id
    ).first()
    options = build_options(question)
    picked = options[LETTERS.index(letter)]
    correct = picked == question.correct_answer
    print(f"[TRIVIA] {member.name} picked {picked!r} | right answer is {question.correct_answer!r} | correct={correct}")

    if correct:
        session.winner_id = member.id
        db.commit()
        print(f"[TRIVIA] winner saved: {member.name}")


def finish_trivia(session_id):
    db = SessionLocal()
    try:
        session = db.query(TriviaSession).filter(
            TriviaSession.id == session_id
        ).first()
        if not session or session.status != "active":
            return

        question = db.query(TriviaQuestion).filter(
            TriviaQuestion.id == session.question_id
        ).first()
        options = build_options(question)
        correct_letter = LETTERS[options.index(question.correct_answer)]
        answer_line = f"{correct_letter}. {question.correct_answer}"

        if session.winner_id:
            winner = db.query(Member).filter(Member.id == session.winner_id).first()
            xp = TRIVIA_XP.get(question.difficulty, 5)
            winner.xp += xp
            db.add(XPTransaction(member_id=winner.id, amount=xp, reason="trivia_win"))
            session.status = "won"
            message = (
                "⏰ Time's up!\n\n"
                f"🎉 {winner.name} was the fastest to get it right!\n\n"
                f"The answer was {answer_line}\n"
                f"+{xp} XP"
            )
        else:
            session.status = "expired"
            message = (
                "⏰ Time's up!\n\n"
                "Nobody got this one. 😅\n\n"
                "The correct answer was:\n"
                f"{answer_line}"
            )

        group_id = session.group_id
        db.commit()
        guesses.pop(session_id, None)
        send_whatsapp_message(group_id, message)
    except Exception as error:
        print(f"TRIVIA FINISH ERROR: {error}")
    finally:
        db.close()


@command("trivia")
def handle_trivia(args, member, db):
    if not GROQ_API_KEY:
        return "Trivia isn't set up yet (missing API key)."

    now = datetime.utcnow()
    open_session = (
        db.query(TriviaSession)
        .filter(
            TriviaSession.group_id == member.group_id,
            TriviaSession.status == "active",
            TriviaSession.expires_at > now,
        )
        .first()
    )
    if open_session:
        return "⏳ A trivia question is still open. Send A, B, C or D to answer!"

    if args and args[0].lower() in DIFFICULTIES:
        difficulty = args[0].lower()
    else:
        difficulty = random.choices(DIFFICULTIES, weights=DIFFICULTY_WEIGHTS)[0]

    try:
        data = generate_question(db, difficulty)
    except Exception as error:
        print(f"TRIVIA ERROR: {error}")
        if "429" in str(error):
            return "⏸️ I've used up today's trivia questions. Try again later!"
        return "😕 I couldn't come up with a question just now. Try /trivia again."

    question = TriviaQuestion(
        category="football",
        difficulty=difficulty,
        question=data["question"],
        correct_answer=data["correct"],
        wrong_answers=json.dumps(data["wrong"]),
    )
    db.add(question)
    db.commit()
    db.refresh(question)

    session = TriviaSession(
        group_id=member.group_id,
        question_id=question.id,
        expires_at=now + timedelta(seconds=ANSWER_SECONDS + GRACE_SECONDS),
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Post the result automatically when time is up
    timer = threading.Timer(
        ANSWER_SECONDS + GRACE_SECONDS + 0.5, finish_trivia, args=[session.id]
    )
    timer.daemon = True
    timer.start()

    lines = [
        "⚽ Football Trivia",
        f"Difficulty: {DIFFICULTY_LABELS[difficulty]} (+{TRIVIA_XP[difficulty]} XP)",
        "",
        question.question,
        "",
    ]
    for letter, option in zip(LETTERS, build_options(question)):
        lines.append(f"{letter}. {option}")
    lines.append("")
    lines.append(f"⏱️ You have {ANSWER_SECONDS} seconds!")
    return "\n".join(lines)


@command("triviaboard")
@command("triviatop")
def handle_triviaboard(args, member, db):
    wins = func.count(XPTransaction.id)
    trivia_xp = func.sum(XPTransaction.amount)

    rows = (
        db.query(Member.id, Member.name, wins, trivia_xp)
        .join(XPTransaction, XPTransaction.member_id == Member.id)
        .filter(
            XPTransaction.reason == "trivia_win",
            Member.group_id == member.group_id,
            Member.is_banned.is_(False),
        )
        .group_by(Member.id, Member.name)
        .order_by(trivia_xp.desc(), wins.desc())
        .all()
    )

    if not rows:
        return "No trivia winners yet. Type /trivia to play!"

    lines = ["🏆 *Trivia Leaderboard*", ""]

    for position, (member_id, name, win_count, xp_total) in enumerate(rows[:TOP_N], start=1):
        prefix = MEDALS.get(position, f"{position}.")
        word = "win" if win_count == 1 else "wins"
        lines.append(f"{prefix} {name} — {xp_total} XP · {win_count} {word}")

    # Show the asker's own position
    my_position = next(
        (i for i, row in enumerate(rows, start=1) if row[0] == member.id), None
    )
    if my_position is None:
        lines.append("")
        lines.append("You haven't won a trivia round yet. Type /trivia to play!")
    elif my_position > TOP_N:
        _, _, my_wins, my_xp = rows[my_position - 1]
        word = "win" if my_wins == 1 else "wins"
        lines.append("")
        lines.append(f"📍 Your rank: #{my_position} — {my_xp} XP · {my_wins} {word}")

    return "\n".join(lines)