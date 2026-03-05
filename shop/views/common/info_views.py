from django.shortcuts import render,redirect

def delivery(request):
    return render(request, 'shop/delivery.html')

def guarantee(request):
    return render(request, 'shop/guarantee.html')


def reviews(request):
    return redirect('/presentation/4')


def contacts(request):
    return render(request, 'shop/contacts.html')



