from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Профиль'


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'phone_number', 'rating', 'reviews_count', 'is_staff', 'is_active',
                    'created_at')
    list_filter = ('is_staff', 'is_active', 'created_at')
    search_fields = ('username', 'email', 'phone_number')
    readonly_fields = ('created_at', 'last_login', 'date_joined')
    ordering = ('-created_at',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('username', 'email', 'password')
        }),
        ('Персональная информация', {
            'fields': ('first_name', 'last_name', 'phone_number', 'avatar')
        }),
        ('Рейтинг', {
            'fields': ('rating', 'reviews_count')
        }),
        ('Права доступа', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Важные даты', {
            'fields': ('last_login', 'date_joined', 'created_at'),
            'classes': ('collapse',)
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'is_staff', 'is_active')}
         ),
    )

    inlines = [UserProfileInline]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'location', 'birth_date', 'email_confirmed')
    list_filter = ('email_confirmed', 'birth_date')
    search_fields = ('user__username', 'user__email', 'location', 'bio')
    fieldsets = (
        ('Пользователь', {
            'fields': ('user',)
        }),
        ('Информация о профиле', {
            'fields': ('bio', 'location', 'birth_date')
        }),
        ('Подтверждение', {
            'fields': ('email_confirmed',)
        }),
    )