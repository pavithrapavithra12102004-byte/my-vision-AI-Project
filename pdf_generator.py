
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER

from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

from io import BytesIO

import re
import os
import html


# =========================================================
# FONT SETUP
# =========================================================

font_candidates = [
    (r"C:\Windows\Fonts\arial.ttf",
     r"C:\Windows\Fonts\arialbd.ttf"),

    (r"C:\Windows\Fonts\segoeui.ttf",
     r"C:\Windows\Fonts\segoeuib.ttf")
]

NORMAL_FONT = "Helvetica"
BOLD_FONT = "Helvetica-Bold"

for normal_path, bold_path in font_candidates:

    if os.path.exists(normal_path):

        try:

            pdfmetrics.registerFont(
                TTFont("VisionFont", normal_path)
            )

            if os.path.exists(bold_path):

                pdfmetrics.registerFont(
                    TTFont("VisionFontBold", bold_path)
                )

                NORMAL_FONT = "VisionFont"
                BOLD_FONT = "VisionFontBold"

            else:

                NORMAL_FONT = "VisionFont"
                BOLD_FONT = "VisionFont"

            break

        except Exception:
            pass


# =========================================================
# PAGE NUMBER
# =========================================================

def add_page_number(canvas, doc):

    canvas.saveState()

    canvas.setFont(NORMAL_FONT, 8)

    canvas.drawCentredString(
        A4[0] / 2,
        20,
        f"VisionAI - Page {doc.page}"
    )

    canvas.restoreState()


# =========================================================
# CLEAN TEXT
# =========================================================

def clean_text(text):

    if not text:
        return ""

    # Convert HTML line breaks to actual newlines
    text = re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    # Remove other unwanted HTML tags
    text = re.sub(
        r"</?(?!b>|/b>|i>|/i>)[^>]+>",
        "",
        text
    )

    # Convert HTML entities
    text = html.unescape(text)

    # Remove Markdown bold markers
    text = text.replace("**", "")

    # Remove Markdown italic markers
    text = text.replace("__", "")

    # Remove code markers
    text = text.replace("`", "")

    # Fix characters that commonly appear as squares
    replacements = {
        "■": "-",
        "□": "-",
        "�": "",
        "–": "-",
        "—": "-",
        "→": "->",
        "←": "<-",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
        "•": "-",
        "…": "..."
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text.strip()


# =========================================================
# FORMAT TEXT FOR REPORTLAB
# =========================================================

def format_text(text, bold=False):

    text = clean_text(text)

    if not text:
        return ""

    # Escape XML characters
    text = (
        text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    if bold:
        text = f"<b>{text}</b>"

    return text


# =========================================================
# TABLE DETECTION
# =========================================================

def is_table_separator(line):

    line = line.strip()

    if "|" not in line:
        return False

    cells = line.strip("|").split("|")

    for cell in cells:

        cell = cell.strip()

        if not re.fullmatch(r":?-+:?", cell):
            return False

    return True


# =========================================================
# CREATE PDF
# =========================================================

def create_pdf(text, filename=None):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,

        rightMargin=45,
        leftMargin=45,

        topMargin=45,
        bottomMargin=40
    )

    # =====================================================
    # STYLES
    # =====================================================

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "VisionTitle",
        parent=styles["Title"],
        fontName=BOLD_FONT,
        fontSize=18,
        leading=22,
        alignment=TA_CENTER,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        "VisionSubtitle",
        parent=styles["Normal"],
        fontName=BOLD_FONT,
        fontSize=11,
        leading=15,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "VisionHeading",
        parent=styles["Heading2"],
        fontName=BOLD_FONT,
        fontSize=13,
        leading=17,
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        "VisionNormal",
        parent=styles["Normal"],
        fontName=NORMAL_FONT,
        fontSize=10,
        leading=15,
        spaceAfter=6
    )

    question_style = ParagraphStyle(
        "VisionQuestion",
        parent=styles["Normal"],
        fontName=NORMAL_FONT,
        fontSize=10,
        leading=15,
        leftIndent=5,
        spaceAfter=7
    )

    option_style = ParagraphStyle(
        "VisionOption",
        parent=styles["Normal"],
        fontName=NORMAL_FONT,
        fontSize=10,
        leading=14,
        leftIndent=20,
        spaceAfter=3
    )

    answer_style = ParagraphStyle(
        "VisionAnswer",
        parent=styles["Normal"],
        fontName=BOLD_FONT,
        fontSize=10,
        leading=15,
        leftIndent=5,
        spaceBefore=4,
        spaceAfter=5
    )

    explanation_style = ParagraphStyle(
        "VisionExplanation",
        parent=styles["Normal"],
        fontName=NORMAL_FONT,
        fontSize=9.5,
        leading=14,
        leftIndent=5,
        spaceAfter=8
    )

    # =====================================================
    # STORY
    # =====================================================

    story = []

    story.append(
        Paragraph(
            "VISIONAI",
            title_style
        )
    )

    story.append(
        Paragraph(
            "AI Subject Guide & Question Bank",
            subtitle_style
        )
    )

    # =====================================================
    # PROCESS TEXT
    # =====================================================

    # Normalize HTML line breaks BEFORE splitting
    text = re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    lines = text.splitlines()

    i = 0

    while i < len(lines):

        line = lines[i].strip()

        # -------------------------------------------------
        # Empty line
        # -------------------------------------------------

        if not line:

            story.append(
                Spacer(1, 5)
            )

            i += 1
            continue

        # -------------------------------------------------
        # Markdown table
        # -------------------------------------------------

        if (
            "|" in line
            and i + 1 < len(lines)
            and is_table_separator(lines[i + 1])
        ):

            table_data = []

            # Header
            header_cells = [
                cell.strip()
                for cell in line.strip("|").split("|")
            ]

            table_data.append([
                Paragraph(
                    format_text(cell, bold=True),
                    ParagraphStyle(
                        "TableHeader",
                        fontName=BOLD_FONT,
                        fontSize=8,
                        leading=11
                    )
                )
                for cell in header_cells
            ])

            i += 2

            # Rows
            while i < len(lines):

                row_line = lines[i].strip()

                if "|" not in row_line:
                    break

                cells = [
                    cell.strip()
                    for cell in row_line.strip("|").split("|")
                ]

                table_data.append([
                    Paragraph(
                        format_text(cell),
                        ParagraphStyle(
                            "TableCell",
                            fontName=NORMAL_FONT,
                            fontSize=8,
                            leading=11
                        )
                    )
                    for cell in cells
                ])

                i += 1

            # Create table
            if table_data:

                column_count = len(table_data[0])

                if column_count == 5:

                    col_widths = [
                        25,
                        165,
                        125,
                        65,
                        100
                    ]

                elif column_count == 4:

                    col_widths = [
                        30,
                        210,
                        110,
                        90
                    ]

                else:

                    available_width = 502

                    col_widths = [
                        available_width / column_count
                    ] * column_count

                table = Table(
                    table_data,
                    repeatRows=1,
                    colWidths=col_widths
                )

                table.setStyle(
                    TableStyle([

                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.HexColor("#E8ECF4")
                        ),

                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            colors.grey
                        ),

                        (
                            "VALIGN",
                            (0, 0),
                            (-1, -1),
                            "TOP"
                        ),

                        (
                            "LEFTPADDING",
                            (0, 0),
                            (-1, -1),
                            5
                        ),

                        (
                            "RIGHTPADDING",
                            (0, 0),
                            (-1, -1),
                            5
                        ),

                        (
                            "TOPPADDING",
                            (0, 0),
                            (-1, -1),
                            5
                        ),

                        (
                            "BOTTOMPADDING",
                            (0, 0),
                            (-1, -1),
                            5
                        )
                    ])
                )

                story.append(table)

                story.append(
                    Spacer(1, 12)
                )

            continue

        # -------------------------------------------------
        # Clean current line
        # -------------------------------------------------

        clean_line = clean_text(line)

        if not clean_line:

            i += 1
            continue

        # -------------------------------------------------
        # Heading detection
        # -------------------------------------------------

        heading_keywords = [
            "section a",
            "section b",
            "section c",
            "2-mark questions",
            "5-mark questions",
            "10-mark questions",
            "multiple-choice questions",
            "multiple choice questions",
            "mcqs",
            "question paper",
            "subject guide",
            "bloom's taxonomy",
            "remember",
            "understand",
            "apply",
            "analyze",
            "evaluate",
            "create",
            "correct answer",
            "explanation"
        ]

        if any(
            keyword in clean_line.lower()
            for keyword in heading_keywords
        ):

            story.append(
                Paragraph(
                    format_text(clean_line, bold=True),
                    heading_style
                )
            )

            i += 1
            continue

        # -------------------------------------------------
        # Numbered question
        # -------------------------------------------------

        if re.match(
            r"^\d+[\.\)]\s+",
            clean_line
        ):

            story.append(
                Paragraph(
                    format_text(clean_line),
                    question_style
                )
            )

            i += 1
            continue

        # -------------------------------------------------
        # MCQ options
        # -------------------------------------------------

        if re.match(
            r"^[A-Da-d][\.\)]\s+",
            clean_line
        ):

            story.append(
                Paragraph(
                    format_text(clean_line),
                    option_style
                )
            )

            i += 1
            continue

        # -------------------------------------------------
        # Correct Answer
        # -------------------------------------------------

        if clean_line.lower().startswith(
            "correct answer"
        ):

            story.append(
                Paragraph(
                    format_text(clean_line, bold=True),
                    answer_style
                )
            )

            i += 1
            continue

        # -------------------------------------------------
        # Explanation
        # -------------------------------------------------

        if clean_line.lower().startswith(
            "explanation"
        ):

            story.append(
                Paragraph(
                    format_text(clean_line, bold=True),
                    explanation_style
                )
            )

            i += 1
            continue

        # -------------------------------------------------
        # Bullet point
        # -------------------------------------------------

        if clean_line.startswith("- "):

            clean_line = clean_line[2:].strip()

            story.append(
                Paragraph(
                    format_text("- " + clean_line),
                    normal_style
                )
            )

            i += 1
            continue

        # -------------------------------------------------
        # Normal paragraph
        # -------------------------------------------------

        story.append(
            Paragraph(
                format_text(clean_line),
                normal_style
            )
        )

        i += 1

    # =====================================================
    # BUILD PDF
    # =====================================================

    pdf.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()

