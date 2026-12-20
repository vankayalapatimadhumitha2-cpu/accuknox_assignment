from django.http import JsonResponse

from . import proofs


def q1(request):
    return JsonResponse(proofs.q1_sync_or_async())


def q2(request):
    return JsonResponse(proofs.q2_same_thread())


def q3(request):
    return JsonResponse(proofs.q3_same_transaction())
