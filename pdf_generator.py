
import os
import re
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


# =========================================================
# FONT SETUP
# =========================================================

def setup_fonts():
    """
    Try to use a Unicode font available on Windows.
    Falls back to Helvetica if no suitable font is found.
    """

    regular_fonts = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
    ]

    bold_fonts = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]

    regular_font = None
    bold_font = None

    for path in regular_fonts:
        if os.path.exists(path):
            regular_font = path
            break

    for path in bold_fonts:
        if os.path.exists(path):
            bold_font = path
            break

    if regular_font and bold_font:
        try:
            pdfmetrics.registerFont(
                TTFont("VisionRegular", regular_font)
            )

            pdfmetrics.registerFont(
                TTFont("VisionBold", bold_font)
            )

            return "VisionRegular", "VisionBold"

        except Exception:
            pass

    return "Helvetica", "Helvetica-Bold"


REGULAR_FONT, BOLD_FONT = setup_fonts()


# =========================================================
# TEXT CLEANING
# =========================================================

def clean_text(text):
    """
    Clean AI-generated text before sending it to ReportLab.

    Important:
    - Preserves question numbers.
    - Preserves normal punctuation.
    - Removes broken encoding characters.
    - Removes Markdown/HTML artifacts.
    - Preserves line breaks.
    """

    if text is None:
        return ""

    text = str(text)

    # -----------------------------------------------------
    # NORMALIZE LINE BREAKS
    # -----------------------------------------------------

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # -----------------------------------------------------
    # REMOVE ZERO-WIDTH / INVISIBLE CHARACTERS
    # -----------------------------------------------------

    text = text.replace("\u200b", "")
    text = text.replace("\u200c", "")
    text = text.replace("\u200d", "")
    text = text.replace("\ufeff", "")

    # -----------------------------------------------------
    # FIX COMMON ENCODING / PDF ARTIFACTS
    # -----------------------------------------------------

    replacements = {

        # Replacement characters
        "�": "",

        # Box characters
        "■": "",
        "□": "",
        "▪": "-",
        "▫": "-",

        # Smart quotes
        "“": '"',
        "”": '"',
        "„": '"',

        "‘": "'",
        "’": "'",
        "‚": "'",

        # Dash characters
        "–": "-",
        "—": "-",
        "−": "-",

        # Ellipsis
        "…": "...",

        # Non-breaking space
        "\u00A0": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # -----------------------------------------------------
    # REMOVE MARKDOWN LINKS
    #
    # [Chapter 1](http://example.com)
    #
    # becomes:
    #
    # Chapter 1
    # -----------------------------------------------------

    text = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        text
    )

    # -----------------------------------------------------
    # REMOVE HTML LINE BREAKS
    # -----------------------------------------------------

    text = re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    # -----------------------------------------------------
    # REMOVE HTML TAGS
    # -----------------------------------------------------

    text = re.sub(
        r"<[^>]+>",
        "",
        text
    )

    # -----------------------------------------------------
    # REMOVE MARKDOWN HEADING SYMBOLS
    #
    # ### Introduction
    #
    # becomes:
    #
    # Introduction
    # -----------------------------------------------------

    text = re.sub(
        r"^\s*#{1,6}\s+",
        "",
        text,
        flags=re.MULTILINE
    )

    # -----------------------------------------------------
    # REMOVE MARKDOWN CODE FENCES
    # -----------------------------------------------------

    text = re.sub(
        r"^```.*$",
        "",
        text,
        flags=re.MULTILINE
    )

    # -----------------------------------------------------
    # CLEAN MARKDOWN HORIZONTAL LINES
    # -----------------------------------------------------

    text = re.sub(
        r"^\s*[-*_]{3,}\s*$",
        "",
        text,
        flags=re.MULTILINE
    )

    # -----------------------------------------------------
    # REMOVE TRAILING SPACES
    # -----------------------------------------------------

    lines = []

    for line in text.split("\n"):

        # Replace tabs with spaces
        line = line.replace("\t", " ")

        # Remove excessive spaces
        line = re.sub(
            r" {2,}",
            " ",
            line
        )

        # Remove spaces around lines
        line = line.strip()

        lines.append(line)

    text = "\n".join(lines)

    # -----------------------------------------------------
    # REMOVE EXCESSIVE EMPTY LINES
    # -----------------------------------------------------

    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


# =========================================================
# ESCAPE TEXT FOR REPORTLAB
# =========================================================

def escape_pdf_text(text):
    """
    Escape HTML-sensitive characters for ReportLab.
    """

    if text is None:
        return ""

    text = str(text)

    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")

    return text


# =========================================================
# INLINE MARKDOWN FORMAT
# =========================================================

def format_inline(text):
    """
    Convert simple Markdown formatting into ReportLab markup.
    """

    if text is None:
        return ""

    text = str(text)

    # -----------------------------------------------------
    # Clean first
    # -----------------------------------------------------

    text = clean_text(text)

    if not text:
        return ""

    # -----------------------------------------------------
    # Escape HTML
    # -----------------------------------------------------

    text = escape_pdf_text(text)

    # -----------------------------------------------------
    # BOLD
    #
    # **important**
    # -----------------------------------------------------

    text = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        text
    )

    # -----------------------------------------------------
    # ITALIC
    #
    # *important*
    # -----------------------------------------------------

    text = re.sub(
        r"(?<!\*)\*([^*\n]+?)\*(?!\*)",
        r"<i>\1</i>",
        text
    )

    # -----------------------------------------------------
    # INLINE CODE
    #
    # `code`
    # -----------------------------------------------------

    text = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier">\1</font>',
        text
    )

    return text


# =========================================================
# TABLE DETECTION
# =========================================================

def is_table_separator(line):
    """
    Check whether a line is a Markdown table separator.

    Example:

    |---|---|---|
    """

    if "|" not in line:
        return False

    parts = [
        part.strip()
        for part in line.strip().strip("|").split("|")
    ]

    if not parts:
        return False

    return all(
        re.fullmatch(r":?-{3,}:?", part)
        for part in parts
    )


# =========================================================
# PARSE MARKDOWN TABLE
# =========================================================

def parse_markdown_table(lines, start_index):
    """
    Parse a Markdown table.

    Returns:
        (rows, next_index)
    """

    if start_index + 1 >= len(lines):
        return None, start_index

    header = lines[start_index].strip()
    separator = lines[start_index + 1].strip()

    if "|" not in header:
        return None, start_index

    if not is_table_separator(separator):
        return None, start_index

    table_lines = [header]

    i = start_index + 2

    while i < len(lines):

        current = lines[i].strip()

        if not current:
            break

        if "|" not in current:
            break

        table_lines.append(current)

        i += 1

    rows = []

    for line in table_lines:

        line = line.strip()

        if line.startswith("|"):
            line = line[1:]

        if line.endswith("|"):
            line = line[:-1]

        cells = [
            cell.strip()
            for cell in line.split("|")
        ]

        rows.append(cells)

    if not rows:
        return None, start_index

    return rows, i


# =========================================================
# PAGE FOOTER
# =========================================================

def add_page_number(canvas, doc):
    """
    Add professional footer and page number.
    """

    canvas.saveState()

    width, height = A4

    # -----------------------------------------------------
    # Footer line
    # -----------------------------------------------------

    canvas.setStrokeColor(
        colors.HexColor("#D9DDE7")
    )

    canvas.setLineWidth(0.5)

    canvas.line(
        20 * mm,
        15 * mm,
        width - 20 * mm,
        15 * mm
    )

    # -----------------------------------------------------
    # Footer text
    # -----------------------------------------------------

    canvas.setFont(
        REGULAR_FONT,
        8
    )

    canvas.setFillColor(
        colors.HexColor("#667085")
    )

    canvas.drawString(
        20 * mm,
        9 * mm,
        "VisionAI | AI Subject Guide & Question Bank"
    )

    canvas.drawRightString(
        width - 20 * mm,
        9 * mm,
        f"Page {doc.page}"
    )

    canvas.restoreState()


# =========================================================
# CREATE PDF
# =========================================================

def create_pdf(text, filename=None):
    """
    Create a professional PDF from AI-generated content.

    Parameters:
        text     : AI-generated content.
        filename : Optional filename kept for compatibility.

    Returns:
        PDF data as bytes.
    """

    # =====================================================
    # BUFFER
    # =====================================================

    buffer = BytesIO()

    # =====================================================
    # PDF DOCUMENT
    # =====================================================

    pdf = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,

        title="VisionAI - AI Subject Guide & Question Bank",

        author="VisionAI"
    )

    # =====================================================
    # STYLES
    # =====================================================

    styles = getSampleStyleSheet()

    # -----------------------------------------------------
    # TITLE
    # -----------------------------------------------------

    title_style = ParagraphStyle(

        "VisionTitle",

        parent=styles["Title"],

        fontName=BOLD_FONT,

        fontSize=21,

        leading=26,

        alignment=TA_CENTER,

        textColor=colors.HexColor("#172033"),

        spaceAfter=6
    )

    # -----------------------------------------------------
    # SUBTITLE
    # -----------------------------------------------------

    subtitle_style = ParagraphStyle(

        "VisionSubtitle",

        parent=styles["Normal"],

        fontName=REGULAR_FONT,

        fontSize=10,

        leading=14,

        alignment=TA_CENTER,

        textColor=colors.HexColor("#667085"),

        spaceAfter=18
    )

    # -----------------------------------------------------
    # H1
    # -----------------------------------------------------

    h1_style = ParagraphStyle(

        "VisionH1",

        parent=styles["Heading1"],

        fontName=BOLD_FONT,

        fontSize=16,

        leading=21,

        textColor=colors.HexColor("#172033"),

        spaceBefore=14,

        spaceAfter=8,

        keepWithNext=True
    )

    # -----------------------------------------------------
    # H2
    # -----------------------------------------------------

    h2_style = ParagraphStyle(

        "VisionH2",

        parent=styles["Heading2"],

        fontName=BOLD_FONT,

        fontSize=13,

        leading=17,

        textColor=colors.HexColor("#344054"),

        spaceBefore=10,

        spaceAfter=6,

        keepWithNext=True
    )

    # -----------------------------------------------------
    # H3
    # -----------------------------------------------------

    h3_style = ParagraphStyle(

        "VisionH3",

        parent=styles["Heading3"],

        fontName=BOLD_FONT,

        fontSize=11,

        leading=15,

        textColor=colors.HexColor("#475467"),

        spaceBefore=8,

        spaceAfter=4,

        keepWithNext=True
    )

    # -----------------------------------------------------
    # NORMAL
    # -----------------------------------------------------

    normal_style = ParagraphStyle(

        "VisionNormal",

        parent=styles["Normal"],

        fontName=REGULAR_FONT,

        fontSize=10,

        leading=15,

        textColor=colors.HexColor("#202733"),

        alignment=TA_LEFT,

        spaceAfter=6
    )

    # -----------------------------------------------------
    # QUESTION
    # -----------------------------------------------------

    question_style = ParagraphStyle(

        "VisionQuestion",

        parent=normal_style,

        fontName=BOLD_FONT,

        fontSize=10.5,

        leading=15,

        textColor=colors.HexColor("#172033"),

        spaceBefore=7,

        spaceAfter=5,

        keepWithNext=True
    )

    # -----------------------------------------------------
    # OPTION
    # -----------------------------------------------------

    option_style = ParagraphStyle(

        "VisionOption",

        parent=normal_style,

        leftIndent=14,

        spaceAfter=3
    )

    # -----------------------------------------------------
    # ANSWER
    # -----------------------------------------------------

    answer_style = ParagraphStyle(

        "VisionAnswer",

        parent=normal_style,

        fontName=BOLD_FONT,

        textColor=colors.HexColor("#185C37"),

        spaceBefore=3,

        spaceAfter=5,

        keepWithNext=True
    )

    # -----------------------------------------------------
    # EXPLANATION
    # -----------------------------------------------------

    explanation_style = ParagraphStyle(

        "VisionExplanation",

        parent=normal_style,

        leftIndent=10,

        textColor=colors.HexColor("#475467"),

        spaceAfter=8
    )

    # -----------------------------------------------------
    # BULLET
    # -----------------------------------------------------

    bullet_style = ParagraphStyle(

        "VisionBullet",

        parent=normal_style,

        leftIndent=16,

        firstLineIndent=-9,

        spaceAfter=4
    )

    # -----------------------------------------------------
    # SMALL
    # -----------------------------------------------------

    small_style = ParagraphStyle(

        "VisionSmall",

        parent=normal_style,

        fontSize=8.5,

        leading=12,

        spaceAfter=3
    )

    # =====================================================
    # STORY
    # =====================================================

    story = []

    cleaned_content = clean_text(text)

    if not cleaned_content:

        cleaned_content = "No content was generated."

    lines = cleaned_content.split("\n")

    # =====================================================
    # PDF TITLE
    # =====================================================

    story.append(
        Paragraph(
            "VisionAI",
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
    # PROCESS CONTENT
    # =====================================================

    i = 0

    while i < len(lines):

        raw_line = lines[i]

        line = raw_line.strip()

        # -------------------------------------------------
        # EMPTY LINE
        # -------------------------------------------------

        if not line:

            story.append(
                Spacer(1, 4)
            )

            i += 1

            continue

        # -------------------------------------------------
        # MARKDOWN TABLE
        # -------------------------------------------------

        table_rows, next_index = parse_markdown_table(
            lines,
            i
        )

        if table_rows:

            formatted_rows = []

            for row_index, row in enumerate(table_rows):

                formatted_row = []

                for cell in row:

                    cell_text = format_inline(cell)

                    if row_index == 0:

                        cell_paragraph = Paragraph(
                            f"<b>{cell_text}</b>",
                            small_style
                        )

                    else:

                        cell_paragraph = Paragraph(
                            cell_text,
                            small_style
                        )

                    formatted_row.append(
                        cell_paragraph
                    )

                formatted_rows.append(
                    formatted_row
                )

            # -------------------------------------------------
            # Make rows equal length
            # -------------------------------------------------

            column_count = max(
                len(row)
                for row in formatted_rows
            )

            for row in formatted_rows:

                while len(row) < column_count:

                    row.append(
                        Paragraph(
                            "",
                            small_style
                        )
                    )

            # -------------------------------------------------
            # TABLE
            # -------------------------------------------------

            table = Table(
                formatted_rows,
                repeatRows=1,
                hAlign="LEFT"
            )

            table.setStyle(
                TableStyle([

                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#EEF2F6")
                    ),

                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#172033")
                    ),

                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#D9DDE7")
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
                        6
                    ),

                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6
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
                    ),

                ])
            )

            story.append(
                Spacer(1, 5)
            )

            story.append(table)

            story.append(
                Spacer(1, 8)
            )

            i = next_index

            continue

        # =================================================
        # HEADINGS
        # =================================================

        if re.match(r"^#\s+", raw_line):

            heading = re.sub(
                r"^#\s+",
                "",
                raw_line
            )

            story.append(
                Paragraph(
                    format_inline(heading),
                    h1_style
                )
            )

            i += 1

            continue

        if re.match(r"^##\s+", raw_line):

            heading = re.sub(
                r"^##\s+",
                "",
                raw_line
            )

            story.append(
                Paragraph(
                    format_inline(heading),
                    h2_style
                )
            )

            i += 1

            continue

        if re.match(r"^#{3,6}\s+", raw_line):

            heading = re.sub(
                r"^#{3,6}\s+",
                "",
                raw_line
            )

            story.append(
                Paragraph(
                    format_inline(heading),
                    h3_style
                )
            )

            i += 1

            continue

        # =================================================
        # QUESTION LINES
        # =================================================

        if re.match(
            r"^\d+[\.\)]\s+",
            line
        ):

            story.append(
                Paragraph(
                    format_inline(line),
                    question_style
                )
            )

            i += 1

            continue

        # =================================================
        # OPTIONS
        # =================================================

        if re.match(
            r"^[A-Da-d][\.\)]\s+",
            line
        ):

            story.append(
                Paragraph(
                    format_inline(line),
                    option_style
                )
            )

            i += 1

            continue

        # =================================================
        # BULLETS
        # =================================================

        if re.match(
            r"^[-*•]\s+",
            line
        ):

            bullet_text = re.sub(
                r"^[-*•]\s+",
                "",
                line
            )

            story.append(
                Paragraph(
                    "• " + format_inline(bullet_text),
                    bullet_style
                )
            )

            i += 1

            continue

        # =================================================
        # ANSWER
        # =================================================

        if re.match(
            r"^(answer|correct answer)\s*:",
            line,
            flags=re.IGNORECASE
        ):

            story.append(
                Paragraph(
                    format_inline(line),
                    answer_style
                )
            )

            i += 1

            continue

        # =================================================
        # EXPLANATION
        # =================================================

        if re.match(
            r"^explanation\s*:",
            line,
            flags=re.IGNORECASE
        ):

            story.append(
                Paragraph(
                    format_inline(line),
                    explanation_style
                )
            )

            i += 1

            continue

        # =================================================
        # NORMAL TEXT
        # =================================================

        story.append(
            Paragraph(
                format_inline(line),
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

    # =====================================================
    # RETURN PDF BYTES
    # =====================================================

    buffer.seek(0)

    return buffer.getvalue()

