from django.shortcuts import render

def presentation(request, slide: int):
    template_name = f'slides/slide{slide}.html'
    return render(request, template_name, {'slide': slide})