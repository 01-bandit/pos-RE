from django.http import HttpResponse


def health(request):
    return HttpResponse("sales-ok")
