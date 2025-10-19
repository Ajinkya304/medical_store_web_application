import qrcode
import io
import base64
from django.conf import settings

def generate_upi_qr_code(amount: float, order_id: int) -> str:
    """
    Generate a UPI payment QR code as base64 string.

    UPI format: 
    upi://pay?pa=upi_id&pn=name&am=amount&tn=OrderID

    Returns:
        Base64-encoded PNG image string to embed in HTML <img> tag.
    """

    upi_uri = (
        f"upi://pay?"
        f"pa={settings.MERCHANT_UPI_ID}&"
        f"pn={settings.MERCHANT_NAME}&"
        f"am={amount:.2f}&"
        f"tn=Order%20{order_id}"
    )

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(upi_uri)
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white')

    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()

    return f"data:image/png;base64,{img_str}"

from decimal import Decimal
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
import os
from django.conf import settings

def generate_invoice_pdf(order, file_path):
    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    # Pharmacy Name & Logo
    logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'pharmacy_logo.png')
    if os.path.exists(logo_path):
        c.drawImage(logo_path, 40, height - 100, width=80, height=80, mask='auto')
    c.setFont("Helvetica-Bold", 16)
    c.drawString(140, height - 50, "Jotirling Medical Store")
    c.setFont("Helvetica", 10)
    c.drawString(140, height - 65, "123 Main Street, Pune, Maharashtra")
    c.drawString(140, height - 80, "Phone: +91 9876543210 | Email: contact@jotirlingmedical.com")

    # Invoice Title
    c.setFont("Helvetica-Bold", 14)
    c.drawString(250, height - 120, "INVOICE")

    # Invoice Metadata
    c.setFont("Helvetica", 10)
    c.drawString(40, height - 150, f"Invoice No: INV-{order.id}")
    c.drawString(300, height - 150, f"Date: {datetime.now().strftime('%d-%m-%Y')}")

    # Customer Details
    c.drawString(40, height - 170, f"Customer: {order.user.first_name} {order.user.last_name}")
    c.drawString(40, height - 185, f"Address: {order.address}")
    c.drawString(40, height - 200, f"Payment Method: {order.payment_method}")

    # Table Headers
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, height - 230, "Medicine")
    c.drawString(250, height - 230, "Qty")
    c.drawString(300, height - 230, "Price")
    c.drawString(370, height - 230, "Total")

    y = height - 250
    c.setFont("Helvetica", 10)
    subtotal = Decimal("0.00")

    # ✅ Fetch Order Items
    for item in order.items.all():
        c.drawString(40, y, item.medicine.name)
        c.drawString(250, y, str(item.quantity))
        c.drawString(300, y, f"₹{item.price:.2f}")
        total_price = Decimal(item.quantity) * Decimal(item.price)
        c.drawString(370, y, f"₹{total_price:.2f}")
        subtotal += total_price
        y -= 15

    # ✅ GST Calculation using Decimal
    gst_rate = Decimal("0.05")
    gst_amount = subtotal * gst_rate
    grand_total = subtotal + gst_amount

    y -= 20
    c.drawString(300, y, "Subtotal:")
    c.drawString(370, y, f"₹{subtotal:.2f}")
    y -= 15
    c.drawString(300, y, f"GST ({gst_rate * 100}%):")
    c.drawString(370, y, f"₹{gst_amount:.2f}")
    y -= 15
    c.setFont("Helvetica-Bold", 10)
    c.drawString(300, y, "Grand Total:")
    c.drawString(370, y, f"₹{grand_total:.2f}")

    # Footer
    y -= 40
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(40, y, "Thank you for shopping with us!")

    c.showPage()
    c.save()
# pharmacy_app/utils.py
from django.core.mail import send_mail
from django.conf import settings

def send_email(subject, message, recipient_list):
    """
    Sends email to given recipients.
    """
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        recipient_list,
        fail_silently=False,
    )
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile

def generate_qr_code(data, filename="qr_code.png"):
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=filename)
import qrcode
import base64
from io import BytesIO

def generate_prescription_upi_qr_code(upi_id, amount, name="Pharmacy", note="Prescription Payment"):
    upi_url = f"upi://pay?pa={upi_id}&pn={name}&am={amount}&cu=INR&tn={note}"
    qr = qrcode.make(upi_url)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

