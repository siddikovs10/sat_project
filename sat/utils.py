from django.core.mail import send_mail
from .models import Question
import random
from django.conf import settings

def send_verification_code(email):
    code = str(random.randint(100000, 999999))

    send_mail(
        subject="Your SATEST Verification Code",
        message=f"Your verification code is: {code}",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[email],
        fail_silently=False,
    )

    return code


def check_test_answers(test, user_answers: dict):
    """
    test = Test modeli instance
    user_answers = {'12': 'A', '13': 'C', ...}
    """

    questions = Question.objects.filter(test=test)

    correct = 0
    wrong = 0
    wrong_question_ids = []

    for q in questions:
        qid = str(q.id)
        if qid in user_answers:
            user_answer = user_answers[qid]

            if user_answer == q.real_answer:
                correct += 1
            else:
                wrong += 1
                wrong_question_ids.append(q.id)
        else:
            wrong += 1
            wrong_question_ids.append(q.id)

    total = correct + wrong
    score = round((correct / total) * 100, 2) if total > 0 else 0

    return {
        "correct": correct,
        "wrong": wrong,
        "wrong_list": wrong_question_ids,
        "score": score,
    }
