from django.urls import path
from django.contrib import admin
from messenger.views import *
from django.urls import include

app_name = 'messenger'

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("messenger.urls")),
]