from src.database import Database
from src.question.model import Answer, Question
from src.question.service import QuestionService

SAMPLES = [
    (
        Question(
            topic="Topic A",
            qtype="closed",
            difficulty=1,
            points=1,
            question_text="Sample A1: Which option is correct?",
        ),
        [
            Answer(None, "Option alpha", True, 1),
            Answer(None, "Option beta", False, 2),
            Answer(None, "Option gamma", False, 3),
            Answer(None, "Option delta", False, 4),
        ],
    ),
    (
        Question(
            topic="Topic A",
            qtype="closed",
            difficulty=2,
            points=2,
            question_text="Sample A2: Pick the true statement.",
        ),
        [
            Answer(None, "False claim", False, 1),
            Answer(None, "True claim", True, 2),
            Answer(None, "Another false claim", False, 3),
        ],
    ),
    (
        Question(
            topic="Topic A",
            qtype="open",
            difficulty=2,
            points=2,
            question_text="Sample A3: Briefly explain the main idea.",
        ),
        [Answer(None, "Model answer: concise explanation of the main idea.", True, 1)],
    ),
    (
        Question(
            topic="Topic A",
            qtype="closed",
            difficulty=3,
            points=3,
            question_text="Sample A4: Which year matches the event?",
        ),
        [
            Answer(None, "1900", False, 1),
            Answer(None, "1945", True, 2),
            Answer(None, "2000", False, 3),
            Answer(None, "1815", False, 4),
        ],
    ),
    (
        Question(
            topic="Topic A",
            qtype="open",
            difficulty=3,
            points=3,
            question_text="Sample A5: Name two causes of the conflict.",
        ),
        [Answer(None, "Model answer: cause one; cause two.", True, 1)],
    ),
    (
        Question(
            topic="Topic A",
            qtype="closed",
            difficulty=4,
            points=2,
            question_text="Sample A6: Identify the correct definition.",
        ),
        [
            Answer(None, "Incorrect definition", False, 1),
            Answer(None, "Correct definition", True, 2),
            Answer(None, "Partially related idea", False, 3),
        ],
    ),
    (
        Question(
            topic="Topic B",
            qtype="closed",
            difficulty=1,
            points=1,
            question_text="Sample B1: Choose the matching term.",
        ),
        [
            Answer(None, "Term X", True, 1),
            Answer(None, "Term Y", False, 2),
            Answer(None, "Term Z", False, 3),
        ],
    ),
    (
        Question(
            topic="Topic B",
            qtype="open",
            difficulty=2,
            points=2,
            question_text="Sample B2: Describe one key feature.",
        ),
        [Answer(None, "Model answer: key feature description.", True, 1)],
    ),
    (
        Question(
            topic="Topic B",
            qtype="closed",
            difficulty=3,
            points=2,
            question_text="Sample B3: Which statement is false?",
        ),
        [
            Answer(None, "True statement one", False, 1),
            Answer(None, "True statement two", False, 2),
            Answer(None, "False statement", True, 3),
            Answer(None, "True statement three", False, 4),
        ],
    ),
    (
        Question(
            topic="Topic B",
            qtype="closed",
            difficulty=4,
            points=3,
            question_text="Sample B4: Select the best conclusion.",
        ),
        [
            Answer(None, "Weak conclusion", False, 1),
            Answer(None, "Best conclusion", True, 2),
            Answer(None, "Unrelated conclusion", False, 3),
        ],
    ),
]


def main():
    db = Database()
    service = QuestionService(db)
    ids = []
    for question, answers in SAMPLES:
        qid = service.add(question, answers)
        ids.append(qid)
        print(f"  #{qid} [{question.topic}] {question.question_text}")
    print(f"Seeded {len(ids)} questions into {db.path}")


if __name__ == "__main__":
    main()
