import streamlit as st
from datetime import datetime
from pathlib import Path
from decimal import Decimal, InvalidOperation
from owlready2 import get_ontology

st.set_page_config(
    page_title="PercentWise | Learn percentages",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------- CUSTOM DESIGN -------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
      radial-gradient(circle at 8% 3%, rgba(92,190,170,.13), transparent 26%),
      radial-gradient(circle at 95% 8%, rgba(255,190,105,.13), transparent 24%),
      #f6f8fc;
    color: #17243a;
}
[data-testid="stHeader"] {
    background: rgba(246,248,252,.88);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #172b4d 0%, #213d63 100%);
}
[data-testid="stSidebar"] * {
    color: #f5f8ff !important;
}
[data-testid="stSidebar"] [data-testid="stMetricValue"] {
    color: white !important;
}
[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
    color: #cbd8ee !important;
}
.hero {
    padding: 1.6rem 1.8rem;
    border-radius: 24px;
    color: white;
    background: linear-gradient(115deg, #1c8c83, #2466a5 58%, #6557b8);
    box-shadow: 0 12px 30px rgba(35,82,130,.18);
    margin-bottom: 1.3rem;
}
.hero h1 {
    color: white;
    font-size: 2.25rem;
    margin: 0 0 .35rem 0;
}
.hero p {
    color: #e8f5ff;
    margin: 0;
    font-size: 1.03rem;
}
.eyebrow {
    color: #d5fff4;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .12em;
    font-size: .72rem;
    margin-bottom: .55rem;
}
.section-kicker {
    color: #21877e;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: .1em;
    font-size: .72rem;
    margin-bottom: .25rem;
}
.question-card {
    background: white;
    border: 1px solid #e6ebf3;
    border-radius: 20px;
    padding: 1.35rem 1.5rem;
    box-shadow: 0 7px 22px rgba(27,50,82,.06);
    margin-bottom: 1rem;
}
.topic-chip {
    display: inline-block;
    padding: .35rem .75rem;
    border-radius: 999px;
    background: #e6f6f2;
    color: #16786e;
    font-weight: 700;
    font-size: .78rem;
    margin-bottom: .65rem;
}
.small-muted {
    color: #718096;
    font-size: .88rem;
}
.feature-card {
    background: white;
    border: 1px solid #e6ebf3;
    border-radius: 17px;
    padding: 1rem 1.1rem;
    min-height: 112px;
    box-shadow: 0 5px 16px rgba(27,50,82,.045);
}
.feature-card .icon {
    font-size: 1.45rem;
}
.feature-card h4 {
    margin: .25rem 0;
    color: #20324e;
    font-size: 1rem;
}
.feature-card p {
    margin: 0;
    color: #718096;
    font-size: .83rem;
}
div.stButton > button,
div.stFormSubmitButton > button {
    border-radius: 11px;
    font-weight: 700;
    min-height: 2.7rem;
}
div.stButton > button[kind="primary"],
div.stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(90deg, #168f83, #2879b8);
    border: 0;
    color: white;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e6ebf3;
    border-radius: 15px;
    padding: .8rem 1rem;
}
[data-testid="stProgressBar"] > div > div {
    background: #1c9b8d;
}
.footer-note {
    text-align: center;
    color: #8290a4;
    font-size: .78rem;
    padding: 1.2rem 0 .5rem 0;
}
</style>
""", unsafe_allow_html=True)


# ------------------------- ONTOLOGY CONNECTION -------------------------

ROOT = Path(__file__).resolve().parent

OWL_CANDIDATES = [
    ROOT / "ontology" / "percentage_its.owl",
    ROOT / "percentage_its.owl",
]


def friendly_topic_name(entity):
    raw = str(entity.label.first()) if getattr(entity, "label", None) else entity.name
    raw = raw.replace("Topic_", "").replace("_", " ")

    known = {
        "PercentageOfNumber": "Percentage of a number",
        "Discount": "Discounts",
        "PercentageIncrease": "Percentage increase",
        "PercentageDecrease": "Percentage decrease",
        "DecimalToPercentage": "Decimal to percentage",
        "FractionToPercentage": "Fraction to percentage",
    }

    return known.get(entity.name.replace("Topic_", ""), raw)


@st.cache_resource
def load_knowledge():

    owl_path = next(
        (path for path in OWL_CANDIDATES if path.exists()),
        None
    )

    if owl_path is None:
        expected = " or ".join(str(p) for p in OWL_CANDIDATES)
        raise FileNotFoundError(
            "Could not find percentage_its.owl. "
            "Put it beside app.py or inside an ontology folder. "
            f"Checked: {expected}"
        )

    onto = get_ontology(owl_path.as_uri()).load()

    topics = {}

    for concept in onto.PercentageConcept.instances():
        label = friendly_topic_name(concept)
        topics[label] = concept

    questions = []

    for q in onto.Question.instances():

        topic_objs = list(q.hasTopic)

        if not topic_objs:
            continue

        topic = topic_objs[0]
        topic_label = friendly_topic_name(topic)

        hints = list(q.hasHint)
        explanations = list(q.hasExplanation)
        levels = list(q.hasDifficulty)

        questions.append({
            "code": q.questionCode.first() if q.questionCode else q.name,
            "topic": topic_label,
            "topic_entity": topic,
            "text": q.questionText.first() if q.questionText else "Question text unavailable.",
            "answer": float(q.correctAnswer.first()),
            "hint": (
                hints[0].hintText.first()
                if hints and hints[0].hintText
                else "Break the calculation into one small step at a time."
            ),
            "worked": (
                explanations[0].explanationText.first()
                if explanations and explanations[0].explanationText
                else "Review the calculation and try a similar question."
            ),
            "difficulty": (
                levels[0].label.first()
                if levels and levels[0].label
                else "Beginner"
            ),
            "entity": q,
        })

    available = {q["topic"] for q in questions}

    topics = {
        label: entity
        for label, entity in topics.items()
        if label in available
    }

    return onto, topics, questions, owl_path


try:
    ontology, TOPICS, QUESTIONS, OWL_PATH = load_knowledge()

except Exception as exc:

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">Your friendly percentage tutor</div>
        <h1>📘 PercentWise</h1>
        <p>Build confidence with percentages, one step at a time.</p>
    </div>
    """, unsafe_allow_html=True)

    st.error("PercentWise could not load its OWL knowledge base.")

    st.warning(
        "Make sure percentage_its.owl is uploaded either "
        "beside app.py or inside a folder named ontology."
    )

    st.exception(exc)
    st.stop()


if not QUESTIONS or not TOPICS:
    st.error("No usable questions or topics were found in the ontology.")
    st.stop()


# ------------------------- SESSION DATA -------------------------

if "attempts" not in st.session_state:
    st.session_state.attempts = []

if "question_index" not in st.session_state:
    st.session_state.question_index = {}

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "points" not in st.session_state:
    st.session_state.points = 0

if "answered_questions" not in st.session_state:
    st.session_state.answered_questions = set()


def topic_questions(topic_label):
    return [
        q for q in QUESTIONS
        if q["topic"] == topic_label
    ]


def recent_accuracy(attempts, window=5):
    recent = attempts[-window:]

    return (
        sum(a["correct"] for a in recent) / len(recent)
        if recent else None
    )


def suggested_level():

    rate = recent_accuracy(st.session_state.attempts)

    if rate is None or len(st.session_state.attempts) < 3:
        return "Beginner"

    if rate >= 0.80:
        return "Advanced"

    if rate >= 0.50:
        return "Intermediate"

    return "Beginner"


def answer_feedback(correct):

    if correct:
        return (
            "Brilliant work! You got it right. "
            "Keep that momentum going!"
        )

    return (
        "Good effort — learning takes practice. "
        "Check the hint and worked solution, "
        "then try a similar question."
    )


def format_level(level):

    level = str(level).lower()

    if "advanced" in level:
        return "🚀 Advanced"

    if "intermediate" in level:
        return "⭐ Intermediate"

    return "🌱 Beginner"


# ------------------------- SIDEBAR -------------------------

attempts = st.session_state.attempts

total = len(attempts)

correct_count = sum(
    a["correct"] for a in attempts
)

accuracy = (
    correct_count / total * 100
    if total else 0
)

topic_names = list(TOPICS.keys())


with st.sidebar:

    st.markdown("## 🎓 Your learning space")

    st.caption("A little practice every day adds up.")

    st.metric("Questions tried", total)

    st.metric(
        "Your accuracy",
        f"{accuracy:.0f}%" if total else "—"
    )

    st.metric(
        "Points earned",
        f"⭐ {st.session_state.points}"
    )

    st.markdown("---")

    st.markdown("### Choose your lesson")

    selected_topic = st.selectbox(
        "Learning topic",
        topic_names,
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### Your current level")

    st.markdown(
        f"## {format_level(suggested_level())}"
    )

    st.caption(
        "Your suggested level is a simple prototype estimate "
        "based on recent answers, not a formal assessment."
    )

    st.markdown("---")

    st.markdown("**Learning tip**")

    st.info(
        "Try the hint before checking the worked solution. "
        "Understanding the steps matters more than speed."
    )


# ------------------------- WELCOME HEADER -------------------------

st.markdown("""
<div class="hero">
    <div class="eyebrow">Learn • Practise • Improve</div>
    <h1>📘 PercentWise</h1>
    <p>
        Your friendly percentage tutor.
        Learn at your own pace and celebrate every step forward.
    </p>
</div>
""", unsafe_allow_html=True)


# ------------------------- FEATURE CARDS -------------------------

m1, m2, m3 = st.columns(3)

with m1:
    st.markdown("""
    <div class="feature-card">
        <div class="icon">🧠</div>
        <h4>Learn the method</h4>
        <p>Hints and clear worked explanations guide each step.</p>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown("""
    <div class="feature-card">
        <div class="icon">🎯</div>
        <h4>Practise your way</h4>
        <p>Choose a percentage topic and work at your own pace.</p>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown("""
    <div class="feature-card">
        <div class="icon">📈</div>
        <h4>See your progress</h4>
        <p>Track your attempts, accuracy and suggested revision.</p>
    </div>
    """, unsafe_allow_html=True)


st.write("")


# ------------------------- CURRENT QUESTION -------------------------

items = topic_questions(selected_topic)

idx = (
    st.session_state.question_index.get(selected_topic, 0)
    % len(items)
)

q = items[idx]


main_col, side_col = st.columns(
    [1.8, 1],
    gap="large"
)


with main_col:

    st.markdown(
        '<div class="section-kicker">Your lesson</div>',
        unsafe_allow_html=True
    )

    st.subheader(selected_topic)

    progress_in_topic = (idx + 1) / len(items)

    st.progress(
        progress_in_topic,
        text=f"Question {idx + 1} of {len(items)} in this topic"
    )

    st.markdown(
        '<div class="question-card">',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<span class="topic-chip">{format_level(q["difficulty"])}</span>',
        unsafe_allow_html=True
    )

    st.markdown("### ✏️ Have a go!")

    st.markdown(f"## {q['text']}")

    st.markdown(
        f'<div class="small-muted">Question reference: {q["code"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("💡 Need a little hint?"):
        st.info(q["hint"])

    question_key = f'{selected_topic}_{q["code"]}'

    already_answered = (
        question_key in st.session_state.answered_questions
    )

    with st.form(
        f"answer_form_{selected_topic}_{idx}",
        clear_on_submit=False
    ):

        raw = st.text_input(
            "Your answer",
            placeholder="Type a number, for example 12 or 56.5",
            help="Enter the number only. Leave out the £ sign and % symbol.",
            key=f"answer_{selected_topic}_{idx}",
            disabled=already_answered
        )

        submitted = st.form_submit_button(
            "Check my answer",
            type="primary",
            use_container_width=True,
            disabled=already_answered
        )

    if submitted:

        try:

            value = Decimal(
                raw.replace(",", "").strip()
            )

            correct = (
                abs(float(value) - q["answer"]) <= 0.01
            )

            record = {
                "topic": selected_topic,
                "question": q["code"],
                "answer": float(value),
                "correct": correct,
                "time": datetime.now().isoformat(timespec="seconds")
            }

            st.session_state.attempts.append(record)

            st.session_state.answered_questions.add(question_key)

            if correct:
                st.session_state.points += 10

            st.session_state.last_result = {
                "question_key": question_key,
                "correct": correct,
                "worked": q["worked"]
            }

            st.rerun()

        except (InvalidOperation, ValueError):

            st.error(
                "Please enter a valid number, such as 12 or 56.5."
            )

    result = st.session_state.last_result

    if result and result.get("question_key") == question_key:

        if result["correct"]:

            st.success(
                "🎉 " + answer_feedback(True)
            )

            st.balloons()

        else:

            st.warning(
                "🌟 " + answer_feedback(False)
            )

        with st.expander(
            "📖 See the step-by-step solution",
            expanded=True
        ):

            st.write(result["worked"])

        if st.button(
            "Continue to next question →",
            type="primary",
            use_container_width=True
        ):

            st.session_state.question_index[selected_topic] = idx + 1

            st.session_state.last_result = None

            st.rerun()

    elif already_answered:

        st.info(
            "You've completed this question. Continue when you're ready."
        )

        if st.button(
            "Next question →",
            type="primary",
            use_container_width=True
        ):

            st.session_state.question_index[selected_topic] = idx + 1

            st.session_state.last_result = None

            st.rerun()


# ------------------------- ONTOLOGY INFORMATION -------------------------

with side_col:

    st.markdown(
        '<div class="section-kicker">Knowledge behind the lesson</div>',
        unsafe_allow_html=True
    )

    st.markdown("### 🧩 Ontology connection")

    st.markdown("""
    <div class="feature-card">
        <h4>Powered by your OWL knowledge base</h4>
        <p>
            PercentWise reads its learning topics, questions,
            hints, explanations and difficulty levels from
            the Protégé ontology.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    st.caption(f"Ontology file: `{OWL_PATH.name}`")

    st.write(
        "**Topic concept:**",
        TOPICS[selected_topic].name
    )

    st.write(
        "**Questions in this topic:**",
        len(items)
    )

    prerequisites = list(
        TOPICS[selected_topic].prerequisiteConcept
    )

    if prerequisites:

        st.write("**Recommended prior learning:**")

        for concept in prerequisites:
            st.write("•", friendly_topic_name(concept))

    else:

        st.caption(
            "No prerequisite is specified for this topic in the ontology."
        )

    st.markdown("---")

    st.markdown("### 🌱 Keep going")

    st.write(
        "Short, regular practice can help you become "
        "more confident with percentages."
    )


# ------------------------- LEARNING PROGRESS -------------------------

st.markdown("---")

st.markdown(
    '<div class="section-kicker">Your learning journey</div>',
    unsafe_allow_html=True
)

st.header("📊 Your progress")


if attempts:

    topic_rates = {}

    for label in topic_names:

        topic_attempts = [
            a for a in attempts
            if a["topic"] == label
        ]

        if topic_attempts:

            topic_rates[label] = (
                sum(a["correct"] for a in topic_attempts)
                / len(topic_attempts)
            )

    p1, p2, p3, p4 = st.columns(4)

    p1.metric("Total attempts", len(attempts))

    p2.metric("Correct answers", correct_count)

    p3.metric("Accuracy", f"{accuracy:.0f}%")

    p4.metric(
        "Points",
        f"⭐ {st.session_state.points}"
    )

    st.markdown("#### Topic progress")

    for label in topic_names:

        topic_attempts = [
            a for a in attempts
            if a["topic"] == label
        ]

        if topic_attempts:

            rate = (
                sum(a["correct"] for a in topic_attempts)
                / len(topic_attempts)
            )

            st.write(
                f"**{label}** · {rate * 100:.0f}% accuracy"
            )

            st.progress(rate)

    weakest = min(
        topic_rates,
        key=topic_rates.get
    )

    st.info(
        f"📌 Suggested revision: spend a little more time practising **{weakest}**."
    )

else:

    st.info(
        "Your progress will appear here after you answer your first question. "
        "Ready to earn your first 10 points?"
    )


# ------------------------- ONTOLOGY INVENTORY -------------------------

with st.expander("🔍 View ontology question inventory"):

    st.caption(
        "This list is loaded from the OWL ontology at runtime."
    )

    st.dataframe(
        [
            {
                "Question ID": x["code"],
                "Topic": x["topic"],
                "Difficulty": x["difficulty"]
            }
            for x in QUESTIONS
        ],
        use_container_width=True,
        hide_index=True
    )


# ------------------------- FOOTER -------------------------

st.markdown("""
<div class="footer-note">
    PercentWise is an educational prototype.
    A wrong answer is not proof of a specific misconception.
    Progress and points are stored for this session only.
</div>
""", unsafe_allow_html=True)
