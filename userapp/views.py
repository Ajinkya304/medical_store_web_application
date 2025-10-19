from django.contrib.auth import logout
from django.shortcuts import redirect
from django.shortcuts import render

def index(request):
    return render(request, 'userapp/index.html')

def enquiry(request):
    return render(request, 'userapp/enquiry.html')

def contact(request):
    return render(request, 'userapp/contact.html')

def login_view(request):
    return render(request, 'userapp/login.html')

def user_logout(request):
    logout(request)
    return redirect('home')  # Redirect to home page after logout
