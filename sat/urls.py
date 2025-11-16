from django.urls import path
from .views import HomeView, TestsView, TestDetailView, DashboardView, ProfileView, logout_view, LoginView, RegisterStep1View, RegisterStep2View, resend_verification_code, TestView, SubmitResultView, verify_test_password

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("tests/", TestsView.as_view(), name="tests"),
    path("login/", LoginView.as_view(), name="login"),
    path("register_step-1/", RegisterStep1View.as_view(), name="register_step1"),
    path("register_step-2/", RegisterStep2View.as_view(), name="register_step2"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("results/submit/<int:test_id>/", SubmitResultView.as_view(), name="result"),
    path("test/<int:pk>/", TestView.as_view(), name="start_test"),
    path("test/<int:test_id>/detail/", TestDetailView.as_view(), name="test-detail"),
    path("logout/", logout_view, name="logout"),
    path("resend_code/", resend_verification_code, name="resend_code"),
    path('tests/<int:test_id>/verify-password/', verify_test_password, name='verify_test_password'),

]
