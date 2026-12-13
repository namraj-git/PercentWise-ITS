# Protégé design guide – PercentWise

## 1. Ontology purpose
The ontology models the introductory percentage-learning domain and the learning resources used by the PercentWise tutor. It is saved as `ontology/percentage_its.owl` and uses the namespace:

`http://www.semanticweb.org/percentwise/ontology#`

## 2. Class hierarchy
- `LearningConcept`
  - `PercentageConcept`
    - `PercentageOfNumber`
    - `Discount`
    - `PercentageIncrease`
    - `PercentageDecrease`
    - `DecimalToPercentage`
    - `FractionToPercentage`
- `LearningResource`
  - `Question`
  - `Hint`
  - `Explanation`
  - `Feedback`
- `LearnerActivity`
  - `Student`
  - `Attempt`
- `Misconception`
  - `DirectAdditionMisconception`
  - `DiscountAdditionMisconception`
  - `ConversionMisconception`
- `DifficultyLevel`
  - `Beginner`
  - `Intermediate`
  - `Advanced`

The misconception classes are hypotheses for designing feedback. They must not be treated as diagnoses based on one incorrect response.

## 3. Object properties
| Property | Domain | Range | Purpose |
|---|---|---|---|
| `coversConcept` | Question | LearningConcept | Connects question to the concept it assesses |
| `hasTopic` | Question | PercentageConcept | Topic used by the runtime question selector |
| `hasHint` | Question | Hint | Links a question to its hint |
| `hasExplanation` | Question | Explanation | Links a question to worked steps |
| `hasDifficulty` | Question | DifficultyLevel | Assigns a practice level |
| `hasAttempt` | Student | Attempt | Links learner and attempt |
| `attemptedQuestion` | Attempt | Question | Identifies the answered question |
| `receivesFeedback` | Attempt | Feedback | Links an attempt to feedback |
| `triggersMisconception` | Attempt | Misconception | Optional hypothesis link |
| `prerequisiteConcept` | LearningConcept | LearningConcept | Represents prerequisite knowledge |

## 4. Data properties
`questionText` (string), `correctAnswer` (decimal), `questionCode` (string), `hintText` (string), `explanationText` (string), `feedbackText` (string), `attemptAnswer` (decimal), `isCorrect` (boolean), `attemptTimestamp` (dateTime), and `masteryScore` (decimal).

## 5. Example ontology path
`Q_DIS_01` is an individual of `Question`.
- `hasTopic` → `Topic_Discount`
- `coversConcept` → `Topic_Discount`
- `hasHint` → `Hint_Q_DIS_01`
- `hasExplanation` → `Explanation_Q_DIS_01`
- `hasDifficulty` → `Level_Beginner`
- `questionText` → “A jacket costs £80 and is reduced by 25%. What is the sale price?”
- `correctAnswer` → 60

This structure allows the Python application to retrieve question content from OWL rather than keeping all question text and answers hard-coded in the Python source.

## 6. How to inspect in Protégé
1. Open the OWL file.
2. Select **Classes** and expand the hierarchy above.
3. Select **Object properties** to inspect domain and range.
4. Select **Data properties** to inspect literal attributes.
5. Select **Individuals by class** and inspect `Question`, `PercentageConcept`, `Hint` and `Explanation` individuals.
6. Run **Reasoner > HermiT > Start reasoner** if the reasoner is installed.
7. Save screenshots for the report appendices.

## 7. Competency questions
- Which questions cover Discount?
- Which hint is linked to Q_DIS_01?
- What is the correct answer for Q_DIS_01?
- What difficulty level is assigned to Q_INC_01?
- What prerequisite concept is associated with PercentageIncrease?
- Which concepts are represented in the ontology?

The Streamlit app demonstrates the first five types of retrieval through the OWL entities it loads and displays.

## 8. Extension suggestions
Add more question individuals and link each to a topic, hint, explanation and difficulty. For advanced reasoning, add restrictions only when they reflect genuine domain rules, then run a reasoner and test the consequences. Avoid adding arbitrary axioms merely to make the ontology look complex.
