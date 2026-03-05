from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from shop.models import CustomUser


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'phone', 'email']


@login_required
def profile_view(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Для доступа к профилю необходимо авторизоваться')
        return redirect('shop:login')

    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен')
            return redirect('shop:profile')
    else:
        form = UserProfileForm(instance=user)

    return render(request, 'shop/profile/profile.html', {'form': form})


@login_required
def profile_orders_view(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Для просмотра заказов необходимо авторизоваться')
        return redirect('shop:login')

    orders = request.user.order_set.all().order_by('-created')

    if not orders:
        messages.info(request, 'У вас пока нет оформленных заказов')

    return render(request, 'shop/profile/orders.html', {'orders': orders})
