from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import UserProfile, Enquiry
from .forms import EnquiryForm
from django.http import HttpResponse

from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from .models import Medicine

from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Medicine
@login_required(login_url='user_login')
def medicine_list(request):
    query = request.GET.get('q')
    if query:
        medicines = Medicine.objects.filter(name__icontains=query) | Medicine.objects.filter(category__name__icontains=query)
    else:
        medicines = Medicine.objects.all()
    
    paginator = Paginator(medicines, 10)  # 10 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'pharmacy_app/medicine_list.html', {
        'page_obj': page_obj,
        'query': query,
    })

def medicine_detail(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    return render(request, 'pharmacy_app/medicine_detail.html', {'medicine': medicine})


from .models import Medicine

def home(request):
    medicines = Medicine.objects.all()
    return render(request, 'pharmacy_app/home.html', {"medicines": medicines})


def enquiry_view(request):
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your enquiry was submitted successfully.")
            return redirect('enquiry')
    else:
        form = EnquiryForm()
    return render(request, 'pharmacy_app/enquiry.html', {'form': form})

def contact(request):
    return render(request, 'pharmacy_app/contact.html')
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages

def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        next_url = request.POST.get("next")  # hidden field from form

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Redirect to original page if it exists
            if next_url:
                return redirect(next_url)
            return redirect("user_home")  # fallback if no next
        else:
            messages.error(request, "Invalid username or password")

    # For GET request, capture ?next=...
    next_url = request.GET.get("next", "")
    return render(request, "pharmacy_app/user_login.html", {"next": next_url})

@login_required(login_url='user_login')
def user_home(request):
    return render(request, 'pharmacy_app/user_home.html')

def user_logout(request):
    logout(request)
    return redirect('user_login')

def user_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        date_of_birth = request.POST.get('date_of_birth')

        if password != password2:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()

            # Create UserProfile with additional info
            profile = UserProfile(
                user=user,
                phone=phone,
                address=address,
                gender=gender,
                date_of_birth=date_of_birth
            )
            profile.save()

            messages.success(request, "Registration successful. Please login.")
            return redirect('user_login')

    return render(request, 'pharmacy_app/user_register.html')
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages

def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('/admin/')  # Redirect to Django's admin dashboard
        else:
            messages.error(request, 'Invalid admin credentials')
    return render(request, 'pharmacy_app/admin_login.html')


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('ordered_at')
    return render(request, 'pharmacy_app/my_orders.html', {'orders': orders})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CartItem, Medicine
from django.contrib import messages

from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Medicine, Cart

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Medicine, CartItem  # make sure you import your models

from django.contrib.auth.decorators import login_required

@login_required(login_url='user_login')
def add_to_cart(request, medicine_id):
    medicine = get_object_or_404(Medicine, id=medicine_id)
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        medicine=medicine
    )
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    messages.success(request, f"'{medicine.name}' added to your cart successfully!")
    return redirect('view_cart')

@login_required(login_url='user_login')

def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(CartItem, id=cart_id, user=request.user)
    medicine_name = cart_item.medicine.name
    cart_item.delete()
    messages.success(request, f"'{medicine_name}' has been removed from your cart.")
    return redirect('cart')
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CartItem

@login_required(login_url='user_login')

def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    
    total_amount= 0
    for item in cart_items:
        item.subtotal = item.medicine.price * item.quantity
        total_amount += item.subtotal

    return render(request, "pharmacy_app/cart.html", {
        "cart_items": cart_items,
        "total_amount": total_amount
    })


@login_required(login_url='user_login')

def update_cart_quantity(request, cart_id):
    cart_item = get_object_or_404(CartItem, id=cart_id, user=request.user)
    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
    return redirect('cart')

from django.contrib.auth.decorators import login_required
from pharmacy_app.models import Enquiry

@login_required(login_url='user_login')
def user_enquiry_page(request):
    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.user = request.user
            enquiry.save()
            messages.success(request, "Your enquiry has been submitted successfully.")
            return redirect('user_enquiry_page')
    else:
        form = EnquiryForm()
    
    enquiries = Enquiry.objects.filter(user=request.user).order_by('-submitted_at')
    
    return render(request, 'pharmacy_app/user_enquiry_page.html', {
        'form': form,
        'enquiries': enquiries,
    })
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Order, Feedback
from .forms import FeedbackForm
from django.contrib import messages

@login_required
def submit_feedback(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Check if feedback already exists for this order
    if Feedback.objects.filter(order=order).exists():
        messages.info(request, "You have already submitted feedback for this order.")
        return redirect('my_orders')

    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.order = order
            feedback.user = request.user
            feedback.save()
            messages.success(request, "Thank you for your feedback!")
            return redirect('my_orders')
    else:
        form = FeedbackForm()

    return render(request, 'pharmacy_app/submit_feedback.html', {'form': form, 'order': order})

@login_required
def view_feedbacks(request):
    # Admin or user views can be separated; example here is admin view:
    if not request.user.is_staff:
        messages.error(request, "You are not authorized to view this page.")
        return redirect('user_home')

    feedbacks = Feedback.objects.all().order_by('-submitted_at')
    return render(request, 'pharmacy_app/admin_feedback_list.html', {'feedbacks': feedbacks})
from .utils import generate_upi_qr_code

def pay_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    qr_code = generate_upi_qr_code(order.total_amount, order.id)

    return render(request, "pharmacy_app/pay_order.html", {
        "order": order,
        "qr_code": qr_code
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from datetime import datetime
from .models import CartItem, Order, OrderItem, Prescription, PaymentDetails
from .utils import generate_upi_qr_code  # just for QR generation

@login_required(login_url='user_login')
def place_order(request):
    user = request.user

    # 1️⃣ Check for confirmed prescription
    prescription = Prescription.objects.filter(user=user, status='Confirmed').last()
    if not prescription:
        messages.error(request, "No confirmed prescription found! Please confirm a prescription first.")
        return redirect('my_prescriptions')

    # 2️⃣ Get cart items
    cart_items = CartItem.objects.filter(user=user)
    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('medicine_list')

    # 3️⃣ Calculate total dynamically
    total_amount = sum(item.medicine.price * item.quantity for item in cart_items)

    if request.method == "POST":
        payment_method = request.POST.get('payment_method')
        if not payment_method:
            messages.error(request, "Please select a payment method.")
            return redirect('place_order')

        # 4️⃣ Create Order
        order = Order.objects.create(
            user=user,
            prescription=prescription,
            payment_method=payment_method,
            payment_status="pending",
            delivery_status="pending",
        )

        # 5️⃣ Create OrderItems
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                medicine=item.medicine,
                quantity=item.quantity,
                price=item.medicine.price,
            )

        # 6️⃣ Clear cart
        cart_items.delete()

        # 7️⃣ Create PaymentDetails
        PaymentDetails.objects.create(
            order=order,
            user=user,
            payment_method=payment_method,
            transaction_id=f"TXN{order.id}{user.id}",  # Unique transaction ID
            amount=total_amount,
            status="pending",
            payment_date=datetime.now(),
        )

        # 8️⃣ Handle COD / Online
        if payment_method.lower() == "cod":
            order.payment_status = "pending"
            order.save()
            messages.success(request, "Order placed successfully with Cash on Delivery.")
            return redirect('my_orders')

        elif payment_method.lower() == "online":
            upi_id = "ajinkyachavan6573-1@okaxis"
            qr_code_img = generate_upi_qr_code(
                upi_id, user.username, total_amount, order.id
            )
            return render(request, 'pharmacy_app/payment_qr.html', {
                'order': order,
                'qr_code_img': qr_code_img,
                'total_amount': total_amount,
            })

    # Default render
    return render(request, 'pharmacy_app/place_order.html', {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'prescription': prescription,
    })


from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order
from .utils import generate_invoice_pdf
from django.core.mail import EmailMessage
from django.http import FileResponse

from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order
from .utils import generate_invoice_pdf
from django.conf import settings
from django.core.mail import EmailMessage
import os
from django.http import FileResponse

@login_required
def confirm_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == "POST":
        order.payment_status = "Payment Pending Verification"
        order.save()
        messages.success(request, "Payment confirmation received. We will verify your payment soon.")

        # Generate invoice PDF only if online payment
        if order.payment_method == "online":
            invoice_dir = os.path.join(settings.MEDIA_ROOT, 'invoices')
            os.makedirs(invoice_dir, exist_ok=True)
            file_path = os.path.join(invoice_dir, f"invoice_{order.id}.pdf")
            
            generate_invoice_pdf(order, file_path)  # <-- pass file path
            
            # Send invoice via email
            email = EmailMessage(
                subject=f"Invoice for Order #{order.id}",
                body="Thank you for your online payment. Please find your invoice attached.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[request.user.email],
            )
            with open(file_path, 'rb') as f:
                email.attach(f"invoice_{order.id}.pdf", f.read(), "application/pdf")
            email.send()

        return redirect('my_orders')

    # If GET request, just redirect
    return redirect('my_orders')


from django.core.mail import EmailMessage
from django.http import FileResponse
from .utils import generate_invoice_pdf
from django.conf import settings

def order_success(request, order_id):
    order = Order.objects.get(id=order_id, user=request.user)
    
    # Generate invoice
    pdf_buffer = generate_invoice_pdf(order)
    
    # Email invoice
    email = EmailMessage(
        subject=f"Invoice for Order #{order.id}",
        body="Thank you for your purchase. Please find your invoice attached.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[request.user.email],
    )
    email.attach(f"invoice_{order.id}.pdf", pdf_buffer.getvalue(), "application/pdf")
    email.send()
    
    # Auto-download
    pdf_buffer.seek(0)
    return FileResponse(pdf_buffer, as_attachment=True, filename=f"invoice_{order.id}.pdf")
from django.http import FileResponse
from django.conf import settings
import os
from .utils import generate_invoice_pdf
from .models import Order

def download_invoice(request, order_id):
    order = Order.objects.get(id=order_id, user=request.user)
    invoice_path = os.path.join(settings.MEDIA_ROOT, f"invoice_{order_id}.pdf")
    generate_invoice_pdf(order, invoice_path)
    return FileResponse(open(invoice_path, 'rb'), as_attachment=True, filename=f"invoice_{order_id}.pdf")
from django.core.mail import EmailMessage
from django.http import FileResponse
from .utils import generate_invoice_pdf
from django.conf import settings

from django.core.mail import EmailMessage
from django.http import FileResponse
from .utils import generate_invoice_pdf
from django.conf import settings
import os

def order_success(request, order_id):
    order = Order.objects.get(id=order_id, user=request.user)
    
    # Define file path to save PDF
    invoice_dir = os.path.join(settings.MEDIA_ROOT, 'invoices')
    os.makedirs(invoice_dir, exist_ok=True)
    file_path = os.path.join(invoice_dir, f"invoice_{order.id}.pdf")
    
    # Generate invoice PDF
    generate_invoice_pdf(order, file_path)
    
    # Send invoice by email (only for online payment)
    if order.payment_method == "online":
        email = EmailMessage(
            subject=f"Invoice for Order #{order.id}",
            body="Thank you for your purchase. Please find your invoice attached.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[request.user.email],
        )
        with open(file_path, 'rb') as f:
            email.attach(f"invoice_{order.id}.pdf", f.read(), "application/pdf")
        email.send()

    # Serve PDF for download (optional)
    return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=f"invoice_{order.id}.pdf")

from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from .models import Order

from django.shortcuts import render, get_object_or_404
from .models import Order, OrderItem

def invoice_view(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    items = order.items.all()  # uses related_name

    subtotal = Decimal('0.00')
    for item in items:
        item.total_amount = item.get_total()
        subtotal += item.total_amount

    gst_rate = Decimal('0.05')  # 5% GST
    gst_amount = subtotal * gst_rate
    grand_total = subtotal + gst_amount

    context = {
        "order": order,
        "items": items,
        "subtotal": subtotal,
        "gst_amount": gst_amount,
        "grand_total": grand_total,
    }

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Prescription

def upload_prescription(request):
    if request.method == "POST" and 'prescription' in request.FILES:
        prescription_file = request.FILES['prescription']

        # Create prescription with default total_amount=0
        pres_obj = Prescription.objects.create(
            user=request.user,
            file=prescription_file,
            total_amount=0  # prevent IntegrityError
        )

        messages.success(request, f"Prescription #{pres_obj.id} uploaded successfully!")
        return redirect("my_prescriptions")

    return render(request, "pharmacy_app/upload_prescription.html")


from django.contrib import messages
from django.shortcuts import render, redirect

from django.core.mail import send_mail
from django.conf import settings

from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Order, OrderItem
from .utils import generate_upi_qr_code  # Make sure this exists

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Prescription, PrescriptionMedicine, Order, OrderItem, Medicine
from .utils import generate_upi_qr_code
from django.contrib.auth.decorators import login_required

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from decimal import Decimal
from .models import Prescription, PrescriptionMedicine, Order, OrderItem


from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Prescription, PrescriptionMedicine

def confirm_prescription(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id)

    if request.method == "POST":
        medicines = PrescriptionMedicine.objects.filter(prescription=prescription)

        total = Decimal(0)
        for med in medicines:
            print("DEBUG:", med.medicine.name if med.medicine else "No Medicine", med.quantity, med.medicine.price if med.medicine else 0)
            if med.medicine and med.medicine.price:
                total += Decimal(med.medicine.price) * med.quantity

        gst = total * Decimal("0.05")
        final_total = total + gst

        print("DEBUG FINAL TOTAL:", final_total)

        prescription.total_amount = final_total
        prescription.status = "confirmed"
        prescription.save()

        messages.success(
            request,
            f"Prescription #{prescription.id} confirmed by admin! Total = ₹{final_total}"
        )
        return redirect("admin_prescriptions")

    messages.warning(request, "Invalid request.")
    return redirect("admin_prescriptions")


# Cancel order view
def cancel_order(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Only allow cancelling if order is pending or confirmed
        if order.status in ['pending', 'confirmed']:
            order.status = 'cancelled'
            order.delivery_status = 'Cancelled by user'
            order.save()
            messages.success(request, f"Order #{order.id} has been cancelled successfully.")
        else:
            messages.error(request, "This order cannot be cancelled.")
    
    return redirect('my_orders')


# My Orders view (for reference)
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('ordered_at')
    context = {'orders': orders}
    return render(request, 'pharmacy_app/my_orders.html', context)


# views.py
from django.core.mail import EmailMessage
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import CartItem, Order, OrderItem
from .utils import generate_upi_qr_code, generate_invoice_pdf  # Make sure this exists
from django.http import FileResponse


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CartItem, Order, OrderItem, Medicine
from .utils import generate_upi_qr_code, generate_invoice_pdf, send_email
from django.core.mail import EmailMessage

@login_required
def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user)
    
    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('medicine_list')

    total_amount = sum(item.medicine.price * item.quantity for item in cart_items)

    if request.method == "POST":
        address = request.POST.get("address")
        payment_method = request.POST.get("payment_method")

        if not address:
            messages.error(request, "Please enter your delivery address.")
            return redirect('place_order')
        if not payment_method:
            messages.error(request, "Please select a payment method.")
            return redirect('place_order')

        # Create order
        order = Order.objects.create(
            user=request.user,
            address=address,
            payment_method=payment_method
        )

        # Create order items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                medicine=item.medicine,
                quantity=item.quantity,
                price=item.medicine.price
            )
            # Reduce stock
            item.medicine.stock -= item.quantity
            item.medicine.save()

        # Clear cart
        cart_items.delete()

        # COD Payment
        if payment_method == "cod":
            order.status = "Confirmed"
            order.save()

            # Send email confirmation
            subject = f"Order Confirmation - Order #{order.id}"
            message = f"Hello {request.user.first_name},\n\n" \
                      f"Your order #{order.id} has been placed successfully with Cash on Delivery.\n" \
                      f"Delivery Address: {address}\n" \
                      f"Total Amount: ₹{total_amount}\n\n" \
                      "Thank you for shopping with us!"
            send_email(subject, message, [request.user.email])

            messages.success(request, "Order placed successfully with Cash on Delivery.")
            return redirect('my_orders')

        # Online Payment
        elif payment_method == "online":
            upi_id = "ajinkyachavan6573-1@okaxis"  # Replace with your actual UPI ID
            qr_code = generate_upi_qr_code(order.total_amount, order.id)


            messages.info(request, "Scan the QR code to complete your payment.")
            return render(request, "pharmacy_app/payment_qr.html", {
                "order": order,
                "qr_code_img": qr_code
            })

    return render(request, "pharmacy_app/place_order.html", {
        "cart_items": cart_items,
        "total_amount": total_amount
    })
# views.py

from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from .models import Prescription, PrescriptionMedicine, Medicine

@login_required
def verify_prescription(request, pres_id):
    pres = get_object_or_404(Prescription, id=pres_id)

    if request.method == "POST":
        for med in pres.medicines.all():
            availability = request.POST.get(f'available_{med.id}', 'off')
            med.available = True if availability == 'on' else False
            med.save()

        # Update prescription status
        all_available = all(m.available for m in pres.medicines.all())
        pres.status = "Confirmed" if all_available else "Partially Available"
        pres.save()

        # Notify user by email
        unavailable = [m.medicine.name for m in pres.medicines.filter(available=False)]
        subject = f"Prescription Update - {pres.status}"
        if unavailable:
            message = f"Hello {pres.user.username},\n\n" \
                      f"The following medicines are not available: {', '.join(unavailable)}.\n" \
                      "We will notify you when available.\n\nThank you!"
        else:
            message = f"Hello {pres.user.username},\n\n" \
                      "All medicines from your prescription are available. Please proceed to payment.\n\nThank you!"

        send_mail(subject, message, 'admin@example.com', [pres.user.email])

        return redirect('admin_prescription_list')

    return render(request, 'pharmacy_app/admin_verify_prescription.html', {'prescription': pres})
# views.py

from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, render, redirect
from django.conf import settings
from .models import Prescription, Order, OrderItem

@login_required
def prescription_payment(request, pres_id):
    pres = get_object_or_404(Prescription, id=pres_id, user=request.user)
    medicines = pres.medicines.filter(available=True)
    total_amount = sum(m.medicine.price * m.quantity for m in medicines if m.medicine)

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")

        # Create Order for available medicines
        order = Order.objects.create(
            user=request.user,
            total_amount=total_amount,
            address=request.POST.get("address", ""),
            payment_method=payment_method,
            payment_status="Pending",
            delivery_status="Processing",
            # 👇 if your Order has a field for prescription, link it
            prescription=pres  
        )

        for m in medicines:
            OrderItem.objects.create(
                order=order,
                medicine=m.medicine,
                quantity=m.quantity,
                price=m.medicine.price,
            )

        # Update prescription status
        if payment_method == "online":
            pres.status = "Awaiting Payment"
        else:
            pres.status = "Completed"
        pres.save()

        # Send confirmation email
        subject = f"Prescription Order Placed - Order #{order.id}"
        message = (
            f"Hello {request.user.username},\n\n"
            f"Your order for prescription medicines has been placed successfully.\n"
            f"Total Amount: ₹{total_amount}"
        )
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [request.user.email])

        # Redirect to payment/QR or success page
        if payment_method == "online":
            from .utils import generate_prescription_upi_qr_code
            upi_id = "your-upi-id@upi"  # 🔹 Replace with actual UPI
            qr_code_img = generate_prescription_upi_qr_code(upi_id, total_amount)

            return render(request, "pharmacy_app/payment_qr.html", {
                "qr_code_img": qr_code_img,
                "order": order
            })

        return redirect("my_orders")

    return render(request, "pharmacy_app/prescription_payment.html", {
        "prescription": pres,
        "medicines": medicines,
        "total_amount": total_amount,
    })


@login_required
def confirm_online_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Update correct fields
    order.payment_status = "Paid"
    order.delivery_status = "Processing"
    order.save()

    # Mark prescription as completed (only if linked to order)
    if hasattr(order, "prescription") and order.prescription:
        order.prescription.status = "Completed"
        order.prescription.save()

    # Send confirmation email
    send_mail(
        subject=f"Your Jotirling Medical Order #{order.id} is Confirmed ✅",
        message=(
            f"Hi {order.user.username},\n\n"
            f"Your online payment for Order #{order.id} was successful.\n"
            f"Total Paid: ₹{order.total_amount}\n"
            "Invoice is attached in your account.\n\nThank you!"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.user.email],
        fail_silently=False,
    )

    # ✅ Redirect to invoice page
    return redirect("view_invoice", order_id=order.id)

    

from django.shortcuts import render, get_object_or_404, redirect
from .models import Order

def payment_qr(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Here you can generate QR code for payment
    # Example: using some payment gateway integration or static QR
    qr_code_url = f"/static/qr_codes/order_{order.id}.png"  # placeholder

    if request.method == "POST":
        # Simulate payment confirmation
        order.status = "Confirmed"
        order.save()
        
        # Send email after successful payment
        from django.core.mail import send_mail
        from django.conf import settings

        send_mail(
            subject="Your Jotirling Medical Order is Confirmed ✅",
            message=f"Hi {order.user.username},\n\n"
                    f"Your online payment for Order #{order.id} was successful.\n"
                    f"Total Paid: ₹{order.total_amount}\n"
                    "Invoice is attached in your account.\n\nThank you!",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.user.email],
            fail_silently=False
        )

        return redirect("view_invoice", order_id=order.id)

    return render(request, "pharmacy_app/payment_qr.html", {
        "order": order,
        "qr_code_url": qr_code_url
    })
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Prescription, PrescriptionMedicine, Order, OrderItem

# pharmacy_app/views.py
from django.contrib.auth.decorators import login_required
from .models import Prescription
# pharmacy_app/views.py
from django.contrib.auth.decorators import login_required
from .models import Prescription

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Prescription, Order, OrderItem

# Display user prescriptions
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import Prescription, Order

# Display user prescriptions
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import send_mail
from django.db import transaction
from .models import Prescription, Order, PrescriptionMedicine, OrderItem
from .utils import generate_invoice_pdf, generate_upi_qr_code  # use your existing utils

# ---------------------------
# User prescriptions view
# views.py
from django.shortcuts import render
from pharmacy_app.models import Prescription, Order
from django.shortcuts import render
from .models import Prescription, Order

from django.shortcuts import render
from .models import Prescription, Order

from django.shortcuts import render
from .models import Prescription, Order, OrderItem

from django.shortcuts import render
from pharmacy_app.models import Prescription, Order, OrderItem

from django.shortcuts import render
from pharmacy_app.models import Prescription, Order, OrderItem
from decimal import Decimal

from django.shortcuts import render
from .models import Prescription

from django.shortcuts import render
from .models import Prescription

def my_prescriptions(request):
    prescriptions = Prescription.objects.filter(user=request.user).order_by('-created_at')

    for pres in prescriptions:
        order = pres.orders.first()  # get the first linked Order
        pres.linked_order = order
        if order:
            pres.total_amount = sum(item.total_price for item in order.items.all())
            pres.payment_status = order.payment_status
        else:
            pres.total_amount = 0
            pres.payment_status = "-"
    
    return render(request, "pharmacy_app/my_prescriptions.html", {"prescriptions": prescriptions})

# ---------------------------
# Confirm order (after admin confirms prescription)
from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.files.base import ContentFile
from django.conf import settings
from django.utils.crypto import get_random_string
import os

from .models import Prescription, PrescriptionMedicine, Order, OrderItem, PaymentDetails
from .utils import generate_invoice_pdf, generate_prescription_upi_qr_code, send_email


def confirm_order(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id, user=request.user)

    if prescription.status != "confirmed":
        messages.warning(request, "Your prescription is not yet approved by admin.")
        return redirect("my_prescriptions")

    # Create or get Order
    order, created = Order.objects.get_or_create(
        user=request.user,
        prescription=prescription,
        defaults={
            "payment_method": "COD",   # default, will update if online
            "payment_status": "pending",
            "delivery_status": "pending",
        },
    )

    if created:
        # 1️⃣ Calculate total amount from available PrescriptionMedicine
        total = Decimal("0.00")
        for pm in PrescriptionMedicine.objects.filter(prescription=prescription, available=True):
            total += pm.medicine.price * pm.quantity
            OrderItem.objects.create(
                order=order,
                medicine=pm.medicine,
                quantity=pm.quantity,
                price=pm.medicine.price,
            )
        order.total_amount = total

        # 2️⃣ Generate invoice PDF
        invoice_path = os.path.join(settings.MEDIA_ROOT, f"invoices/order_{order.id}.pdf")
        generate_invoice_pdf(order, invoice_path)
        order.invoice_pdf.name = f"invoices/order_{order.id}.pdf"

        order.save()

        # 3️⃣ Send confirmation email
        subject = f"Order #{order.id} Confirmed!"
        html_message = render_to_string(
            "pharmacy_app/email/order_invoice.html",
            {"user": request.user, "order": order, "prescription": prescription}
        )
        plain_message = strip_tags(html_message)
        send_email(subject, plain_message, [request.user.email])

        messages.success(request, f"Order #{order.id} has been placed successfully!")

    # 4️⃣ Handle Online Payment
    if request.GET.get("payment") == "online" and order.payment_status != "paid":
        order.payment_method = "Online"
        order.save()

        # Create PaymentDetails if it doesn't exist yet
        payment, created_payment = PaymentDetails.objects.get_or_create(
            order=order,
            defaults={
                "user": request.user,
                "amount": order.total_amount,
                "transaction_id": get_random_string(12).upper(),
                "payment_method": "Online",
                "status": "pending",
            },
        )

        # Generate QR code
        qr_file = generate_prescription_upi_qr_code(
            upi_id="ajinkyachavan6573-1@okaxis",
            amount=float(order.total_amount),
            name="Jotirling Medical"
        )
        order.qr_code.save(f"qr_order_{order.id}.png", qr_file, save=True)

        # Redirect to payment page
        return render(request, "pharmacy_app/payment_qr.html", {"order": order, "payment": payment})

    # 5️⃣ If COD or already paid, go to order detail
    return redirect("order_detail", order_id=order.id)

# ---------------------------
# Choose payment
# ---------------------------
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import send_mail
from django.db import transaction

from .models import Prescription, Order, OrderItem, PrescriptionMedicine
from .utils import generate_invoice_pdf, generate_upi_qr_code  # your helper functions

@transaction.atomic
def choose_payment(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id, user=request.user)

    # Only confirmed prescriptions can proceed
    if prescription.status != "confirmed":
        messages.warning(request, "Your prescription is not yet approved by admin.")
        return redirect("my_prescriptions")

    # Get or create order
    order, created = Order.objects.get_or_create(
        prescription=prescription,
        user=request.user,
        defaults={
            "payment_method": None,
            "payment_status": "pending",
            "delivery_status": "pending",
            "total_amount": Decimal("0.00"),
        },
    )

    if created or order.total_amount == 0:
        # Add available medicines to order
        total = Decimal("0.00")
        order.items.all().delete()  # Ensure no duplicate items
        for pm in PrescriptionMedicine.objects.filter(prescription=prescription, available=True):
            OrderItem.objects.create(
                order=order,
                medicine=pm.medicine,
                quantity=pm.quantity,
                price=pm.medicine.price
            )
            total += pm.medicine.price * pm.quantity

        order.total_amount = total
        order.save()

        # Generate invoice PDF
        invoice_pdf = generate_invoice_pdf(order)

        # Generate QR code if Online payment
        qr_code_path = None
        if order.payment_method == "Online" or request.POST.get("payment_method") == "Online":
            qr_code_path = generate_upi_qr_code(order)

        # Send email with invoice + QR code
        subject = f"Order #{order.id} Created Successfully!"
        html_message = render_to_string(
            "pharmacy_app/email/order_invoice.html",
            {"user": request.user, "order": order, "prescription": prescription, "qr_code": qr_code_path}
        )
        plain_message = strip_tags(html_message)
        from_email = "your_email@example.com"
        recipient_list = [request.user.email]

        send_mail(
            subject,
            plain_message,
            from_email,
            recipient_list,
            html_message=html_message
        )

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")
        if not payment_method:
            messages.error(request, "Please select a payment method.")
            return redirect("choose_payment", prescription_id=prescription.id)

        order.payment_method = payment_method
        order.payment_status = "pending" if payment_method == "COD" else "initiated"
        order.save()

        return redirect("order_detail", order_id=order.id)

    return render(request, "pharmacy_app/choose_payment.html", {
        "order": order,
        "prescription": prescription
    })


# Reject prescription
def reject_order(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id, user=request.user)
    if request.method == "POST":
        prescription.status = "rejected"
        prescription.save()
        messages.info(request, f"Prescription #{prescription.id} has been rejected.")
    return redirect("my_prescriptions")




@login_required
def create_order_from_prescription(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id, user=request.user)

    if prescription.status != "confirmed":
        # Only confirmed prescriptions can be ordered
        return redirect('my_prescriptions')

    # Create order
    order = Order.objects.create(
        user=request.user,
        prescription=prescription,
        total_amount=prescription.total_amount,
        address=request.user.profile.address,  # assuming you have user profile with address
        payment_method="COD",  # default for now (later we add online)
        payment_status="Pending"
    )

    # Add medicines
    medicines = PrescriptionMedicine.objects.filter(prescription=prescription, available=True)
    for pm in medicines:
        OrderItem.objects.create(
            order=order,
            medicine=pm.medicine,
            quantity=pm.quantity
        )

    # Mark prescription as linked
    prescription.status = "completed"
    prescription.save()

    return redirect('order_detail', order_id=order.id)  # redirect to order page
def make_payment(request, prescription_id):
    # Later integrate Razorpay/Stripe
    return render(request, "payment_page.html", {"prescription_id": prescription_id})
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Prescription, Order, OrderItem



# views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Prescription, Order

def choose_payment_(request, prescription_id):
    # Fetch prescription for logged-in user
    prescription = get_object_or_404(Prescription, id=prescription_id, user=request.user)

    # Ensure only confirmed prescriptions can proceed
    if prescription.status != "confirmed":
        messages.warning(request, "Your prescription is not yet approved by admin.")
        return redirect("my_prescriptions")

    # Get or create order for this prescription + user
    order, created = Order.objects.get_or_create(
        prescription=prescription,
        user=request.user,
        defaults={
            "payment_method": None,
            "payment_status": "pending",
            "delivery_status": "pending",
            "total_amount": prescription.calculated_total_amount or 0,
        },
    )

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")
        if not payment_method:
            messages.error(request, "Please select a payment method.")
            return redirect("choose_payment", prescription_id=prescription.id)

        order.payment_method = payment_method
        order.payment_status = "pending" if payment_method == "COD" else "initiated"
        order.save()

        return redirect("order_detail", order_id=order.id)

    return render(request, "pharmacy_app/choose_payment.html", {
        "order": order,
        "prescription": prescription
    })

from django.shortcuts import render, get_object_or_404
from .models import Order

from decimal import Decimal

def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # Calculate subtotal, GST, grand total
    subtotal = sum(item.total_price for item in order.items.all())
    gst_rate = Decimal("0.05")  # 5% GST
    gst = subtotal * gst_rate
    grand_total = subtotal + gst

    return render(request, "pharmacy_app/order_detail.html", {
        "order": order,
        "subtotal": subtotal,
        "gst": gst,
        "grand_total": grand_total,
    })
from decimal import Decimal
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from .models import Prescription
from .utils import generate_prescription_upi_qr_code  # ✅ use prescription QR function


def pay_prescription(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id, user=request.user)

    # Calculate totals
    subtotal = getattr(prescription, "calculated_total_amount", Decimal("0.00"))
    gst = subtotal * Decimal("0.05")  # 5% GST
    grand_total = subtotal + gst

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")
        if not payment_method:
            messages.error(request, "Please select a payment method.")
            return redirect("pay_prescription", prescription_id=prescription.id)

        # Update prescription payment info
        prescription.payment_method = payment_method
        prescription.total_amount = grand_total
        prescription.payment_status = "initiated"
        prescription.delivery_status = "pending"
        prescription.save()

        # Cash on Delivery flow
        if payment_method.lower() == "cod":
            prescription.payment_status = "pending"
            prescription.save()
            messages.success(request, "Prescription order placed successfully with Cash on Delivery.")
            return redirect("my_prescriptions")

        # Online UPI Payment flow
        elif payment_method.lower() == "online":
            upi_id = "your-upi-id@bank"  # 🔹 Replace with your actual UPI ID
            qr_code_img = generate_prescription_upi_qr_code(
                upi_id,
                grand_total,
                name=request.user.username,
                note=f"Prescription {prescription.id}"
            )
            prescription.qr_code = qr_code_img
            prescription.save()

            return render(request, "pharmacy_app/prescription_payment_qr.html", {
                "prescription": prescription,
                "subtotal": subtotal,
                "gst": gst,
                "grand_total": grand_total,
                "qr_code_img": qr_code_img
            })

    # GET request → render payment selection page
    return render(request, "pharmacy_app/pay_prescription.html", {
        "prescription": prescription,
        "subtotal": subtotal,
        "gst": gst,
        "grand_total": grand_total
    })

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
        # Safety check: if somehow prescription has no user, do nothing
        return

    # Compose subject and message
    subject = f"Prescription #{instance.id} Status Update"
    
    message_lines = [f"Hello {user.username},"]  # use username instead of .name

    # Include prescription status
    message_lines.append(f"Your prescription status is now: {instance.status.title()}.")

    # Include payment info if available
    if hasattr(instance, 'payment_status') and instance.payment_status:
        message_lines.append(f"Payment Status: {instance.payment_status.title()}.")

    if hasattr(instance, 'total_amount') and instance.total_amount:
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
from django.shortcuts import render
from .models import Medicine

def home(request):
    query = request.GET.get('q')  # search query
    if query:
        medicines = Medicine.objects.filter(name__icontains=query)
    else:
        medicines = Medicine.objects.all()
    
    return render(request, "pharmacy_app/home.html", {"medicines": medicines})
