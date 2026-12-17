import io
from datetime import datetime
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.core.config import settings


def ar(text: str) -> str:
    """إعادة تشكيل النص العربي وضبط اتجاهه من اليمين إلى اليسار."""
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)


def _register_arabic_font() -> str:
    font_path = settings.font_path
    if font_path.exists():
        pdfmetrics.registerFont(TTFont("AlFaresArabic", str(font_path)))
        return "AlFaresArabic"
    # خط احتياطي إذا لم يتوفر ملف TTF
    return "Helvetica"


def build_farm_report_pdf(
    farm_name: str,
    crop: str,
    area_donums: float,
    weather_summary: str,
    recommendations: list[str],
) -> bytes:
    buffer = io.BytesIO()
    font_name = _register_arabic_font()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ArabicTitle",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=18,
        leading=24,
        alignment=2,  # RIGHT
        textColor=colors.HexColor("#1B5E20"),
    )
    body_style = ParagraphStyle(
        "ArabicBody",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=12,
        leading=18,
        alignment=2,
    )

    story = [
        Paragraph(ar(f"تقرير المزرعة الذكية — {farm_name}"), title_style),
        Paragraph(ar(f"تاريخ التقرير: {datetime.now():%Y-%m-%d %H:%M}"), body_style),
        Spacer(1, 0.6 * cm),
    ]

    data = [
        [ar("البيان"), ar("القيمة")],
        [ar("المحصول"), ar(crop)],
        [ar("المساحة (دونم)"), ar(f"{area_donums:.2f}")],
        [ar("ملخص الطقس"), ar(weather_summary)],
    ]

    table = Table(data, colWidths=[5 * cm, 11 * cm])
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font_name),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([table, Spacer(1, 0.7 * cm)])

    story.append(Paragraph(ar("التوصيات الزراعية:"), title_style))
    for idx, rec in enumerate(recommendations, start=1):
        story.append(Paragraph(ar(f"{idx}. {rec}"), body_style))
        story.append(Spacer(1, 0.2 * cm))

    doc.build(story)
    return buffer.getvalue()
