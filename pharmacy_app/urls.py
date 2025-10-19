from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Home & static pages
    path('', views.home, name='home'),
    path('contact/', views.contact, name='contact'),

    # Enquiry
    path('enquiry/', views.enquiry_view, name='enquiry'),
    path('user/enquiry/', views.user_enquiry_page, name='user_enquiry_page'),

    # User auth & profile
    path('user/home/', views.user_home, name='user_home'),
    path('user/login/', views.user_login, name='user_login'),
    path('user/logout/', views.user_logout, name='user_logout'),
    path('user/register/', views.user_register, name='user_register'),

    # Admin login
    path('admin/login/', views.admin_login, name='admin_login'),

    # Medicine browsing
    path('medicines/', views.medicine_list, name='medicine_list'),
    path('medicines/<int:pk>/', views.medicine_detail, name='medicine_detail'),

    # Orders & prescriptions
    path('my-orders/', views.my_orders, name='my_orders'),
    path('my-prescriptions/', views.my_prescriptions, name='my_prescriptions'),
    path('prescription-order/<int:prescription_id>/', views.create_order_from_prescription, name='prescription_order'),
    path('upload-prescription/', views.upload_prescription, name='upload_prescription'),
    path('confirm-order/<int:prescription_id>/', views.confirm_order, name='confirm_order'),
    path('reject-order/<int:prescription_id>/', views.reject_order, name='reject_order'),

    # Payment & invoices
    path('place-order/', views.place_order, name='place_order'),
    path('choose-payment/<int:order_id>/', views.choose_payment, name='choose_payment'),
    path('pay-prescription/<int:prescription_id>/', views.pay_prescription, name='pay_prescription'),
    path('confirm-payment/<int:order_id>/', views.confirm_payment, name='confirm_payment'),
    path('payment/<int:prescription_id>/', views.make_payment, name='make_payment'),
    path('payment-qr/<int:order_id>/', views.payment_qr, name='payment_qr'),
    path('invoice/<int:order_id>/download/', views.download_invoice, name='download_invoice'),
    path('invoice/<int:order_id>/view/', views.invoice_view, name='invoice'),

    # Cart management
    path('add-to-cart/<int:medicine_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/', views.view_cart, name='cart'),
    path('remove-from-cart/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update-cart/<int:cart_id>/', views.update_cart_quantity, name='update_cart'),

    # Feedback
    path('feedback/submit/<int:order_id>/', views.submit_feedback, name='submit_feedback'),
    path('admin/feedbacks/', views.view_feedbacks, name='admin_feedback_list'),

    # Order detail & cancel
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
