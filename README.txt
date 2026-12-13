PERCENTWISE – PROTÉGÉ + PYTHON + OWL PROJECT
================================================

CONTENTS
- ontology/percentage_its.owl : OWL ontology to open in Protégé
- app.py                      : Streamlit application; loads the OWL ontology at runtime
- requirements.txt            : Python dependencies
- tests/test_calculations.py   : small independent calculation checks
- PROTEGE_DESIGN_GUIDE.md      : how to inspect and extend the ontology in Protégé
- README.txt                  : this file

1. OPEN THE ONTOLOGY IN PROTÉGÉ
- Install Protégé Desktop.
- Open ontology/percentage_its.owl using File > Open.
- In the Classes tab, expand LearningConcept > PercentageConcept and LearningResource.
- Inspect Object properties and Data properties.
- In Individuals by class, inspect Topic_Discount and questions such as Q_DIS_01.
- Run Reasoner > HermiT > Start reasoner (if HermiT is available).
- Save screenshots of the class hierarchy, properties, individuals and reasoner result.

2. RUN THE PYTHON APPLICATION
Python 3.10+ is recommended.
macOS/Linux:
  python3 -m venv .venv
  source .venv/bin/activate
Windows PowerShell:
  py -m venv .venv
  .venv\Scripts\Activate.ps1
Then, from this project folder:
  pip install -r requirements.txt
  streamlit run app.py
The app reads ontology/percentage_its.owl directly. Topic labels, questions, answers, hints, explanations, difficulty and prerequisites are obtained from the OWL file. Python performs numerical validation and session-level adaptation.

3. PROJECT DESIGN
- OWL/Protégé: formal domain vocabulary and links among concepts, questions, hints, explanations, levels and prerequisite concepts.
- Python: arithmetic, answer checking, feedback control, learner attempt tracking and recommendations.
- Streamlit: learner interaction and progress display.
- The app uses session-state progress only; it does not permanently save learner records.

4. IMPORTANT ACADEMIC NOTES
- The adaptation threshold is a prototype heuristic, not validated mastery measurement.
- A wrong answer does not prove a misconception.
- Execute the tests and record actual results; do not claim they passed without running them.
- Add screenshots from your own Protégé and running application.
