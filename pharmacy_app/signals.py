from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order, OrderItem, Medicine, Prescription, PrescriptionMedicine

# ---------- Stock Deduction for Orders ----------
@receiver(post_save, sender=Order)
def update_medicine_stock(sender, instance, created, **kwargs):
    if created:  # Only for new orders
        order_items = OrderItem.objects.filter(order=instance)
        for item in order_items:
            medicine = item.medicine
            if medicine.stock >= item.quantity:
                medicine.stock -= item.quantity
                if medicine.stock == 0:
                    medicine.available = False
                medicine.save()
            else:
                # Optional: handle insufficient stock case
                pass

# ---------- Prescription Billing Calculation ----------
@receiver(post_save, sender=Prescription)
def calculate_prescription_total(sender, instance, created, **kwargs):
    if instance.status == 'Confirmed':  # Only calculate for confirmed prescriptions
        total = 0
        prescription_medicines = PrescriptionMedicine.objects.filter(prescription=instance)
        for pm in prescription_medicines:
            total += pm.medicine.price * pm.quantity
        instance.total_amount = total
        instance.save()
# pharmacy_app/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Prescription


@receiver(post_save, sender=Prescription)
def send_prescription_status_email(sender, instance, created, **kwargs):
    """
    Send an email to the user whenever the prescription status or payment changes.
    """
    user = instance.user
    if not user:
        return  # safety check

    # Subject + message
    subject = f"Prescription #{instance.id} Status Update"
    message_lines = [f"Hello {user.username},"]

    # Prescription status
    if hasattr(instance, "status") and instance.status:
        message_lines.append(f"Your prescription status is now: {instance.status.title()}.")

    # Payment info
    if hasattr(instance, "payment_status") and instance.payment_status:
        message_lines.append(f"Payment Status: {instance.payment_status.title()}.")

        if instance.payment_status.lower() == "paid":
            message_lines.append("✅ We have received your payment successfully.")

    if hasattr(instance, "total_amount") and instance.total_amount:
        message_lines.append(f"Total Amount: ₹{instance.total_amount}")

    message = "\n".join(message_lines)

    # Send email
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

DEFAULT_FROM_EMAIL = "ajinkyachavan5405@gmial.com"
SITE_URL = "http://127.0.0.1:8000"  # or your production domain
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order, OrderItem

@receiver(post_save, sender=Order)
def create_order_items(sender, instance, created, **kwargs):
    if created and instance.prescription:
        for med in instance.prescription.medicines.all():
            OrderItem.objects.create(
                order=instance,
                medicine=med,
                quantity=med.quantity,
                price=med.price
            )

            
# pharmacy_app/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Prescription, Order, OrderItem

@receiver(post_save, sender=Prescription)
def create_order_for_prescription(sender, instance, created, **kwargs):
    if created:
        # Create order for new prescription
        order = Order.objects.create(
            prescription=instance,
            user=instance.user,
            payment_status='pending',
            payment_method='COD'  # default
        )

        # Create OrderItems from PrescriptionMedicine
        for pm in instance.medicines.all():
            if pm.medicine:  # only create if medicine exists
                OrderItem.objects.create(
                    order=order,
                    medicine=pm.medicine,
                    quantity=pm.quantity,
                    price=pm.price
                )
