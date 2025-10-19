from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal

# Gender choices for UserProfile
GENDER_CHOICES = [
    ('Male', 'Male'),
    ('Female', 'Female'),
    ('Other', 'Other'),
]

# User Profile
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    date_of_birth = models.DateField()

    def __str__(self):
        return self.user.username

# Medicine Categories
class Category(models.Model):
    name = models.CharField(max_length=100)
    active = models.BooleanField(default=True)
    

    def __str__(self):
        return self.name

# Medicine Details
from decimal import Decimal
from django.db import models

class Medicine(models.Model):
    # existing fields
    name = models.CharField(max_length=200)
    category = models.ForeignKey("Category", on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="medicines/", blank=True, null=True)
    available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    @property
    def discounted_price(self):
        from .models import Discount
        discount = Discount.objects.filter(active=True).first()
        if discount:
            if discount.discount_type == "percentage":
                return self.price * (Decimal("1.0") - Decimal(discount.value) / Decimal("100"))
            elif discount.discount_type == "flat":
                return max(self.price - Decimal(discount.value), Decimal("0"))
        return self.price


    

# Cart Model
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.user.username} - {self.medicine.name} (x{self.quantity})"

# CartItem (optional, keeps old code compatible)
class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.medicine.name} x {self.quantity}"
class Prescription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to="prescriptions/")
    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("reviewed", "Reviewed by Admin"),
            ("waiting_user", "Waiting for User Confirmation"),
            ("rejected", "Rejected"),
            ("confirmed", "Confirmed"),
        ],
        default="pending",
    )
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    admin_note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def calculated_total_amount(self):
        """Sum total from PrescriptionMedicine using manual price"""
        return sum(pm.price * pm.quantity for pm in self.medicines.all())

    def __str__(self):
        return f"Prescription #{self.id} - {self.user.username}"


from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal

class Order(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ("COD", "Cash on Delivery"),
        ("Online", "Online Payment"),
    ]
    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("failed", "Failed"),
    ]
    DELIVERY_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prescription = models.ForeignKey(
        "Prescription", related_name="orders",
        on_delete=models.CASCADE, null=True, blank=True
    )
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, null=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="pending")
    delivery_status = models.CharField(max_length=20, choices=DELIVERY_STATUS_CHOICES, default="pending")
    address = models.TextField(blank=True, null=True)

    # Invoice & QR
    invoice_pdf = models.FileField(upload_to="invoices/", blank=True, null=True)
    qr_code = models.ImageField(upload_to="qr_codes/", blank=True, null=True)

    # Payment tracking
    transaction_id = models.CharField(max_length=100, blank=True, null=True, help_text="Payment gateway or UPI transaction ID")
    payment_reference = models.CharField(max_length=200, blank=True, null=True, help_text="Bank Ref / UPI Ref ID")
    payment_date = models.DateTimeField(blank=True, null=True, help_text="Date & Time of payment confirmation")
    payment_notes = models.TextField(blank=True, null=True, help_text="Extra details / gateway response")

    ordered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-ordered_at"]

    def __str__(self):
        return f"Order {self.id} - {self.user.username}"

    @property
    def subtotal_amount(self):
        """Calculate subtotal before discount."""
        return sum(item.price * item.quantity for item in self.items.all())

    @property
    def total_amount(self):
        """Calculate total amount with active discount applied."""
        subtotal = self.subtotal_amount

        from .models import Discount
        discount = Discount.objects.filter(active=True).first()

        if discount:
            if discount.discount_type == 'percentage':
                subtotal = subtotal * (Decimal('1.0') - Decimal(discount.value) / Decimal('100'))
            elif discount.discount_type == 'flat':
                subtotal = max(subtotal - Decimal(discount.value), Decimal('0'))

        return subtotal

    @property
    def created_at(self):
        return self.ordered_at

from django.db import models
from decimal import Decimal

class OrderItem(models.Model):
    order = models.ForeignKey("Order", related_name="items", on_delete=models.CASCADE)
    medicine = models.ForeignKey("Medicine", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def save(self, *args, **kwargs):
        # Automatically calculate total_price before saving
        self.total_price = Decimal(self.quantity) * Decimal(self.price)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.medicine.name} x {self.quantity} (Order #{self.order.id})"



# Invoice
class Invoice(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    pdf_file = models.FileField(upload_to='invoices/')
    generated_at = models.DateTimeField(auto_now_add=True)

# Discount
class Discount(models.Model):
    name = models.CharField(max_length=100)
    discount_type = models.CharField(
        max_length=20,
        choices=[('percentage','Percentage'),('flat','Flat')],
        default='percentage'   # <- Add default
    )
    value = models.PositiveIntegerField(default=0)  # Add default if needed
    active = models.BooleanField(default=False)

# Feedback
class Feedback(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    reviewed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

# Enquiry
class Enquiry(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    admin_response = models.TextField(blank=True, null=True)
    responded_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.subject} from {self.name}"

# Notification
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=150)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification to {self.user.username} - {self.subject}"

# Prescription


# Prescription Medicines
class PrescriptionMedicine(models.Model):
    prescription = models.ForeignKey(
        Prescription, on_delete=models.CASCADE, related_name='medicines'
    )
    medicine = models.ForeignKey(Medicine, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    available = models.BooleanField(default=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # manual price

    def __str__(self):
        return f"{self.medicine.name if self.medicine else 'Unknown'} ({self.quantity})"
# ------------------------
# Payment Details
# ------------------------
# models.py
# models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class PaymentDetails(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        default="N/A",
        help_text="Unique transaction ID"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(
        max_length=20,
        choices=[("COD", "Cash on Delivery"), ("Online", "Online Payment")],
        default="Online"
    )
    status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("paid", "Paid"), ("failed", "Failed")],
        default="pending"
    )
    payment_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username if self.user else 'Unknown User'} - {self.transaction_id} - ₹{self.amount}"
