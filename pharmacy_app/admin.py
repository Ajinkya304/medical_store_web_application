from django.contrib import admin
from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now
from django.shortcuts import redirect
from django.urls import reverse

from .models import (
    UserProfile, Category, Medicine, Prescription, Cart, CartItem,
    Order, OrderItem, Invoice, Discount, Feedback,
    Enquiry, Notification, PrescriptionMedicine
)

# ------------------------
# User & Category Management
# ------------------------
admin.site.register(UserProfile)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'active')
    list_editable = ('active',)
    search_fields = ('name',)


# ------------------------
# Medicine Management
# ------------------------
@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'available')
    list_editable = ('stock', 'available')
    search_fields = ('name', 'category__name')
    list_filter = ('category', 'available')


# ------------------------
# PrescriptionMedicine Inline
# ------------------------
class PrescriptionMedicineInline(admin.TabularInline):
    model = PrescriptionMedicine
    extra = 1


# ------------------------
# Prescription Admin
# ------------------------
@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "get_total_amount", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username",)
    inlines = [PrescriptionMedicineInline]

    def get_total_amount(self, obj):
        """Calculate total from PrescriptionMedicine directly to avoid 0 issues."""
        total = sum(
            pm.medicine.price * pm.quantity
            for pm in obj.medicines.all()
            if pm.medicine
        )
        return total
    get_total_amount.short_description = "Total Amount"

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if obj.status == "confirmed":
            # Create Order if not exists
            order, created = Order.objects.get_or_create(
                user=obj.user,
                prescription=obj,
                defaults={
                    "payment_method": "COD",
                    "payment_status": "pending",
                    "delivery_status": "pending",
                },
            )

            if created:
                print(f"✅ Order #{order.id} created for Prescription #{obj.id}")
            else:
                print(f"ℹ️ Order #{order.id} already exists for Prescription #{obj.id}")

            # Delete old items to avoid duplicates
            order.items.all().delete()

            # Create OrderItems from PrescriptionMedicine
            subtotal = 0
            for pres_med in obj.medicines.all():
                if pres_med.medicine and pres_med.quantity > 0:
                    price = pres_med.medicine.price
                    total_price = price * pres_med.quantity
                    subtotal += total_price

                    OrderItem.objects.create(
                        order=order,
                        medicine=pres_med.medicine,
                        quantity=pres_med.quantity,
                        price=price,
                    )

            print(f"💰 Order #{order.id} items saved. Subtotal: ₹{subtotal}")

    def response_change(self, request, obj):
        return redirect(reverse("admin:pharmacy_app_prescription_changelist"))


# ------------------------
# Cart Management
# ------------------------
from django.contrib import admin
from .models import CartItem
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("user", "medicine", "quantity", "subtotal_display", "user_cart_total")
    list_filter = ("user", "medicine")
    search_fields = ("user__username", "medicine__name")
    actions = ["clear_selected_user_cart"]

    def subtotal_display(self, obj):
        return obj.medicine.price * obj.quantity
    subtotal_display.short_description = "Subtotal"

    def user_cart_total(self, obj):
        total = sum(item.medicine.price * item.quantity for item in CartItem.objects.filter(user=obj.user))
        return total
    user_cart_total.short_description = "Cart Total (User)"

    def clear_selected_user_cart(self, request, queryset):
        users = queryset.values_list("user", flat=True).distinct()
        deleted = CartItem.objects.filter(user__in=users).delete()
        self.message_user(
            request,
            f"Cleared {deleted[0]} cart item(s) for selected user(s)."
        )
    clear_selected_user_cart.short_description = "🗑️ Clear selected user's entire cart"

# ------------------------
# Order Admin
# ------------------------
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "prescription", "get_total_amount",
        "payment_method", "payment_status", "delivery_status", "ordered_at"
    )
    list_filter = ("payment_status", "delivery_status", "payment_method")
    search_fields = ("user__username", "prescription__id")
    readonly_fields = ("get_total_amount",)

    def get_total_amount(self, obj):
        return obj.total_amount
    get_total_amount.short_description = "Total Amount"

admin.site.register(Order, OrderAdmin)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "medicine", "quantity", "price")
    search_fields = ("order__id", "medicine__name")


# ------------------------
# Invoice Admin
# ------------------------
@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('order', 'user', 'total_amount', 'pdf_file', 'generated_at')
    list_filter = ('generated_at',)
    search_fields = ('order__id', 'user__username')


# ------------------------
# Discount Admin
# ------------------------
@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    list_display = ('name', 'discount_type', 'value', 'active')
    list_editable = ('active',)
    search_fields = ('name',)
    list_filter = ('active', 'discount_type')


# ------------------------
# Feedback Admin
# ------------------------
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('user', 'comment', 'rating', 'reviewed', 'submitted_at')
    list_filter = ('reviewed', 'submitted_at')
    list_editable = ('reviewed',)
    search_fields = ('user__username', 'comment')


# ------------------------
# Notification Admin
# ------------------------
admin.site.register(Notification)


# ------------------------
# Enquiry Admin
# ------------------------
@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'responded_at', 'admin_response')
    list_filter = ('responded_at',)
    search_fields = ('name', 'email', 'subject')

    def save_model(self, request, obj, form, change):
        if obj.admin_response and not obj.responded_at:
            obj.responded_at = now()
            super().save_model(request, obj, form, change)

            if obj.email:
                send_mail(
                    subject=f"Response to your enquiry: {obj.subject}",
                    message=(f"Dear {obj.name},\n\n"
                             f"Thank you for contacting Jotirling Medical.\n\n"
                             f"Our response:\n{obj.admin_response}\n\n"
                             "Best regards,\nJotirling Medical Team"),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[obj.email],
                    fail_silently=True,
                )
        else:
            super().save_model(request, obj, form, change)

# Correct import
# models.py

# admin.py
from django.contrib import admin
from .models import PaymentDetails

@admin.register(PaymentDetails)
class PaymentDetailsAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "order", "amount", "transaction_id", "payment_method", "status", "payment_date")
    list_filter = ("status", "payment_method", "payment_date")
    search_fields = ("transaction_id", "user__username", "order__id")
