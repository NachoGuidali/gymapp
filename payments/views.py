import json
import mercadopago
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Payment
from reservations.models import Reservation
from memberships.models import Membership

@login_required
def payment_list(request):
    payments = Payment.objects.filter(user=request.user, tenant=request.tenant)
    return render(request, 'payments/list.html', {'payments': payments})

@login_required
def create_payment(request, type, object_id):
    sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)
    if type == 'reservation':
        obj = get_object_or_404(Reservation, pk=object_id, user=request.user)
        amount = float(obj.slot.activity.price)
        title = f"Reserva - {obj.slot.activity.name}"
        payment = Payment.objects.create(
            tenant=request.tenant, user=request.user,
            payment_type=Payment.TYPE_RESERVATION, method=Payment.METHOD_ONLINE,
            amount=amount, reservation=obj,
        )
    else:
        obj = get_object_or_404(Membership, pk=object_id, user=request.user)
        amount = float(obj.plan.price)
        title = f"Membresía - {obj.plan.name}"
        payment = Payment.objects.create(
            tenant=request.tenant, user=request.user,
            payment_type=Payment.TYPE_MEMBERSHIP, method=Payment.METHOD_ONLINE,
            amount=amount, membership=obj,
        )

    preference_data = {
        "items": [{"title": title, "quantity": 1, "unit_price": amount}],
        "external_reference": str(payment.pk),
        "back_urls": {
            "success": request.build_absolute_uri('/payments/mp/success/'),
            "failure": request.build_absolute_uri('/payments/mp/failure/'),
            "pending": request.build_absolute_uri('/payments/mp/pending/'),
        },
        "auto_return": "approved",
    }
    preference_response = sdk.preference().create(preference_data)
    preference = preference_response["response"]
    payment.mp_preference_id = preference["id"]
    payment.save()
    return redirect(preference["init_point"])

def mp_success(request):
    payment_id = request.GET.get('payment_id')
    external_ref = request.GET.get('external_reference')
    if external_ref:
        try:
            payment = Payment.objects.get(pk=external_ref)
            payment.status = Payment.STATUS_APPROVED
            payment.mp_payment_id = payment_id or ''
            payment.paid_at = timezone.now()
            payment.save()
            if payment.reservation:
                payment.reservation.status = 'confirmed'
                payment.reservation.save()
        except Payment.DoesNotExist:
            pass
    return render(request, 'payments/success.html')

def mp_failure(request):
    return render(request, 'payments/failure.html')

def mp_pending(request):
    return render(request, 'payments/pending.html')

@csrf_exempt
def mp_webhook(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        if data.get('type') == 'payment':
            sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)
            mp_payment = sdk.payment().get(data['data']['id'])['response']
            ext_ref = mp_payment.get('external_reference')
            status = mp_payment.get('status')
            if ext_ref:
                try:
                    payment = Payment.objects.get(pk=ext_ref)
                    if status == 'approved':
                        payment.status = Payment.STATUS_APPROVED
                        payment.paid_at = timezone.now()
                        payment.save()
                except Payment.DoesNotExist:
                    pass
    return HttpResponse(status=200)
