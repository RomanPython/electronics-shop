from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from shop.forms import CustomUserCreationForm, CustomLoginForm
from shop.models import CustomUser
import re

def normalize_phone(phone):
    digits = re.sub(r'\D', '', phone)
    if digits.startswith('8') and len(digits) == 11:
        digits = '7' + digits[1:]
    elif digits.startswith('9') and len(digits) == 10:
        digits = '7' + digits
    elif digits.startswith('7') and len(digits) == 11:
        pass
    else:
        return phone
    return f'+{digits}'

def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("shop:login")
    else:
        form = CustomUserCreationForm()
    return render(request, "registration/register.html", {"form": form})

def login_view(request):
    error = ""
    if request.method == "POST":
        form = CustomLoginForm(request.POST)
        if form.is_valid():
            login_value = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            user_obj = None

            norm_phone = normalize_phone(login_value)

            # Поиск по телефону
            try:
                if norm_phone.startswith('+7') and len(norm_phone) == 12:
                    user_obj = CustomUser.objects.get(phone=norm_phone)
            except CustomUser.DoesNotExist:
                pass

            # Поиск по email
            if not user_obj:
                try:
                    user_obj = CustomUser.objects.get(email=login_value)
                except CustomUser.DoesNotExist:
                    pass

            username = user_obj.username if user_obj else norm_phone
            user = authenticate(request, username=username, password=password)

            if user and user.is_active:
                login(request, user)
                return redirect("/")
            else:
                error = "Неверный логин или пароль"
    else:
        form = CustomLoginForm()

    return render(request, "registration/login.html", {"form": form, "error": error})

def logout_view(request):
    logout(request)
    return redirect('/')   #  на главную
