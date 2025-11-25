from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Ad, Category, FavoriteAd, Review, AdImage
from .forms import AdForm, AdSearchForm, ReviewForm


def ad_list(request):
    ads = Ad.objects.filter(status='active').select_related('author', 'category').prefetch_related('images')

    # Простой поиск
    query = request.GET.get('query')
    if query:
        ads = ads.filter(title__icontains=query)

    paginator = Paginator(ads, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'ads/ad_list.html', {
        'page_obj': page_obj,
    })


def ad_detail(request, pk):
    ad = get_object_or_404(
        Ad.objects.select_related('author', 'category').prefetch_related('images'),
        pk=pk
    )

    if request.user != ad.author:
        ad.increment_views()

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = FavoriteAd.objects.filter(user=request.user, ad=ad).exists()

    review_form = None
    if request.user.is_authenticated and request.user != ad.author:
        review_form = ReviewForm()

    reviews = ad.reviews.filter(is_approved=True).select_related('author')

    return render(request, 'ads/ad_detail.html', {
        'ad': ad,
        'is_favorite': is_favorite,
        'review_form': review_form,
        'reviews': reviews,
    })


@login_required
def ad_create(request):
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)  # Добавляем request.FILES!
        if form.is_valid():
            ad = form.save(commit=False)
            ad.author = request.user
            ad.save()

            # Обработка изображений
            images = request.FILES.getlist('images')
            for i, image in enumerate(images):
                AdImage.objects.create(
                    ad=ad,
                    image=image,
                    is_main=(i == 0)
                )

            messages.success(request, '🎉 Объявление успешно создано!')
            return redirect('ads:ad_detail', pk=ad.pk)
        else:
            messages.error(request, '❌ Ошибка при создании объявления. Проверьте форму.')
    else:
        form = AdForm()

    return render(request, 'ads/ad_form.html', {'form': form})


@login_required
def ad_edit(request, pk):
    ad = get_object_or_404(Ad, pk=pk, author=request.user)

    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES, instance=ad)  # Добавляем request.FILES!
        if form.is_valid():
            form.save()

            # Обновление изображений
            images = request.FILES.getlist('images')
            for i, image in enumerate(images):
                AdImage.objects.create(
                    ad=ad,
                    image=image,
                    is_main=(i == 0 and not ad.images.exists())
                )

            messages.success(request, '✅ Объявление успешно обновлено!')
            return redirect('ads:ad_detail', pk=ad.pk)
    else:
        form = AdForm(instance=ad)

    return render(request, 'ads/ad_form.html', {'form': form, 'edit': True})


@login_required
def toggle_favorite(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    favorite, created = FavoriteAd.objects.get_or_create(user=request.user, ad=ad)

    if not created:
        favorite.delete()
        messages.success(request, '❌ Объявление удалено из избранного')
    else:
        messages.success(request, '⭐ Объявление добавлено в избранное')

    return redirect('ads:ad_detail', pk=pk)


@login_required
def add_review(request, pk):
    ad = get_object_or_404(Ad, pk=pk)

    if request.user == ad.author:
        messages.error(request, '❌ Вы не можете оставить отзыв на своё объявление')
        return redirect('ads:ad_detail', pk=pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.recipient = ad.author
            review.ad = ad
            review.save()
            messages.success(request, '⭐ Отзыв успешно добавлен!')

    return redirect('ads:ad_detail', pk=pk)