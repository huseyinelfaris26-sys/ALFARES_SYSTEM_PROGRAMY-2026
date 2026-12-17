import io
import qrcode
from qrcode.constants import ERROR_CORRECT_H

from app.schemas.agriculture import QRGenerateRequest


def generate_qr_png(payload: QRGenerateRequest) -> bytes:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(payload.content)
    qr.make(fit=True)

    img = qr.make_image(
        fill_color=payload.fill_color,
        back_color=payload.back_color,
    )
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()
