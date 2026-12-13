import streamlit as st
from datetime import datetime
from pathlib import Path
from decimal import Decimal, InvalidOperation
from owlready2 import get_ontology

st.set_page_config(page_title="PercentWise ITS", page_icon="📘", layout="wide")
st.title("📘 PercentWise: Intelligent Percentage Tutor")
st.caption("OWL ontology + Python tutoring rules + learner progress")

ROOT = Path(__file__).resolve().parent
OWL_PATH = ROOT / "ontology" / "percentage_its.owl"

@st.cache_resource
def load_knowledge():
    if not OWL_PATH.exists():
        raise FileNotFoundError(f"Ontology file not found: {OWL_PATH}")
    onto = get_ontology(OWL_PATH.as_uri()).load()
    topics = {}
    for concept in onto.PercentageConcept.instances():
        label = concept.label.first() if concept.label else concept.name
        topics[label] = concept
    questions = []
    for q in onto.Question.instances():
        topic_objs = list(q.hasTopic)
        if not topic_objs:
            continue
        topic = topic_objs[0]
        topic_label = topic.label.first() if topic.label else topic.name
        hints = list(q.hasHint)
        explanations = list(q.hasExplanation)
        levels = list(q.hasDifficulty)
        questions.append({
            "code": q.questionCode.first() if q.questionCode else q.name,
            "topic": topic_label,
            "topic_entity": topic,
            "text": q.questionText.first() if q.questionText else "Question text unavailable.",
            "answer": float(q.correctAnswer.first()),
            "hint": hints[0].hintText.first() if hints and hints[0].hintText else "Review the relevant calculation step.",
            "worked": explanations[0].explanationText.first() if explanations and explanations[0].explanationText else "Review the calculation.",
            "difficulty": levels[0].label.first() if levels and levels[0].label else "Beginner",
            "entity": q
        })
    return onto, topics, questions

try:
    ontology, TOPICS, QUESTIONS = load_knowledge()
except Exception as exc:
    st.error("PercentWise could not load its OWL knowledge base.")
    st.exception(exc)
    st.stop()

if "attempts" not in st.session_state:
    st.session_state.attempts = []
if "question_index" not in st.session_state:
    st.session_state.question_index = {}
if "last_result" not in st.session_state:
    st.session_state.last_result = None

def topic_questions(topic_label):
    return [q for q in QUESTIONS if q["topic"] == topic_label]

def recent_accuracy(attempts, window=5):
    recent = attempts[-window:]
    return sum(a["correct"] for a in recent) / len(recent) if recent else None

def suggested_level():
    rate = recent_accuracy(st.session_state.attempts)
    if rate is None or len(st.session_state.attempts) < 3:
        return "Beginner"
    if rate >= 0.80:
        return "Advanced"
    if rate >= 0.50:
        return "Intermediate"
    return "Beginner"

def answer_feedback(q, correct):
    if correct:
        return "Correct. Well done — review the worked method to reinforce the process."
    return ("Not quite. This response does not identify the exact reason for the error. "
            "Use the hint below to review the relevant step, then try another question.")

st.sidebar.header("Learning dashboard")
attempts = st.session_state.attempts
st.sidebar.metric("Attempts", len(attempts))
accuracy = (sum(a["correct"] for a in attempts) / len(attempts) * 100) if attempts else None
st.sidebar.metric("Session accuracy", f"{accuracy:.0f}%" if accuracy is not None else "—")
st.sidebar.metric("Suggested level", suggested_level())
st.sidebar.caption("Level is a simple prototype heuristic, not a validated mastery score.")

topic_names = list(TOPICS.keys())
selected_topic = st.sidebar.selectbox("Choose a learning topic", topic_names)
items = topic_questions(selected_topic)
if not items:
    st.warning("No questions are linked to this ontology topic yet.")
    st.stop()

idx = st.session_state.question_index.get(selected_topic, 0) % len(items)
q = items[idx]

left, right = st.columns([2,1])
with left:
    st.subheader(selected_topic)
    st.write(q["text"])
    st.caption(f"Question ID: {q['code']}  |  Ontology difficulty: {q['difficulty']}")
    with st.expander("Show a hint"):
        st.info(q["hint"])
    with st.form(f"answer_form_{selected_topic}_{idx}"):
        raw = st.text_input("Your numerical answer (omit £ and %)", key=f"answer_{selected_topic}_{idx}")
        submitted = st.form_submit_button("Check answer")
    if submitted:
        try:
            value = Decimal(raw.replace(",", "").strip())
            correct = abs(float(value) - q["answer"]) <= 0.01
            record = {
                "topic": selected_topic, "question": q["code"], "answer": float(value),
                "correct": correct, "time": datetime.now().isoformat(timespec="seconds")
            }
            st.session_state.attempts.append(record)
            st.session_state.last_result = {"question": q, "correct": correct}
            if correct:
                st.success(answer_feedback(q, True))
            else:
                st.warning(answer_feedback(q, False))
            st.markdown("**Worked explanation**")
            st.write(q["worked"])
        except (InvalidOperation, ValueError):
            st.error("Enter a valid number, for example 12 or 56.5.")
    if st.button("Next question", key=f"next_{selected_topic}"):
        st.session_state.question_index[selected_topic] = idx + 1
        st.rerun()

with right:
    st.markdown("### Ontology connection")
    st.write("This topic and its questions are loaded from `percentage_its.owl` at runtime.")
    st.write("**Topic individual:**", TOPICS[selected_topic].name)
    st.write("**Questions linked to topic:**", len(items))
    prerequisites = list(TOPICS[selected_topic].prerequisiteConcept)
    if prerequisites:
        st.write("**Prerequisite concepts:**")
        for concept in prerequisites:
            st.write("•", concept.label.first() if concept.label else concept.name)
    else:
        st.write("No prerequisite is asserted for this topic in the ontology.")

st.divider()
st.subheader("Your progress")
if attempts:
    topic_rates = {}
    for label in topic_names:
        topic_attempts = [a for a in attempts if a["topic"] == label]
        if topic_attempts:
            topic_rates[label] = sum(a["correct"] for a in topic_attempts) / len(topic_attempts)
    c1, c2, c3 = st.columns(3)
    c1.metric("Correct answers", sum(a["correct"] for a in attempts))
    c2.metric("Incorrect answers", sum(not a["correct"] for a in attempts))
    c3.metric("Topics practised", len(topic_rates))
    for label, rate in topic_rates.items():
        st.write(f"**{label}:** {rate*100:.0f}% ({sum(a['correct'] for a in attempts if a['topic']==label)}/{sum(a['topic']==label for a in attempts)} correct)")
    weakest = min(topic_rates, key=topic_rates.get)
    st.info(f"Suggested revision topic: **{weakest}**")
else:
    st.info("Complete a question to start building your session learning profile.")

with st.expander("View ontology inventory"):
    st.write("**OWL classes:**", ", ".join(sorted(c.name for c in ontology.classes())))
    st.write("**Ontology questions:**")
    st.dataframe([{"ID":x["code"],"Topic":x["topic"],"Difficulty":x["difficulty"]} for x in QUESTIONS], use_container_width=True)

st.caption("PercentWise is an educational prototype. A wrong answer is not proof of a specific misconception. Session progress is not permanently stored.")
