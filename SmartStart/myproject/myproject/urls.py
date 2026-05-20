from django.contrib import admin
from django.urls import path, include

from django.shortcuts import render

def custom_404_view(request):
    return render(request, '404.html', status=404)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('exams/', include('exams.urls')),
    path('404/', custom_404_view, name='demo_404'),
]