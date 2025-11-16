from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid
from django.utils import timezone
from datetime import timedelta

class User(AbstractUser):
    profile_image = models.ImageField(upload_to="profiles/", default='profiles/default.jpg', blank=True, null=True)
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.username


class Test(models.Model):
    VISIBILITY_CHOICES = (
        ("public", "Public"),
        ("private", "Private"),
    )

    DIFFICULTY_CHOICES = (
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    )

    name = models.CharField(max_length=255)
    question_count = models.PositiveIntegerField(
        help_text="Total number of questions in this test"
    )
    duration_minutes = models.PositiveIntegerField(
        help_text="Test duration in minutes"
    )
    description = models.TextField()

    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        help_text="Select difficulty level"
    )

    visibility = models.CharField(
        max_length=10,
        choices=VISIBILITY_CHOICES,
        default="public",
        help_text="Public = open to everyone, Private = requires password"
    )

    private_password = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Required only if test is private"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.visibility})"


class Question(models.Model):
    test = models.ForeignKey(Test, related_name="questions", on_delete=models.CASCADE)

    question_picture = models.ImageField(upload_to="questions/", blank=True, null=True)

    answer_a = models.CharField(max_length=255)
    answer_b = models.CharField(max_length=255)
    answer_c = models.CharField(max_length=255)
    answer_d = models.CharField(max_length=255)

    REAL_ANSWERS = (
        ("A", "Answer A"),
        ("B", "Answer B"),
        ("C", "Answer C"),
        ("D", "Answer D"),
    )

    real_answer = models.CharField(
        max_length=1,
        choices=REAL_ANSWERS,
        help_text="Correct answer"
    )
    
    def choices(self):
        return [
            ("A", self.answer_a),
            ("B", self.answer_b),
            ("C", self.answer_c),
            ("D", self.answer_d),
        ]

    def __str__(self):
        return f"{self.test.name} - Q{self.id}"


class TestResult(models.Model):
    user = models.ForeignKey(User, related_name="results", on_delete=models.CASCADE)
    test = models.ForeignKey(Test, related_name="results", on_delete=models.CASCADE)

    correct_answers = models.PositiveIntegerField(default=0)
    wrong_answers = models.PositiveIntegerField(default=0)
    score = models.FloatField(help_text="Percentage score", blank=True, null=True)

    completed_at = models.DateTimeField(auto_now_add=True)

    duration_used = models.PositiveIntegerField(
        help_text="How many seconds user spent solving the test",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username} → {self.test.name} ({self.score}%)"


class UserAnswer(models.Model):
    result = models.ForeignKey(TestResult, related_name="answers", on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    user_answer = models.CharField(
        max_length=1,
        choices=Question.REAL_ANSWERS
    )

    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.result.user.username} → Q{self.question.id}"


def default_expiry():
    return timezone.now() + timedelta(minutes=10)

class EmailVerification(models.Model):
    email = models.EmailField(unique=True)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expiry = models.DateTimeField(default=default_expiry)

    def is_expired(self):
        return timezone.now() < self.expiry

    def __str__(self):
        return f"{self.email} ({self.code})"