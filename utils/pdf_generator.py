from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet


def create_pdf(report_text):

    pdf_path = "business_report.pdf"

    doc = SimpleDocTemplate(pdf_path)

    styles = getSampleStyleSheet()

    content = []

    for line in report_text.split("\n"):

        content.append(
            Paragraph(
                line,
                styles["BodyText"]
            )
        )

        content.append(
            Spacer(
                1,
                5
            )
        )

    doc.build(content)

    return pdf_path