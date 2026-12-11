"""Acid-Base ITS user interface. Run: streamlit run app.py
Reads AcidBaseITS.owl with Owlready2; all knowledge comes from the ontology."""
import os, json, random
import pandas as pd
import streamlit as st
from owlready2 import get_ontology

PASS_MARK = 0.6
st.set_page_config(page_title="Acid-Base Tutor", page_icon="🧪", layout="centered")

# ---------------- Look and feel (presentation only; tutoring logic unchanged) ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
.stApp {background: linear-gradient(180deg, #E9F0F8 0%, #F7F9FC 45%, #FFFFFF 100%);}
.stApp p, .stApp li, .stApp label, .stApp input, .stApp button p {font-family: 'Inter', sans-serif;}
[data-testid="stIconMaterial"] {font-family: 'Material Symbols Rounded' !important;}
.stApp h1, .stApp h2, .stApp h3 {font-family: 'Poppins', sans-serif !important; color: #14284B;}
.block-container {padding-top: 3.2rem; max-width: 860px;}
header[data-testid="stHeader"] {background: transparent;}

/* Header banner with pH strip */
.hero {background: linear-gradient(120deg, #14284B 0%, #1F4E79 55%, #2E7D6B 100%);
       padding: 1.5rem 1.8rem 1.1rem; border-radius: 18px; margin-bottom: 1.4rem;
       box-shadow: 0 10px 28px rgba(20,40,75,.22);}
.hero h1 {color: #FFFFFF !important; font-size: 2rem; margin: 0; padding: 0; letter-spacing: -.01em;}
.hero p {color: #CFE0F3 !important; margin: .35rem 0 .9rem 0; font-size: .97rem;}
.ph {display: flex; gap: 3px;}
.ph div {flex: 1; height: 22px; border-radius: 5px; color: rgba(255,255,255,.9);
         font-size: .68rem; font-weight: 600; text-align: center; line-height: 22px;}
.phlab {display: flex; justify-content: space-between; color: #CFE0F3; font-size: .72rem; margin-top: .25rem;}

/* Topic card and question card */
.topic-card {background: #FFFFFF; border-radius: 14px; padding: .9rem 1.1rem; margin-bottom: .9rem;
             border-left: 6px solid #2E7D6B; box-shadow: 0 4px 14px rgba(20,40,75,.08);}
.topic-card .t {font-family: 'Poppins', sans-serif; font-weight: 600; font-size: 1.12rem; color: #14284B;}
.topic-card .w {color: #5B6B80; font-size: .9rem; margin-top: .2rem;}
.qnum {display: inline-block; background: #E3F2EE; color: #1E6B58; font-weight: 700; font-size: .75rem;
       letter-spacing: .08em; padding: .25rem .7rem; border-radius: 999px; margin-bottom: .2rem;}
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] [data-testid="stRadioGroup"]) {
       background: #FFFFFF; border-radius: 16px !important; border: 1px solid #E3E9F1 !important;
       box-shadow: 0 6px 20px rgba(20,40,75,.08); padding: 1.1rem 1.3rem 1.2rem !important;}

/* Answer options as cards */
div[data-testid="stRadioGroup"] {gap: .6rem; width: 100% !important; display: flex; flex-direction: column;}
div[data-testid="stElementContainer"]:has([data-testid="stRadioGroup"]) {width: 100% !important;}
div[data-testid="stRadioGroup"] > div, label[data-testid="stRadioOption"] {width: 100% !important;}
div[data-testid="stRadio"], div[data-testid="stRadio"] > div, div[data-testid="stRadioGroup"] > div {width: 100%;}
label[data-testid="stRadioOption"] {min-width: 100%; box-sizing: border-box;}
label[data-testid="stRadioOption"] {background: #F5F8FC; border: 1.5px solid #DCE4EE; border-radius: 12px;
       padding: .8rem 1rem !important; width: 100%; transition: all .15s ease; cursor: pointer;}
label[data-testid="stRadioOption"]:hover {border-color: #2E7D6B; background: #EEF7F4;}
label[data-testid="stRadioOption"]:has(input:checked) {border-color: #2E7D6B; background: #E3F2EE;
       box-shadow: 0 0 0 3px rgba(46,125,107,.15);}
label[data-testid="stRadioOption"] p {font-size: 1rem;}

/* Buttons */
div.stButton > button {border-radius: 10px; font-weight: 600; padding: .55rem 1.6rem;}
div.stButton > button[kind="primary"] {background: linear-gradient(120deg, #1F4E79, #2E7D6B); border: none;
       box-shadow: 0 4px 12px rgba(31,78,121,.3);}

/* Feedback cards */
.fb {border-radius: 14px; padding: 1rem 1.2rem; margin-bottom: .8rem; display: flex; gap: .8rem; align-items: flex-start;}
.fb .ic {font-size: 1.4rem; line-height: 1.4rem;}
.fb .hd {font-family: 'Poppins', sans-serif; font-weight: 600; font-size: 1.05rem;}
.fb .bd {margin-top: .15rem; color: #2B3A4E;}
.fb.ok {background: #E7F6EE; border: 1.5px solid #9FD8B8;} .fb.ok .hd {color: #1B7A47;}
.fb.no {background: #FDECEC; border: 1.5px solid #F2B1B1;} .fb.no .hd {color: #B42323;}
.fb.mis {background: #FFF6E0; border: 1.5px solid #F2D27A;} .fb.mis .hd {color: #9A6A00;}
.fb.note {background: #E8F1FB; border: 1.5px solid #A9C8EC;} .fb.note .hd {color: #1F4E79;}

/* Dark sidebar */
section[data-testid="stSidebar"] {background: linear-gradient(180deg, #14284B 0%, #1B3A63 100%);}
section[data-testid="stSidebar"] * {color: #E8EEF6;}
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {color: #FFFFFF !important;}
.prog-text {font-size: .85rem; color: #BFD0E6 !important; margin-bottom: .3rem;}
.prog {background: rgba(255,255,255,.15); border-radius: 999px; height: 10px; overflow: hidden; margin-bottom: 1rem;}
.prog div {height: 100%; background: linear-gradient(90deg, #4FC3A1, #9BE15D); border-radius: 999px;}
.trow {display: flex; align-items: center; gap: .55rem; padding: .5rem .65rem; border-radius: 10px;
       margin-bottom: .35rem; background: rgba(255,255,255,.05);}
.trow.ready {background: rgba(79,195,161,.18); border: 1px solid rgba(79,195,161,.5);}
.trow .nm {flex: 1; font-size: .92rem;}
.chip {font-size: .68rem; font-weight: 700; padding: .12rem .5rem; border-radius: 999px; letter-spacing: .03em;}
.chip.done {background: #4FC3A1; color: #0D2B22 !important;}
.chip.ready {background: #F6C453; color: #3A2A00 !important;}
.chip.locked {background: rgba(255,255,255,.14); color: #C9D6E6 !important;}
.mrow {display: flex; justify-content: space-between; padding: .35rem .65rem; border-radius: 8px;
       background: rgba(246,196,83,.14); margin-bottom: .3rem; font-size: .88rem;}
.mrow b {color: #F6C453 !important;}
section[data-testid="stSidebar"] div.stButton > button {background: transparent; border: 1px solid rgba(255,255,255,.4);}

/* Summary */
.stat {background: #FFFFFF; border-radius: 14px; padding: 1rem 1.2rem; box-shadow: 0 4px 14px rgba(20,40,75,.08);}
.stat .v {font-family: 'Poppins', sans-serif; font-size: 1.9rem; font-weight: 700; color: #14284B;}
.stat .l {color: #5B6B80; font-size: .85rem;}
.idea {background: #FFFFFF; border-left: 5px solid #F6C453; border-radius: 10px; padding: .7rem 1rem;
       margin-bottom: .5rem; box-shadow: 0 2px 8px rgba(20,40,75,.06);}
</style>""", unsafe_allow_html=True)

def card(kind, icon, head, body=""):
    st.markdown(f"<div class='fb {kind}'><div class='ic'>{icon}</div><div><div class='hd'>{head}</div>"
                f"{f'<div class=bd>{body}</div>' if body else ''}</div></div>", unsafe_allow_html=True)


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
PROG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progress.json")
KEYS = ["mastered", "answered", "correct", "mis"]

def save_progress():
    with open(PROG, "w") as f:
        json.dump({k: S[k] for k in KEYS}, f)

saved = {}
if "mastered" not in S and os.path.exists(PROG):      # resume earlier session
    try:
        saved = json.load(open(PROG))
    except Exception:
        saved = {}
for k, v in {"mastered": [], "answered": {}, "correct": {}, "mis": {}, "fb": None}.items():
    S.setdefault(k, saved.get(k, v))

def ready_topics():
    """Adaptive path: topics not yet mastered whose prerequisites are all mastered."""
    return [t for t in topics if t.name not in S.mastered
            and all(p.name in S.mastered for p in t.hasPrerequisite)]

# ---------------- Sidebar: progress dashboard ----------------
st.sidebar.header("Your progress")
frac = len(S.mastered) / len(topics)
st.sidebar.markdown(f"<div class='prog-text'>{len(S.mastered)} of {len(topics)} topics mastered</div>"
                    f"<div class='prog'><div style='width:{frac*100:.0f}%'></div></div>", unsafe_allow_html=True)
STATUS = {"done": ("✅", "Mastered"), "ready": ("▶️", "Ready"), "locked": ("🔒", "Locked")}
ready_now = ready_topics()
rows = ""
for t in topics:
    key = "done" if t.name in S.mastered else ("ready" if t in ready_now else "locked")
    icon, word = STATUS[key]
    rows += (f"<div class='trow {key}'><span>{icon}</span><span class='nm'>{label(t)}</span>"
             f"<span class='chip {key}'>{word}</span></div>")
st.sidebar.markdown(rows, unsafe_allow_html=True)
if S.mis:
    st.sidebar.subheader("Misconceptions spotted")
    st.sidebar.markdown("".join(f"<div class='mrow'><span>{m.replace('M_', '')}</span><b>{n}x</b></div>"
                                for m, n in S.mis.items()), unsafe_allow_html=True)
if st.sidebar.button("Restart"):
    S.clear()
    if os.path.exists(PROG): os.remove(PROG)
    st.rerun()

PH = ['#E3262A', '#EA4A23', '#F07422', '#F7A21B', '#FBCB1E', '#E2D932', '#9CCB3B', '#4CB648', '#2BA58A', '#1F8FB5', '#2570B8', '#2D4FA0', '#3A3794', '#4E2C86', '#5E2378']
st.markdown("<div class='hero'><h1>🧪 Acids, Bases and pH Tutor</h1>"
            "<p>GCSE Chemistry · adaptive practice with instant, explained feedback</p>"
            "<div class='ph'>" + "".join(f"<div style='background:{c}'>{i}</div>" for i, c in enumerate(PH)) +
            "</div><div class='phlab'><span>Acidic</span><span>Neutral</span><span>Alkaline</span></div></div>",
            unsafe_allow_html=True)

ready = ready_topics()
if not ready and S.fb is None:
    card("ok", "🎉", "You have mastered every topic. Well done!"); st.balloons()
    st.subheader("Your summary")
    c1, c2 = st.columns(2)
    c1.markdown(f"<div class='stat'><div class='v'>{len(S.mastered)} of {len(topics)}</div>"
                f"<div class='l'>Topics mastered</div></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='stat'><div class='v'>{sum(S.mis.values())}</div>"
                f"<div class='l'>Misconceptions detected</div></div>", unsafe_allow_html=True)
    st.write("")
    if S.mis:
        names = [m.replace("M_", "") for m in S.mis]
        st.bar_chart(pd.DataFrame({"Times detected": list(S.mis.values())}, index=names),
                     horizontal=True, color="#2E7D6B")
        st.write("**Ideas to revise:**")
        for m in S.mis:
            st.markdown(f"<div class='idea'><b>{m.replace('M_', '')}</b>: {onto[m].hintText}</div>",
                        unsafe_allow_html=True)
    else:
        st.write("No misconceptions were detected.")
    st.stop()

# ---------------- Feedback screen ----------------
if S.fb:
    fb = S.fb
    if fb["ok"]:
        card("ok", "✅", "Correct!", f"<b>Explanation:</b> {fb['expl']}")
    else:
        card("no", "❌", "Not quite.", f"<b>Explanation:</b> {fb['expl']}")
    if fb["hint"]:
        card("mis", "💡", "Misconception detected", fb["hint"])
    if fb["note"]:
        card("note", "📈", fb["note"])
    if st.button("Next question", type="primary"):
        S.fb = None; st.rerun()
    st.stop()

# ---------------- Question screen ----------------
topic = ready[0]
qs = questions_of(topic)
done = S.answered.setdefault(topic.name, [])
q = next(x for x in qs if x.name not in done)
prereqs = [label(p) for p in topic.hasPrerequisite]
st.markdown(f"<div class='topic-card'><div class='t'>Topic: {label(topic)}</div>"
            f"<div class='w'>Why now? Prerequisites mastered: "
            f"{', '.join(prereqs) if prereqs else 'none needed (starting topic)'}</div></div>"
            f"<span class='qnum'>QUESTION {len(done) + 1} OF {len(qs)}</span>",
            unsafe_allow_html=True)
box = st.container(border=True)
box.subheader(q.questionText)
opts = sorted(q.hasOption, key=lambda o: o.name)
random.Random(q.name).shuffle(opts)
choice = box.radio("Choose one:", [o.optionText for o in opts], index=None, key="r_" + q.name)

if box.button("Submit", type="primary") and choice:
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
    save_progress()
    st.rerun()
