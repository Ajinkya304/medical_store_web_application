from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pharmacy_app.urls')),
    path('user/', include('userapp.urls')),  # use pharmacy_app, not userapp
    
]

