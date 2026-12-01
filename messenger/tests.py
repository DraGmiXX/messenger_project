from django.test import TestCase

# Create your tests here.

from django.contrib.auth.models import User
from django.test import TestCase

from .models import Chat

class ChatModelTest(TestCase):
    def setUp(self):
        user1 = User.objects.create(username="gleb_prog")
        user2 = User.objects.create(username="olga_dev")
        chat = Chat.objects.create()
        chat.participants.add(user1, user2)

    def test_string_representation(self):
        chat = Chat.objects.get(id=1)
        self.assertEqual(str(chat), "Chat (gleb_prog, olga_dev)")