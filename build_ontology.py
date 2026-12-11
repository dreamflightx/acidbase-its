"""Builds AcidBaseITS.owl (starter ontology). Run: python build_ontology.py
Then open the .owl in Protege, inspect it, and extend it yourself."""
from owlready2 import *

onto = get_ontology("http://example.org/its/acidbase#")

with onto:
    # ---------- Classes ----------
    class Topic(Thing): pass
    class Question(Thing): pass
    class AnswerOption(Thing): pass
    class CorrectOption(AnswerOption): pass
    class DistractorOption(AnswerOption): pass
    class Misconception(Thing): pass
    class LearnerProfile(Thing): pass
    class Attempt(Thing): pass
    AllDisjoint([Topic, Question, AnswerOption, Misconception, LearnerProfile, Attempt])
    AllDisjoint([CorrectOption, DistractorOption])

    # ---------- Object properties ----------
    class hasPrerequisite(ObjectProperty, TransitiveProperty):
        domain = [Topic]; range = [Topic]
    class isPrerequisiteOf(ObjectProperty):
        inverse_property = hasPrerequisite
    class assessesTopic(ObjectProperty, FunctionalProperty):
        domain = [Question]; range = [Topic]
    class hasOption(ObjectProperty):
        domain = [Question]; range = [AnswerOption]
    class indicatesMisconception(ObjectProperty):
        domain = [DistractorOption]; range = [Misconception]
    class madeBy(ObjectProperty, FunctionalProperty):
        domain = [Attempt]; range = [LearnerProfile]
    class selectedOption(ObjectProperty, FunctionalProperty):
        domain = [Attempt]; range = [AnswerOption]
    class exhibitsMisconception(ObjectProperty):
        domain = [LearnerProfile]; range = [Misconception]
    class hasMastered(ObjectProperty):
        domain = [LearnerProfile]; range = [Topic]

    # ---------- Data properties ----------
    class questionText(DataProperty, FunctionalProperty):
        domain = [Question]; range = [str]
    class explanationText(DataProperty, FunctionalProperty):
        domain = [Question]; range = [str]
    class optionText(DataProperty, FunctionalProperty):
        domain = [AnswerOption]; range = [str]
    class hintText(DataProperty, FunctionalProperty):
        domain = [Misconception]; range = [str]
    class difficulty(DataProperty, FunctionalProperty):
        domain = [Question]; range = [int]
    class masteryScore(DataProperty, FunctionalProperty):
        domain = [LearnerProfile]; range = [float]

    # ---------- Defined classes (reasoner infers membership) ----------
    class FoundationTopic(Topic):
        equivalent_to = [Topic & isPrerequisiteOf.some(Topic)]
    class HardQuestion(Question):
        equivalent_to = [Question & difficulty.some(ConstrainedDatatype(int, min_inclusive=4))]

    # ---------- SWRL rule: infer a learner's misconception ----------
    rule = Imp()
    rule.set_as_rule(
        "Attempt(?a), madeBy(?a, ?l), selectedOption(?a, ?o), "
        "indicatesMisconception(?o, ?m) -> exhibitsMisconception(?l, ?m)")

    # ---------- Individuals ----------
    topics = {  # id: (label, [prerequisite ids])
        "T1_Atoms_and_Ions": ("Atoms and Ions", []),
        "T2_Acids_and_Bases": ("Acids and Bases", ["T1_Atoms_and_Ions"]),
        "T3_pH_Scale": ("The pH Scale", ["T2_Acids_and_Bases"]),
        "T4_Strong_and_Weak_Acids": ("Strong and Weak Acids", ["T3_pH_Scale"]),
        "T5_Indicators": ("Indicators", ["T3_pH_Scale"]),
        "T6_Neutralisation": ("Neutralisation", ["T2_Acids_and_Bases", "T3_pH_Scale"]),
        "T7_Reactions_of_Acids": ("Reactions of Acids", ["T2_Acids_and_Bases"]),
        "T8_Salts": ("Salts", ["T6_Neutralisation", "T7_Reactions_of_Acids"]),
        "T9_Concentration_and_pH": ("Concentration and pH", ["T4_Strong_and_Weak_Acids"]),
    }
    T = {}
    for tid, (lab, _) in topics.items():
        T[tid] = Topic(tid); T[tid].label = [lab]
    for tid, (_, pre) in topics.items():
        T[tid].hasPrerequisite = [T[p] for p in pre]

    miscs = {
        "M_AlkaliEqBase": "Not every base is an alkali: an alkali is a base that dissolves in water.",
        "M_HighPhMoreAcidic": "Lower pH means MORE acidic. pH 1 is strongly acidic, pH 14 strongly alkaline.",
        "M_Ph7Acidic": "pH 7 is neutral, neither acidic nor alkaline.",
        "M_StrongEqConc": "Strong/weak is about how far an acid ionises, not how concentrated it is.",
        "M_AcidAlwaysHydrogen": "Acid + alkali gives salt + water. Hydrogen comes from acid + metal.",
        "M_SaltNameIgnoresAcid": "The second part of a salt's name comes from the acid: hydrochloric -> chloride, sulfuric -> sulfate, nitric -> nitrate.",
        "M_PhLinearScale": "pH is logarithmic: each pH unit is a tenfold change in hydrogen ion concentration.",
        "M_ExcessAlkaliStillPh7": "pH is 7 only when exactly neutralised; excess alkali gives a pH above 7.",
    }
    M = {}
    for mid, hint in miscs.items():
        M[mid] = Misconception(mid); M[mid].hintText = hint

    # (qid, topic, difficulty, text, [(option, correct?, misconception id)], explanation)
    Q = [
      ("Q01","T1_Atoms_and_Ions",1,"What is an ion?",
       [("An atom or group of atoms with an electric charge",1,None),
        ("An atom with extra neutrons",0,None),("A molecule made of two atoms",0,None)],
       "An ion is charged because it has gained or lost electrons."),
      ("Q02","T1_Atoms_and_Ions",2,"An atom loses an electron. It becomes a:",
       [("Positive ion",1,None),("Negative ion",0,None),("Neutral atom",0,None)],
       "Losing negative electrons leaves a net positive charge."),
      ("Q03","T2_Acids_and_Bases",1,"Which ion do acids produce in water?",
       [("H+",1,None),("OH-",0,None),("Na+",0,None)],
       "Acids release hydrogen ions (H+) in water."),
      ("Q04","T2_Acids_and_Bases",2,"What is an alkali?",
       [("A base that dissolves in water",1,None),("Any base",0,"M_AlkaliEqBase"),
        ("An acid with a high pH",0,None)],
       "All alkalis are bases, but only soluble bases are alkalis."),
      ("Q05","T3_pH_Scale",1,"A solution has pH 7. It is:",
       [("Neutral",1,None),("Weakly acidic",0,"M_Ph7Acidic"),("Weakly alkaline",0,None)],
       "pH 7 is neutral."),
      ("Q06","T3_pH_Scale",2,"Which pH value is the MOST acidic?",
       [("1",1,None),("7",0,None),("13",0,"M_HighPhMoreAcidic")],
       "The lower the pH, the more acidic the solution."),
      ("Q07","T4_Strong_and_Weak_Acids",3,"A strong acid is one that:",
       [("Ionises completely in water",1,None),("Has a high concentration",0,"M_StrongEqConc"),
        ("Has a pH above 7",0,None)],
       "Strength = degree of ionisation; concentration is separate."),
      ("Q08","T4_Strong_and_Weak_Acids",4,"Which of these is a WEAK acid?",
       [("Ethanoic acid",1,None),("Hydrochloric acid",0,None),("Sulfuric acid",0,None)],
       "Ethanoic acid only partly ionises in water."),
      ("Q09","T5_Indicators",2,"Litmus paper in an alkaline solution turns:",
       [("Blue",1,None),("Red",0,None),("Colourless",0,None)],
       "Litmus is red in acid and blue in alkali."),
      ("Q10","T5_Indicators",3,"Universal indicator turns green. The solution is:",
       [("Neutral",1,None),("Weakly acidic",0,"M_Ph7Acidic"),("Strongly alkaline",0,None)],
       "Green on the universal indicator chart corresponds to about pH 7."),
      ("Q11","T6_Neutralisation",3,"Acid + alkali produces:",
       [("Salt and water",1,None),("Salt and hydrogen",0,"M_AcidAlwaysHydrogen"),
        ("Only water",0,None)],
       "Neutralisation: acid + alkali -> salt + water."),
      ("Q12","T6_Neutralisation",4,"A neutralisation is exactly complete. The pH is about:",
       [("7",1,None),("1",0,None),("14",0,None)],
       "At the end point of a strong acid + strong alkali reaction the pH is about 7."),
      ("Q13","T7_Reactions_of_Acids",2,"Magnesium reacts with hydrochloric acid. Which gas is produced?",
       [("Hydrogen",1,None),("Carbon dioxide",0,None),("Oxygen",0,None)],
       "Acid + metal -> salt + hydrogen."),
      ("Q14","T7_Reactions_of_Acids",3,"Calcium carbonate reacts with an acid. The products are:",
       [("A salt, water and carbon dioxide",1,None),("A salt and hydrogen",0,"M_AcidAlwaysHydrogen"),
        ("A salt and water only",0,None)],
       "Acid + carbonate -> salt + water + carbon dioxide."),
      ("Q15","T7_Reactions_of_Acids",3,"What is the test for hydrogen gas?",
       [("A lit splint gives a squeaky pop",1,None),("It turns limewater cloudy",0,None),
        ("It relights a glowing splint",0,None)],
       "Hydrogen burns with a squeaky pop."),
      ("Q16","T8_Salts",2,"Sulfuric acid reacts with sodium hydroxide. The salt formed is:",
       [("Sodium sulfate",1,None),("Sodium chloride",0,"M_SaltNameIgnoresAcid"),("Sodium oxide",0,None)],
       "Sulfuric acid forms sulfate salts."),
      ("Q17","T8_Salts",2,"Hydrochloric acid reacts with potassium hydroxide. The salt formed is:",
       [("Potassium chloride",1,None),("Potassium sulfate",0,"M_SaltNameIgnoresAcid"),("Potassium nitrate",0,"M_SaltNameIgnoresAcid")],
       "Hydrochloric acid forms chloride salts."),
      ("Q18","T8_Salts",3,"Nitric acid reacts with calcium carbonate. The salt formed is:",
       [("Calcium nitrate",1,None),("Calcium chloride",0,"M_SaltNameIgnoresAcid"),("Calcium oxide",0,None)],
       "Nitric acid forms nitrate salts."),
      ("Q19","T9_Concentration_and_pH",3,"Compared with a pH 4 solution, a pH 3 solution has a hydrogen ion concentration that is:",
       [("Ten times higher",1,None),("Slightly higher, by one unit",0,"M_PhLinearScale"),("Ten times lower",0,None)],
       "Each pH unit is a tenfold change in hydrogen ion concentration."),
      ("Q20","T9_Concentration_and_pH",4,"Which statement about a dilute solution of a strong acid is correct?",
       [("It is fully ionised but has a low concentration",1,None),("It must be a weak acid",0,"M_StrongEqConc"),
        ("It has a pH above 7",0,None)],
       "Strength and concentration are independent properties."),
      ("Q21","T9_Concentration_and_pH",4,"Two acids have equal concentration. X has pH 1 and Y has pH 4. Which is correct?",
       [("X is more strongly ionised than Y",1,None),("Y is the stronger acid because its pH is higher",0,"M_HighPhMoreAcidic"),
        ("They must have the same strength",0,None)],
       "At equal concentration, the lower pH means more ionisation."),
      ("Q22","T6_Neutralisation",3,"Excess alkali is added to an acid. The final pH will be:",
       [("Above 7",1,None),("Exactly 7",0,"M_ExcessAlkaliStillPh7"),("Below 7",0,None)],
       "Once the acid is used up, extra alkali raises the pH above 7."),
      ("Q23","T2_Acids_and_Bases",1,"Which of these is an alkali?",
       [("Sodium hydroxide",1,None),("Copper oxide",0,"M_AlkaliEqBase"),("Ethanol",0,None)],
       "Sodium hydroxide is a soluble base; copper oxide is an insoluble base."),
      ("Q24","T5_Indicators",2,"What colour is phenolphthalein in an alkaline solution?",
       [("Pink",1,None),("Colourless",0,None),("Blue",0,None)],
       "Phenolphthalein is pink in alkali and colourless in acid."),
    ]
    for qid, tid, diff, text, opts, expl in Q:
        q = Question(qid); q.assessesTopic = T[tid]; q.difficulty = diff
        q.questionText = text; q.explanationText = expl
        made = []
        for i, (otext, ok, mid) in enumerate(opts, 1):
            o = (CorrectOption if ok else DistractorOption)(f"{qid}_opt{i}")
            o.optionText = otext
            if mid: o.indicatesMisconception = [M[mid]]
            made.append(o)
        q.hasOption = made

    demo = LearnerProfile("Learner_Demo"); demo.masteryScore = 0.0
    test = Attempt("Attempt_Test1"); test.madeBy = demo
    test.selectedOption = onto["Q04_opt2"]          # demo input for the SWRL rule

    # Extra constraints and a defined class
    Question.is_a.append(hasOption.min(3, AnswerOption))
    class MisleadingOption(DistractorOption):
        equivalent_to = [DistractorOption & indicatesMisconception.some(Misconception)]

onto.save("AcidBaseITS.owl", format="rdfxml")
print("Saved AcidBaseITS.owl")
