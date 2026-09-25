from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from io import BytesIO


def create_pdf(text, filename=None):

    # Create PDF in memory
    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    for line in text.split("\n"):

        if line.strip():
            story.append(
                Paragraph(
                    line.replace("&", "&amp;"),
                    styles["Normal"]
                )
            )

        story.append(Spacer(1, 6))

    pdf.build(story)

    # Return PDF data
    buffer.seek(0)

    return buffer.getvalue()