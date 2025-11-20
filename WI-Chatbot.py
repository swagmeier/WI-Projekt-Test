import streamlit as st
import json
import os
import random
import time

# --------------------------
# Benutzer (Demo)
# --------------------------
USERS = {
    "eric": "passwort123",
    "anna": "geheim",
    "christian": "test123",
    "jakob": "start456",
    "melanie": "optik123",
}

# --------------------------
# Einfache Optiker-Fragen
# --------------------------
QUESTIONS = [
    "Was verkaufen wir?",
    "Wie heißt unser Geschäft?",
    "Was messen wir bei Kunden?",
    "Was reparieren wir?",
    "Was passen wir an?",
    "Was tragen Kunden im Auge?",
    "Womit verbessern wir die Sicht?",
    "Was braucht jeder Kunde zuerst?",
    "Wie nennt man die Gläser in Brillen?",
    "Was bieten wir als kostenlosen Service an?",
]

CORRECT_ANSWERS = [
    "Brillen",
    "Optik Meyer",
    "Sehstärke",
    "Brillen",
    "Fassung",
    "Kontaktlinsen",
    "Gläser",
    "Messung",
    "Korrektionsgläser",
    "Reinigung",
]

# Zufällige Feedback-Texte
GOOD_FEEDBACK_TEXTS = [
    "Das war korrekt, weiter so! 💪",
    "Super, genau richtig! 😄",
    "Top, das hast du dir gemerkt! 👌",
    "Perfekt beantwortet! 🎯",
]

BAD_FEEDBACK_TEXTS = [
    "Nicht ganz richtig, aber kein Problem – nächste Frage! 🙂",
    "Fast, schau dir die richtige Antwort nochmal an. 👀",
    "Das war noch nicht ganz korrekt, wir üben weiter. 💡",
    "Kein Stress, beim nächsten Mal klappt’s besser! 👍",
]

PROGRESS_FILE = "progress.json"


# --------------------------
# Fortschritt laden / speichern
# Struktur pro User (neu):
# { "question_index": int, "score": int }
# --------------------------
def load_progress():
    if not os.path.exists(PROGRESS_FILE):
        return {}
    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            return {}
    except Exception:
        return {}


def save_progress(username: str, question_index: int, score: int):
    data = load_progress()
    data[username] = {
        "question_index": question_index,
        "score": score,
    }
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def reset_user_progress(username: str):
    """Setzt den Fortschritt des aktuellen Users komplett auf Null."""
    data = load_progress()
    data[username] = {
        "question_index": 0,
        "score": 0,
    }
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    st.session_state.question_index = 0
    st.session_state.score = 0
    st.session_state.messages = []
    st.session_state.last_feedback = "neutral"
    st.session_state.last_feedback_text = "Wir starten von vorn. 👋"


# --------------------------
# Session-State
# --------------------------
def init_session_state():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "question_index" not in st.session_state:
        st.session_state.question_index = 0
    if "score" not in st.session_state:
        st.session_state.score = 0
    # Avatar-Stimmung: "neutral", "good", "bad"
    if "last_feedback" not in st.session_state:
        st.session_state.last_feedback = "neutral"
    if "last_feedback_text" not in st.session_state:
        st.session_state.last_feedback_text = "Ich bin bereit! Lass uns starten. 👋"


# --------------------------
# Login-View
# --------------------------
def login_view():
    st.title("Optik Meyer Lernsystem")
    st.subheader("Login")

    with st.form("login_form"):
        username = st.text_input("Benutzername")
        password = st.text_input("Passwort", type="password")
        submit = st.form_submit_button("Einloggen")

    if submit:
        if username in USERS and USERS[username] == password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.messages = []

            # Fortschritt laden
            progress = load_progress()
            user_progress = progress.get(username, {})

            # Mehrere mögliche alte Formate abfangen
            if isinstance(user_progress, int):
                # ganz alte Version: nur Frage-Index gespeichert
                st.session_state.question_index = user_progress
                st.session_state.score = min(user_progress, len(QUESTIONS))
            elif isinstance(user_progress, dict):
                st.session_state.question_index = user_progress.get("question_index", 0)
                st.session_state.score = user_progress.get("score", 0)
            else:
                st.session_state.question_index = 0
                st.session_state.score = 0

            # Avatar zurücksetzen
            st.session_state.last_feedback = "neutral"
            st.session_state.last_feedback_text = "Ich bin bereit! Lass uns starten. 👋"

            st.success(f"Willkommen, {username}! 👋")
            st.rerun()
        else:
            st.error("Falscher Benutzername oder Passwort.")


# --------------------------
# Avatar in der Sidebar (mit Bild + Tippeffekt)
# --------------------------
def render_avatar():
    mood = st.session_state.last_feedback

    if mood == "good":
        img_path = "avatar_good.gif"  # z.B. jubelnde Figur
        title = "Gut gemacht!"
    elif mood == "bad":
        img_path = "avatar_bad.gif"  # z.B. nachdenkliche Figur
        title = "Nicht ganz richtig"
    else:
        img_path = "avatar_neutral.png"  # neutrale Figur mit Brille
        title = "Ich bin bereit!"

    full_text = st.session_state.last_feedback_text

    # Bild anzeigen (falls vorhanden)
    if os.path.exists(img_path):
        st.image(img_path, width=160)
    else:
        # Fallback: Emoji, falls Bild noch nicht vorhanden ist
        if mood == "good":
            st.markdown("😄")
        elif mood == "bad":
            st.markdown("😕")
        else:
            st.markdown("🤖")

    st.markdown(f"**{title}**")

    # Tippeffekt für den Text
    placeholder = st.empty()
    displayed = ""

    for ch in full_text:
        displayed += ch
        placeholder.markdown(displayed)
        time.sleep(0.015)  # ggf. schneller/langsamer machen


# --------------------------
# Bot-Logik
# --------------------------
def chatbot_response(user_input: str) -> str:
    idx = st.session_state.question_index

    if idx >= len(CORRECT_ANSWERS):
        st.session_state.last_feedback = "good"
        st.session_state.last_feedback_text = "Du bist schon fertig, super! 🎉"
        return "Du hast bereits alle Fragen beantwortet. 🎉"

    correct = CORRECT_ANSWERS[idx]
    user_clean = user_input.strip().lower()
    correct_clean = correct.lower()

    # Bewertung + dynamische Sprüche + Score
    if user_clean == correct_clean:
        reaction = "✔️ Richtig!"
        st.session_state.last_feedback = "good"
        st.session_state.last_feedback_text = random.choice(GOOD_FEEDBACK_TEXTS)
        st.session_state.score += 1
    else:
        reaction = f"❌ Nicht ganz. Richtige Antwort: **{correct}**"
        st.session_state.last_feedback = "bad"
        st.session_state.last_feedback_text = random.choice(BAD_FEEDBACK_TEXTS)

    # aktuellen Stand speichern (vor evtl. Fragewechsel)
    save_progress(
        st.session_state.username,
        st.session_state.question_index,
        st.session_state.score,
    )

    response = reaction

    # Nächste Frage vorbereiten
    if idx < len(QUESTIONS) - 1:
        st.session_state.question_index += 1
        save_progress(
            st.session_state.username,
            st.session_state.question_index,
            st.session_state.score,
        )
        response += "\n\nWeiter geht’s!"
    else:
        gesamt = len(QUESTIONS)
        richtig = st.session_state.score
        prozent = int(richtig / gesamt * 100)
        save_progress(
            st.session_state.username,
            st.session_state.question_index,
            st.session_state.score,
        )
        response += (
            f"\n\n🎉 Du hast alle Fragen beantwortet!"
            f"\n\n**Score:** {richtig} von {gesamt} richtig ({prozent} %)"
        )

    return response


# --------------------------
# Chat-View
# --------------------------
def chat_view():
    st.title("👓 Optiker Lernchatbot")
    st.caption(f"Eingeloggt als **{st.session_state.username}**")
    st.caption(f"Punkte: **{st.session_state.score} / {len(QUESTIONS)}**")

    # Avatar + optionaler Reset in der Sidebar
    with st.sidebar:
        st.markdown("### Dein Lern-Buddy")
        render_avatar()

    # Zwei Buttons: Logout & Neu starten
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚪 Logout"):
            save_progress(
                st.session_state.username,
                st.session_state.question_index,
                st.session_state.score,
            )
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.messages = []
            st.session_state.question_index = 0
            st.session_state.score = 0
            st.session_state.last_feedback = "neutral"
            st.session_state.last_feedback_text = "Ich bin bereit! Lass uns starten. 👋"
            st.rerun()

    with col2:
        if st.button("🔄 Neu von vorne"):
            reset_user_progress(st.session_state.username)
            st.success(
                "Dein Training wurde zurückgesetzt. Wir starten wieder bei Frage 1."
            )
            st.rerun()

    st.divider()

    # Startnachrichten und aktuelle Frage
    if len(st.session_state.messages) == 0:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "Willkommen zum Optiker-Lernchatbot! 🌟 Beantworte jede Frage mit **einem Wort**.",
            }
        )

        idx = st.session_state.question_index
        st.session_state.messages.append(
            {"role": "assistant", "content": QUESTIONS[idx]}
        )

    # Chatverlauf anzeigen
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Nutzer-Eingabe
    user_input = st.chat_input("Deine Antwort...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        bot_reply = chatbot_response(user_input)
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})

        if st.session_state.question_index < len(QUESTIONS):
            next_q = QUESTIONS[st.session_state.question_index]
            st.session_state.messages.append({"role": "assistant", "content": next_q})

        st.rerun()


# --------------------------
# Main
# --------------------------
def main():
    st.set_page_config(
        page_title="Optiker Lernchatbot", page_icon="👓", layout="centered"
    )

    init_session_state()

    if not st.session_state.logged_in:
        login_view()
    else:
        chat_view()


if __name__ == "__main__":
    main()
