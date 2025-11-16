from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import User, Test, Question, UserAnswer, TestResult, EmailVerification



@admin.register(User)
class UserAdmin(ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    list_filter = ('is_staff', 'is_active')


@admin.register(Test)
class TestAdmin(ModelAdmin):
    list_display = ('name', 'visibility', 'difficulty', 'duration_minutes', 'created_at', 'updated_at')
    list_filter = ('visibility', 'difficulty')
    search_fields = ('name', 'description')


@admin.register(Question)
class QuestionAdmin(ModelAdmin):
    list_display = ('id', 'test', 'question_picture', 'real_answer')
    search_fields = ('real_answer',)
    list_filter = ('test',)


@admin.register(UserAnswer)
class UserAnswerAdmin(ModelAdmin):
    list_display = ('id', 'get_user', 'question', 'get_user_answer', 'is_correct')
    search_fields = ('result__user__username', 'question__test__name')
    list_filter = ('is_correct',)

    def get_user(self, obj):
        return obj.result.user.username
    get_user.short_description = 'User'

    def get_user_answer(self, obj):
        return obj.user_answer
    get_user_answer.short_description = 'User Answer'


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_user', 'test', 'score', 'correct_answers', 'wrong_answers', 'completed_at')
    list_filter = ('test',)
    search_fields = ('user__username', 'test__name')

    def get_user(self, obj):
        return obj.user.username
    get_user.short_description = 'User'


admin.site.register(EmailVerification)
