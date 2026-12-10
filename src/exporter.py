"""Export printable quiz sheets and answer keys as text files."""

from __future__ import annotations

from pathlib import Path

from src.question.model import Answer, Question
from src.quiz.model import Quiz


class Exporter:
    def export_quiz_txt(
        self,
        quiz: Quiz,
        questions: list[Question],
        answers_by_qid: dict[int, list[Answer]],
        path: str | Path,
    ) -> Path:
        lines = [
            quiz.title,
            f"Group: {quiz.group_label or '-'}",
            "",
        ]
        for i, question in enumerate(questions, start=1):
            lines.append(f"{i}. ({question.points} pkt) {question.question_text}")
            if question.qtype == "closed" and question.id is not None:
                for answer in answers_by_qid.get(question.id, []):
                    label = chr(ord("a") + answer.position - 1)
                    lines.append(f"   {label}) {answer.answer_text}")
            else:
                lines.append("   ................................................")
            lines.append("")

        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines), encoding="utf-8")
        return out

    def export_answer_key_txt(
        self,
        quiz: Quiz,
        questions: list[Question],
        answers_by_qid: dict[int, list[Answer]],
        path: str | Path,
    ) -> Path:
        lines = [
            f"{quiz.title} - Answer key",
            f"Group: {quiz.group_label or '-'}",
            "",
        ]
        for i, question in enumerate(questions, start=1):
            lines.append(f"{i}. {question.question_text}")
            if question.id is None:
                continue
            correct = [
                a for a in answers_by_qid.get(question.id, []) if a.is_correct
            ]
            if not correct:
                lines.append("   (no correct answer stored)")
            else:
                for answer in correct:
                    lines.append(f"   → {answer.answer_text}")
            lines.append("")

        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines), encoding="utf-8")
        return out
