"""Acid-Base ITS user interface. Run: streamlit run app.py
Reads AcidBaseITS.owl with Owlready2; all knowledge comes from the ontology."""
import os, random
import streamlit as st
from owlready2 import get_ontology

PASS_MARK = 0.6
st.set_page_config(page_title="Acid-Base Tutor", page_icon="🧪")

@st.cache_resource
def load_onto():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AcidBaseITS.owl")
    return get_ontology("file://" + path).load()

onto = load_onto()
topics = sorted(onto.Topic.instances(), key=lambda t: t.name)
label = lambda t: t.label.first() or t.name

def questions_of(t):
    return sorted([q for q in onto.Question.instances() if q.assessesTopic == t],
                  key=lambda q: q.name)

S = st.session_state
for k, v in {"mastered": [], "answered": {}, "correct": {}, "mis": {}, "fb": None}.items():
    S.setdefault(k, v)

def ready_topics():
    """Adaptive path: topics not yet mastered whose prerequisites are all mastered."""
    return [t for t in topics if t.name not in S.mastered
            and all(p.name in S.mastered for p in t.hasPrerequisite)]

# ---------------- Sidebar: progress dashboard ----------------
st.sidebar.header("Your progress")
st.sidebar.progress(len(S.mastered) / len(topics))
for t in topics:
    icon = "✅" if t.name in S.mastered else ("▶️" if t in ready_topics() else "🔒")
    st.sidebar.write(f"{icon} {label(t)}")
if S.mis:
    st.sidebar.subheader("Misconceptions spotted")
    for m, n in S.mis.items():
        st.sidebar.write(f"• {m.replace('M_', '')}: {n}x")
if st.sidebar.button("Restart"):
    S.clear(); st.rerun()

st.title("🧪 Acids, Bases and pH Tutor")

ready = ready_topics()
if not ready and S.fb is None:
    st.success("You have mastered every topic. Well done!"); st.balloons(); st.stop()

# ---------------- Feedback screen ----------------
if S.fb:
    fb = S.fb
    (st.success if fb["ok"] else st.error)("Correct!" if fb["ok"] else "Not quite.")
    st.write(f"**Explanation:** {fb['expl']}")
    if fb["hint"]:
        st.warning(f"**Misconception detected:** {fb['hint']}")
    if fb["note"]:
        st.info(fb["note"])
    if st.button("Next question"):
        S.fb = None; st.rerun()
    st.stop()

# ---------------- Question screen ----------------
topic = ready[0]
qs = questions_of(topic)
done = S.answered.setdefault(topic.name, [])
q = next(x for x in qs if x.name not in done)
prereqs = [label(p) for p in topic.hasPrerequisite]
st.caption(f"Topic: **{label(topic)}** | Why now? Prerequisites mastered: "
           f"{', '.join(prereqs) if prereqs else 'none needed (starting topic)'}")
st.subheader(q.questionText)
opts = sorted(q.hasOption, key=lambda o: o.name)
random.Random(q.name).shuffle(opts)
choice = st.radio("Choose one:", [o.optionText for o in opts], index=None, key="r_" + q.name)

if st.button("Submit") and choice:
    opt = next(o for o in opts if o.optionText == choice)
    ok = onto.CorrectOption in opt.is_a
    hint = None
    for m in opt.indicatesMisconception:          # ontology query
        hint = m.hintText
        S.mis[m.name] = S.mis.get(m.name, 0) + 1
    done.append(q.name)
    S.correct[topic.name] = S.correct.get(topic.name, 0) + int(ok)
    note = None
    if len(done) == len(qs):                       # topic finished: decide mastery
        score = S.correct[topic.name] / len(qs)
        if score >= PASS_MARK:
            S.mastered.append(topic.name)
            note = f"Topic mastered ({score:.0%}). Next topic unlocked."
        else:
            S.answered[topic.name] = []; S.correct[topic.name] = 0
            note = f"Score {score:.0%}. Let's review {label(topic)} again."
    S.fb = {"ok": ok, "expl": q.explanationText, "hint": hint, "note": note}
    st.rerun()
