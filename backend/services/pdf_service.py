from reportlab.pdfgen import canvas

def generate_report(
    file_path
):

    pdf = canvas.Canvas(
        file_path
    )

    pdf.drawString(
        100,
        800,
        "ALFARES SMART AGRICULTURE"
    )

    pdf.save()
