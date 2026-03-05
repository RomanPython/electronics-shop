from django.http import JsonResponse
from shop.models import Subscriber

def subscribe(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        if not email:
            return JsonResponse({"success": False, "error": "Введите email"})
        if Subscriber.objects.filter(email=email).exists():
            return JsonResponse({"success": False, "error": "Этот email уже подписан"})
        Subscriber.objects.create(email=email)
        return JsonResponse({"success": True})
    return JsonResponse({"success": False, "error": "Доступно только через POST"})
