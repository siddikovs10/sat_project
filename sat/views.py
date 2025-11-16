from django.views.generic import TemplateView, ListView, DetailView
from django.views import View
from django.contrib.auth.views import LoginView
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Test, Question, TestResult, UserAnswer, User, EmailVerification
from django.shortcuts import redirect, render
from django.http import JsonResponse
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import logout
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .utils import send_verification_code, check_test_answers
from django.contrib.auth import login
from django.utils import timezone
from datetime import timedelta


class HomeView(TemplateView):
    template_name = "sat/home.html"

class TestsView(LoginRequiredMixin, ListView):
    model = Test
    template_name = "sat/tests.html"
    context_object_name = "tests"

class UserLoginView(LoginView):
    template_name = "registration/login.html"
    

class RegisterStep1View(View):
    template_name = "registration/register-step1.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        email = request.POST.get("email")
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("register_step1")
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("register_step1")

        code = send_verification_code(email)

        verification, created = EmailVerification.objects.update_or_create(
            email=email,
            defaults={"code": code}
        )

        request.session['reg_email'] = email
        request.session['reg_username'] = username
        request.session['reg_password'] = password

        return redirect("register_step2")


def resend_verification_code(request):
    email = request.session.get("reg_email")
    if not email:
        messages.error(request, "No email found in session. Please start registration again.")
        return redirect("register_step1")

    code = send_verification_code(email)

    verification, created = EmailVerification.objects.update_or_create(
        email=email,
        defaults={
            "code": code,
            "expiry": timezone.now() + timedelta(minutes=10)
        }
    )

    messages.success(request, f"Verification code resent to {email}")
    return redirect("register_step2")


class RegisterStep2View(View):
    template_name = "registration/register-step2.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        code_input = request.POST.get("code")
        email = request.session.get("reg_email")

        if not email:
            messages.error(request, f"Session expired. Please start again.")
            return redirect("register_step1")

        verification = EmailVerification.objects.filter(email=email).order_by('-created_at').first()
        if not verification:
            messages.error(request, "Verification code not found.")
            return redirect("register_step1")

        if not verification.expiry and timezone.now() > verification.expiry:
            verification.delete()
            messages.error(request, f"{verification.expiry and timezone.now() , verification.expiry, timezone.now() < verification.expiry}Verification code expired. Please request a new one.")
            return redirect("register_step1")

        if verification.code != code_input:
            messages.error(request, f"{code_input, verification.code}. Incorrect verification code.")
            return redirect("register_step2")

        username = request.session.get("reg_username")
        password = request.session.get("reg_password")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        verification.delete()
        login(request, user)

        request.session.pop('reg_email', None)
        request.session.pop('reg_username', None)
        request.session.pop('reg_password', None)

        return redirect("home")


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "sat/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_results = TestResult.objects.filter(user=self.request.user).order_by('-completed_at')
        
        total_tests = user_results.count()
        total_points = sum(r.score for r in user_results if r.score)
        avg_accuracy = round(sum(r.score for r in user_results if r.score)/total_tests) if total_tests else 0
        
        context.update({
            "user_results": user_results[:5],
            "total_tests": total_tests,
            "total_points": total_points,
            "avg_accuracy": avg_accuracy,
        })
        return context

class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "sat/profile.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["user"] = self.request.user
        return context

    def post(self, request, *args, **kwargs):
        user = request.user
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.username = request.POST.get("username")
        user.email = request.POST.get("email")
        
        password = request.POST.get("password")
        if password:
            user.set_password(password)
            update_session_auth_hash(request, user)

        if request.FILES.get("profile_image"):
            user.profile_image = request.FILES.get("profile_image")

        user.save()
        return JsonResponse({"success": True})

class SubmitResultView(LoginRequiredMixin, View):
    def post(self, request, test_id):
        test = get_object_or_404(Test, id=test_id)

        user_answers = {}
        for key, value in request.POST.items():
            if key.startswith("answer_"):
                qid = key.split("_")[1]
                user_answers[qid] = value

        if not user_answers:
            return HttpResponseBadRequest("No answers submitted")

        result_data = check_test_answers(test, user_answers)

        result = TestResult.objects.create(
            user=request.user,
            test=test,
            correct_answers=result_data["correct"],
            wrong_answers=result_data["wrong"],
            score=result_data["score"],
            duration_used=int(request.POST.get("duration", 0))
        )

        for qid, ans in user_answers.items():
            question = get_object_or_404(test.questions, id=int(qid))
            UserAnswer.objects.create(
                result=result,
                question=question,
                user_answer=ans,
                is_correct=(ans == question.real_answer)
            )

        context = {
            "result": result,
            "wrong_questions": result_data["wrong_list"],
            "test": test
        }
        return render(request, "sat/results.html", context)




class TestView(LoginRequiredMixin, DetailView):
    model = Test
    template_name = "sat/test.html"
    context_object_name = "test"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        test = self.get_object()

        context["questions"] = test.questions.all().order_by("id")

        context["duration_seconds"] = test.duration_minutes * 60

        return context


class TestDetailView(LoginRequiredMixin, TemplateView):
    template_name = "sat/test-detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        test_id = self.kwargs.get("test_id")
        test = get_object_or_404(Test, id=test_id)

        context["test"] = test
        context["questions"] = test.questions.all().order_by("id")
        context["duration_seconds"] = test.duration_minutes * 60
        return context



def logout_view(request):
    logout(request)
    return redirect('home')


from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json

@csrf_exempt
def verify_test_password(request, test_id):
    if request.method != "POST":
        return JsonResponse({"success": False}, status=400)

    test = get_object_or_404(Test, id=test_id)
    data = json.loads(request.body)
    password = data.get("password")

    if password == test.private_password:
        return JsonResponse({
            "success": True,
            "redirect_url": f"/test/{test_id}/detail/"
        })
    return JsonResponse({"success": False})
