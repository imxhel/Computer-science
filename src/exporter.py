from pathlib import Path

from fpdf import FPDF

_FONT_REGULAR = Path(r"C:\Windows\Fonts\arial.ttf")
_FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")


class _QuizPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=18)
        if _FONT_REGULAR.exists():
            self.add_font("App", "", str(_FONT_REGULAR))
            self.add_font("App", "B", str(_FONT_BOLD if _FONT_BOLD.exists() else _FONT_REGULAR))
            self._family = "App"
        else:
            self._family = "Helvetica"

    def write_heading(self, title, subtitle):
        self.add_page()
        self.set_x(self.l_margin)
        self.set_font(self._family, "B", 16)
        self.multi_cell(self.epw, 8, title)
        self.ln(2)
        self.set_x(self.l_margin)
        self.set_font(self._family, "", 11)
        self.multi_cell(self.epw, 6, subtitle)
        self.ln(6)

    def write_body_line(self, text, bold=False):
        self.set_x(self.l_margin)
        self.set_font(self._family, "B" if bold else "", 11)
        self.multi_cell(self.epw, 6, text)


class Exporter:
    def export_quiz_pdf(self, quiz, questions, answers_by_qid, path):
        pdf = _QuizPDF()
        pdf.write_heading(quiz.title, f"Group: {quiz.group_label or '-'}")
        pdf.write_body_line(f"Total points: {sum(q.points for q in questions)}")
        pdf.ln(4)
        for i, question in enumerate(questions, start=1):
            pdf.write_body_line(
                f"{i}. ({question.points} pkt) {question.question_text}",
                bold=True,
            )
            if question.qtype == "closed" and question.id is not None:
                for answer in answers_by_qid.get(question.id, []):
                    label = chr(ord("a") + answer.position - 1)
                    pdf.write_body_line(f"   {label}) {answer.answer_text}")
            else:
                pdf.write_body_line("   ................................................")
                pdf.write_body_line("   ................................................")
            pdf.ln(3)
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(out))
        return out

    def export_answer_key_pdf(self, quiz, questions, answers_by_qid, path):
        pdf = _QuizPDF()
        pdf.write_heading(f"{quiz.title} - Answer key", f"Group: {quiz.group_label or '-'}")
        for i, question in enumerate(questions, start=1):
            pdf.write_body_line(f"{i}. {question.question_text}", bold=True)
            if question.id is None:
                continue
            correct = [a for a in answers_by_qid.get(question.id, []) if a.is_correct]
            if not correct:
                pdf.write_body_line("   (no correct answer stored)")
            else:
                for answer in correct:
                    pdf.write_body_line(f"   -> {answer.answer_text}")
            pdf.ln(3)
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(out))
        return out
