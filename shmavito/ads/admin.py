from django.contrib import admin
from .models import Category, Ad, AdImage, FavoriteAd, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'parent', 'description')
    list_filter = ('parent',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)

@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'ad_type', 'price', 'status', 'location', 'views_count', 'created_at')
    list_filter = ('ad_type', 'status', 'category', 'created_at')
    search_fields = ('title', 'description', 'author__username', 'location')
    readonly_fields = ('views_count', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'author', 'category')
        }),
        ('Цена и тип', {
            'fields': ('price', 'ad_type', 'is_negotiable')
        }),
        ('Дополнительно', {
            'fields': ('status', 'location', 'expires_at')
        }),
        ('Статистика', {
            'fields': ('views_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

class AdImageInline(admin.TabularInline):
    model = AdImage
    extra = 1
    fields = ('image', 'is_main', 'created_at')
    readonly_fields = ('created_at',)

@admin.register(AdImage)
class AdImageAdmin(admin.ModelAdmin):
    list_display = ('ad', 'image', 'is_main', 'created_at')
    list_filter = ('is_main', 'created_at')
    search_fields = ('ad__title',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

@admin.register(FavoriteAd)
class FavoriteAdAdmin(admin.ModelAdmin):
    list_display = ('user', 'ad', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'ad__title')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author', 'recipient', 'ad', 'rating', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved', 'created_at')
    search_fields = ('author__username', 'recipient__username', 'ad__title', 'comment')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('author', 'recipient', 'ad')
        }),
        ('Отзыв', {
            'fields': ('rating', 'comment', 'is_approved')
        }),
        ('Дата', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )