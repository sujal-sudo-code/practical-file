"""Document generation service for creating practical report Word files."""

import logging
from io import BytesIO
from pathlib import Path
from typing import List, Optional

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph

from .ai_service import GroqClient
from ..models.user_session import StudentData
from ..utils.constants import (
    DOCUMENT_FONT,
    DOCUMENT_FONT_SIZE,
    DOCUMENT_HEADING,
    DOCUMENT_TITLE,
)


logger = logging.getLogger(__name__)


class DocumentGenerationError(Exception):
    """Raised when document generation fails."""


class DocumentGenerator:
    """Generates Word documents for practical reports."""

    TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "temp.docx"
    SECTION_HEADINGS = [
        "Aim:",
        "Objective:",
        "Implementation/Code:",
        "Output:",
        "Learning Outcome:",
    ]

    def __init__(self, ai_service: GroqClient):
        """Initialize document generator with AI service."""
        self.ai_service = ai_service

    def generate_document(
        self,
        student_data: StudentData,
        images: Optional[List[str]] = None,
        learning_outcomes: Optional[List[str]] = None,
    ) -> bytes:
        """
        Generate a practical report document.

        Args:
            student_data: StudentData object with all form fields
            images: List of image file paths for output section
            learning_outcomes: Pre-generated learning outcomes

        Returns:
            Document as bytes

        Raises:
            DocumentGenerationError: If generation fails
        """
        try:
            doc = self._create_base_document()

            code_for_ai = "\n\n".join(student_data.all_codes()) or student_data.code or ""
            if not learning_outcomes:
                learning_outcomes = self.ai_service.generate_learning_outcomes(
                    student_data.aim,
                    code_for_ai,
                )

            self._fill_document(doc, student_data, images or [], learning_outcomes)

            doc_bytes = BytesIO()
            doc.save(doc_bytes)
            doc_bytes.seek(0)

            logger.info("Document generated successfully")
            return doc_bytes.getvalue()

        except Exception as e:
            logger.error(f"Document generation failed: {str(e)}")
            raise DocumentGenerationError(f"Failed to generate document: {str(e)}")

    def _create_base_document(self) -> Document:
        """Create base document structure."""
        try:
            if self.TEMPLATE_PATH.exists():
                logger.info(f"Loading template from {self.TEMPLATE_PATH}")
                return Document(str(self.TEMPLATE_PATH))
        except Exception as e:
            logger.warning(f"Failed to load template: {e}. Creating from scratch.")

        return self._create_fallback_document()

    def _fill_document(
        self,
        doc: Document,
        student_data: StudentData,
        images: List[str],
        learning_outcomes: List[str],
    ) -> None:
        """Fill document with student data, images, and learning outcomes."""
        self._fill_header_info(doc, student_data)
        self._fill_experiment_sections(doc, student_data)
        self._fill_output_section(doc, images)
        self._fill_learning_outcomes_section(doc, learning_outcomes)

    def _fill_header_info(self, doc: Document, student_data: StudentData) -> None:
        """Fill the top summary fields in the template."""
        experiment_text = f"Experiment {student_data.experiment_no}"
        experiment_para = self._replace_paragraph_containing(doc, "Experiment", experiment_text)
        experiment_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        self._replace_paragraph_with_runs(
            doc,
            "Student Name:",
            [
                ("Student Name: ", True),
                (f"{student_data.student_name}        ", False),
                ("UID: ", True),
                (f"{student_data.uid}", False),
            ],
        )
        self._replace_paragraph_with_runs(
            doc,
            "Branch:",
            [
                ("Branch: ", True),
                (f"{student_data.branch}        ", False),
                ("Section/Group: ", True),
                (f"{student_data.section}", False),
            ],
        )
        self._replace_paragraph_with_runs(
            doc,
            "Semester:",
            [
                ("Semester: ", True),
                (f"{student_data.semester}        ", False),
                ("Date of Performance: ", True),
                (f"{student_data.date_of_performance}        ", False),
                ("Subject Name: ", True),
                (f"{student_data.subject_name}        ", False),
                ("Subject Code: ", True),
                (f"{student_data.subject_code}", False),
            ],
        )

    def _fill_experiment_sections(self, doc: Document, student_data: StudentData) -> None:
        """Fill aim, objectives, and code sections."""
        objectives = student_data.all_objectives()
        codes = student_data.all_codes()

        objective_paragraphs = [
            f"{index}. {objective}" if len(objectives) > 1 else objective
            for index, objective in enumerate(objectives, start=1)
        ]

        if len(codes) <= 1:
            code_paragraphs = codes or [student_data.code or ""]
        else:
            code_paragraphs = []
            for index, code_block in enumerate(codes, start=1):
                code_paragraphs.append(f"Code {index}:")
                code_paragraphs.append(code_block)

        self._replace_section_content(doc, "Aim:", [student_data.aim or ""])
        self._replace_section_content(doc, "Objective:", objective_paragraphs)
        self._replace_section_content(doc, "Implementation/Code:", code_paragraphs)

    def _fill_output_section(self, doc: Document, images: List[str]) -> None:
        """Insert output screenshots into the template output section."""
        heading = self._prepare_section(doc, "Output:")
        anchor = heading

        if not images:
            self._insert_paragraph_after(anchor, "")
            return

        for img_path in images:
            if not Path(img_path).exists():
                logger.warning(f"Output image not found: {img_path}")
                continue

            picture_para = self._insert_paragraph_after(anchor, "")
            picture_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            picture_para.add_run().add_picture(img_path, width=Inches(5.5))
            anchor = picture_para
            anchor = self._insert_paragraph_after(anchor, "")
            logger.info(f"Inserted image: {img_path}")

    def _fill_learning_outcomes_section(self, doc: Document, outcomes: List[str]) -> None:
        """Insert learning outcomes into the template."""
        paragraphs = [f"{index}. {outcome}" for index, outcome in enumerate(outcomes, start=1)]
        self._replace_section_content(doc, "Learning Outcome:", paragraphs)

    def _replace_section_content(
        self,
        doc: Document,
        heading_text: str,
        paragraph_texts: List[str],
    ) -> None:
        """Replace all content between a heading and the next section heading."""
        heading = self._prepare_section(doc, heading_text)
        anchor = heading

        for text in paragraph_texts:
            anchor = self._insert_paragraph_after(anchor, text)
            self._set_paragraph_font(anchor, DOCUMENT_FONT, DOCUMENT_FONT_SIZE)

    def _prepare_section(self, doc: Document, heading_text: str) -> Paragraph:
        """Clear placeholder content below a section heading and return the heading paragraph."""
        heading_index = self._find_paragraph_index_containing(doc, heading_text)
        if heading_index is None:
            heading = doc.add_paragraph(heading_text)
            self._set_paragraph_font(heading, DOCUMENT_FONT, DOCUMENT_FONT_SIZE, bold=True)
            return heading

        next_heading_index = self._find_next_section_index(doc, heading_index)
        for paragraph in list(doc.paragraphs[heading_index + 1:next_heading_index])[::-1]:
            self._remove_paragraph(paragraph)

        return doc.paragraphs[heading_index]

    def _replace_paragraph_containing(
        self,
        doc: Document,
        marker: str,
        new_text: str,
    ) -> Paragraph:
        """Replace the first paragraph containing marker text."""
        index = self._find_paragraph_index_containing(doc, marker)
        if index is None:
            paragraph = doc.add_paragraph(new_text)
        else:
            paragraph = doc.paragraphs[index]
            paragraph.text = new_text

        self._set_paragraph_font(paragraph, DOCUMENT_FONT, DOCUMENT_FONT_SIZE)
        return paragraph

    def _replace_paragraph_with_runs(
        self,
        doc: Document,
        marker: str,
        runs_data: List[tuple],
    ) -> Paragraph:
        """Replace the first paragraph containing marker text with formatted runs."""
        index = self._find_paragraph_index_containing(doc, marker)
        if index is None:
            paragraph = doc.add_paragraph()
        else:
            paragraph = doc.paragraphs[index]
            paragraph.text = ""

        for text, bold in runs_data:
            run = paragraph.add_run(text)
            run.bold = bold
            run.font.name = DOCUMENT_FONT
            run.font.size = Pt(DOCUMENT_FONT_SIZE)

        return paragraph

    def _find_paragraph_index_containing(self, doc: Document, marker: str) -> Optional[int]:
        """Return the first paragraph index containing the marker."""
        for index, paragraph in enumerate(doc.paragraphs):
            if marker in paragraph.text:
                return index
        return None

    def _find_next_section_index(self, doc: Document, start_index: int) -> int:
        """Return the paragraph index of the next known section heading."""
        for index in range(start_index + 1, len(doc.paragraphs)):
            text = doc.paragraphs[index].text.strip()
            if text in self.SECTION_HEADINGS:
                return index
        return len(doc.paragraphs)

    def _create_fallback_document(self) -> Document:
        """Create a simple fallback document if the template is unavailable."""
        doc = Document()

        title = doc.add_paragraph(DOCUMENT_TITLE)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._set_paragraph_font(title, DOCUMENT_FONT, DOCUMENT_FONT_SIZE, bold=True)

        heading = doc.add_paragraph(DOCUMENT_HEADING)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._set_paragraph_font(heading, DOCUMENT_FONT, DOCUMENT_FONT_SIZE, bold=True)

        doc.add_paragraph("Student Name:")
        doc.add_paragraph("Branch:")
        doc.add_paragraph("Semester:")
        doc.add_paragraph("Aim:")
        doc.add_paragraph("Objective:")
        doc.add_paragraph("Implementation/Code:")
        doc.add_paragraph("Output:")
        doc.add_paragraph("Learning Outcome:")
        return doc

    @staticmethod
    def _insert_paragraph_after(paragraph: Paragraph, text: str = "") -> Paragraph:
        """Insert a paragraph after the given paragraph."""
        new_p = OxmlElement("w:p")
        paragraph._p.addnext(new_p)
        new_paragraph = Paragraph(new_p, paragraph._parent)
        if text:
            new_paragraph.add_run(text)
        return new_paragraph

    @staticmethod
    def _remove_paragraph(paragraph: Paragraph) -> None:
        """Remove a paragraph from the document."""
        element = paragraph._element
        element.getparent().remove(element)
        paragraph._p = paragraph._element = None

    @staticmethod
    def _set_paragraph_font(
        paragraph: Paragraph,
        font_name: str = DOCUMENT_FONT,
        font_size: int = DOCUMENT_FONT_SIZE,
        bold: bool = False,
        italic: bool = False,
    ) -> None:
        """Set font properties for a paragraph."""
        for run in paragraph.runs:
            run.font.name = font_name
            run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.italic = italic
