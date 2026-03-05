from django import forms
from .models import CustomUser, Order, Review
import re


class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        min_length=8,
    )
    password2 = forms.CharField(
        label="Пароль еще раз",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        min_length=8,
    )

    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "phone", "email")
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'id': 'phone-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def clean_first_name(self):
        first_name = (self.cleaned_data.get("first_name") or "").strip()
        if not first_name:
            raise forms.ValidationError("Укажите имя.")
        if not re.match(r'^[А-Яа-яЁёA-Za-z\- ]+$', first_name):
            raise forms.ValidationError("Имя может содержать только буквы, пробел и дефис.")
        return first_name

    def clean_last_name(self):
        last_name = (self.cleaned_data.get("last_name") or "").strip()
        if not last_name:
            raise forms.ValidationError("Укажите фамилию.")
        if not re.match(r'^[А-Яа-яЁёA-Za-z\- ]+$', last_name):
            raise forms.ValidationError("Фамилия может содержать только буквы, пробел и дефис.")
        return last_name

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        digits = re.sub(r'[^\d+]', '', phone)
        if not digits.startswith('+7') or len(digits) != 12:
            raise forms.ValidationError("Введите телефон в формате: +7-XXX-XXX-XX-XX")
        if CustomUser.objects.filter(phone=digits).exists():
            raise forms.ValidationError("Пользователь с таким телефоном уже зарегистрирован.")
        return digits

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с таким E‑mail уже зарегистрирован.")
        return email

    def clean_password2(self):
        password1 = (self.cleaned_data.get("password1") or "").strip()
        password2 = (self.cleaned_data.get("password2") or "").strip()

        if password1 != password2:
            raise forms.ValidationError("Пароли не совпадают.")
        if len(password1) < 8:
            raise forms.ValidationError("Пароль должен быть не короче 8 символов.")
        if password1.isdigit():
            raise forms.ValidationError("Пароль не должен состоять только из цифр.")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.username = self.cleaned_data["phone"]
        if commit:
            user.save()
        return user


class CustomLoginForm(forms.Form):
    username = forms.CharField(
        label="Телефон или E‑mail",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'phone', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'id': 'phone-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        digits = re.sub(r'[^\d+]', '', phone)
        if not digits.startswith('+7') or len(digits) != 12:
            raise forms.ValidationError("Введите телефон в формате: +7-XXX-XXX-XX-XX")
        return digits


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'first_name', 'last_name', 'email', 'address',
            'postal_code', 'city', 'delivery_method',
            'payment_method', 'comment'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'delivery_method': forms.Select(attrs={'class': 'form-select'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        delivery_method = cleaned_data.get("delivery_method")
        if delivery_method == "courier":
            for field in ["postal_code", "city", "address"]:
                if not cleaned_data.get(field):
                    self.add_error(field, "Обязательное поле.")
        return cleaned_data


class OneClickOrderForm(forms.Form):
    phone = forms.CharField(
        label='Телефон',
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    name = forms.CharField(
        label='Имя',
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = re.sub(r'[^\d+]', '', phone)
        if not digits.startswith('+7') or len(digits) != 12:
            raise forms.ValidationError("Введите телефон в формате: +7-XXX-XXX-XX-XX")
        return digits


# форма отзыва/рейтинга
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.NumberInput(attrs={
                'min': 1,
                'max': 5,
                'class': 'form-control',
            }),
            'text': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Поделитесь впечатлением о товаре',
            }),
        }
        labels = {
            'rating': 'Оценка (1–5)',
            'text': 'Отзыв',
        }
