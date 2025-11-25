from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse
from ckeditor.fields import RichTextField

User = get_user_model()


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    slug = models.SlugField(unique=True, verbose_name="URL")
    description = models.TextField(blank=True, verbose_name="Описание")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children',
                               verbose_name="Родительская категория")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


class Ad(models.Model):
    AD_TYPES = [
        ('sell', '🎯 Продажа'),
        ('buy', '🛒 Покупка'),
        ('rent', '🏠 Аренда'),
        ('service', '💼 Услуга'),
    ]

    STATUS_CHOICES = [
        ('active', '✅ Активно'),
        ('sold', '💰 Продано'),
        ('closed', '❌ Закрыто'),
        ('expired', '⏰ Истекло'),
    ]

    title = models.CharField(max_length=200, verbose_name="Заголовок")
    description = RichTextField(verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Цена")
    ad_type = models.CharField(max_length=10, choices=AD_TYPES, verbose_name="Тип объявления")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='ads', verbose_name="Категория")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ads', verbose_name="Автор")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active', verbose_name="Статус")
    location = models.CharField(max_length=100, verbose_name="Местоположение")
    views_count = models.PositiveIntegerField(default=0, verbose_name="Количество просмотров")
    is_negotiable = models.BooleanField(default=False, verbose_name="Торг уместен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name="Действует до")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Объявление"
        verbose_name_plural = "Объявления"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('ads:ad_detail', kwargs={'pk': self.pk})

    def get_main_image(self):

        main_image = self.images.filter(is_main=True).first()
        if main_image and main_image.image:
            return main_image.image.url

        first_image = self.images.first()
        if first_image and first_image.image:
            return first_image.image.url

        return '/static/images/no-image.jpg'

    def increment_views(self):
        self.views_count += 1
        self.save()


class AdImage(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='images', verbose_name="Объявление")
    image = models.ImageField(upload_to='ads/images/%Y/%m/%d/', verbose_name="Изображение")
    is_main = models.BooleanField(default=False, verbose_name="Главное изображение")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")

    class Meta:
        verbose_name = "Изображение объявления"
        verbose_name_plural = "Изображения объявлений"

    def save(self, *args, **kwargs):
        if self.is_main:
            # Убираем главный статус у других изображений этого объявления
            AdImage.objects.filter(ad=self.ad, is_main=True).update(is_main=False)
        super().save(*args, **kwargs)


class FavoriteAd(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name="Пользователь")
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='favorited_by', verbose_name="Объявление")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    class Meta:
        unique_together = ['user', 'ad']
        verbose_name = "Избранное"
        verbose_name_plural = "Избранные"


class Review(models.Model):
    RATING_CHOICES = [
        (1, '⭐'),
        (2, '⭐⭐'),
        (3, '⭐⭐⭐'),
        (4, '⭐⭐⭐⭐'),
        (5, '⭐⭐⭐⭐⭐'),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews',
                               verbose_name="Автор отзыва")
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews',
                                  verbose_name="Получатель")
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='reviews', verbose_name="Объявление")
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, verbose_name="Рейтинг")
    comment = models.TextField(verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_approved = models.BooleanField(default=True, verbose_name="Одобрено")

    class Meta:
        unique_together = ['author', 'ad']
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.recipient.update_rating()