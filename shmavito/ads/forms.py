from django import forms
from .models import Ad, Category, Review


class AdForm(forms.ModelForm):
    class Meta:
        model = Ad
        fields = ['title', 'description', 'price', 'ad_type', 'category', 'location', 'is_negotiable']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите заголовок объявления'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Укажите цену'}),
            'ad_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Укажите местоположение'}),
            'is_negotiable': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title': 'Заголовок',
            'description': 'Описание',
            'price': 'Цена',
            'ad_type': 'Тип объявления',
            'category': 'Категория',
            'location': 'Местоположение',
            'is_negotiable': 'Торг уместен',
        }


class AdSearchForm(forms.Form):
    query = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Поиск объявлений...'
    }), label='Поиск')

    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Категория'
    )

    min_price = forms.DecimalField(required=False, widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Мин. цена'
    }), label='Минимальная цена')
    max_price = forms.DecimalField(required=False, widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Макс. цена'
    }), label='Максимальная цена')
    ad_type = forms.ChoiceField(
        choices=[('', 'Все типы')] + Ad.AD_TYPES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Тип объявления'
    )


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Оставьте ваш отзыв...'}),
        }
        labels = {
            'rating': 'Оценка',
            'comment': 'Комментарий',
        }