from django.urls import path
from . import views

app_name = "messenger"

urlpatterns = [
    path("", views.ChatListView.as_view(), name="chat_list"),
    path("chat/new/", views.NewChatView.as_view(), name="new_chat"),
    path("chat/<int:chat_id>/", views.ChatView.as_view(), name="chat_view"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("profile/", views.ProfileView.as_view(), name="profile")
]