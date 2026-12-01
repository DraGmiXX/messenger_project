from django.db import models
from django.contrib.auth.models import User


# Create your models here.

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nickname = models.CharField(max_length=10)
    avatar = models.ImageField(upload_to="profile_pics", blank=True, null=True)
    description = models.CharField(max_length=10, blank=True, null=True)

    def __str__(self):
        return self.user.username


class Chat(models.Model):
    participants = models.ManyToManyField(User, related_name='chats')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        usernames = ", ".join([user.username for user in self.participants.all()])
        return f"Chat ({usernames})"

class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    text = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender.username}: {self.text[:20]}"