from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, TemplateView
from .forms import RegisterForm
from django.views.generic import UpdateView

from .models import Chat, Message, Profile


class CustomLoginView(LoginView):
    template_name = "messenger/login.html"
    redirect_authenticated_user = False


class CustomLogoutView(LogoutView):
    next_page = "messenger:login"


class RegisterView(CreateView):
    template_name = "messenger/register.html"
    form_class = RegisterForm
    success_url = reverse_lazy("messenger:chat_list")

    def form_valid(self, form):
        user = form.save()
        Profile.objects.create(user=user, nickname=form.cleaned_data["nickname"])
        login(self.request, user)
        return redirect(self.success_url)


class ChatsContextMixin(LoginRequiredMixin):

    def get_user_chats(self):
        user = self.request.user
        chats = list(user.chats.order_by("-updated_at").prefetch_related("participants"))
        for chat in chats:
            chat.partner = next((u for u in chat.participants.all() if u != user), None)
            chat.last_message = chat.messages.order_by("-created_at").first()
        return chats

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["chats"] = self.get_user_chats()
        return context


class ProfileView(LoginRequiredMixin, UpdateView):
    model = Profile
    fields = ["nickname", "avatar", "description"]
    template_name = "messenger/profile.html"
    success_url = reverse_lazy("messenger:profile")

    def get_object(self, queryset=None):
        return self.request.user.profile

class ChatListView(ChatsContextMixin, TemplateView):
    template_name = "messenger/chat_list.html"


class ChatView(ChatsContextMixin, DetailView):
    template_name = "messenger/chat.html"
    context_object_name = "active_chat"
    pk_url_kwarg = "chat_id"

    def get_queryset(self):
        return Chat.objects.filter(participants=self.request.user)

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        self.object.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
        return response

    def post(self, request, *args, **kwargs):
        chat = self.get_object()
        text = request.POST.get("text", "").strip()
        if text:
            Message.objects.create(chat=chat, sender=request.user, text=text[:500])
            chat.save(update_fields=["updated_at"])  # поднимает чат вверх списка
        return redirect("messenger:chat_view", chat_id=chat.id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        chat = self.object
        context["partner"] = chat.participants.exclude(pk=self.request.user.pk).first()
        context["chat_messages"] = chat.messages.select_related("sender").order_by("created_at")
        return context


class NewChatView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        username = request.POST.get("username", "").strip()
        other = User.objects.filter(username=username).first()

        if other is None:
            messages.error(request, "Пользователь не найден")
            return redirect("messenger:chat_list")
        if other == request.user:
            messages.error(request, "Нельзя начать чат с самим собой")
            return redirect("messenger:chat_list")

        chat = Chat.objects.filter(participants=request.user).filter(participants=other).first()
        if chat is None:
            chat = Chat.objects.create()
            chat.participants.add(request.user, other)

        return redirect("messenger:chat_view", chat_id=chat.id)