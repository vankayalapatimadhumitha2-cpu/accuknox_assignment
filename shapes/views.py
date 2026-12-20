from django.http import JsonResponse

from .rectangle import Rectangle


def demo(request):
    length = int(request.GET.get("length", 10))
    width = int(request.GET.get("width", 5))
    return JsonResponse({"iteration": list(Rectangle(length, width))})
