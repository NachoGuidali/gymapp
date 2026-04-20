from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Reservation
from activities.models import TimeSlot

@login_required
def reservation_list(request):
    reservations = Reservation.objects.filter(user=request.user).select_related('slot__activity')
    return render(request, 'reservations/list.html', {'reservations': reservations})

@login_required
def create_reservation(request, slot_id):
    slot = get_object_or_404(TimeSlot, pk=slot_id, activity__tenant=request.tenant)
    if slot.is_full:
        messages.error(request, 'No hay lugares disponibles en este turno.')
        return redirect('reservations:list')
    if Reservation.objects.filter(user=request.user, slot=slot).exists():
        messages.warning(request, 'Ya tenés una reserva en este turno.')
        return redirect('reservations:list')
    if request.method == 'POST':
        reservation = Reservation.objects.create(
            tenant=request.tenant,
            user=request.user,
            slot=slot,
            status=Reservation.STATUS_PENDING,
        )
        messages.success(request, 'Reserva creada con éxito.')
        return redirect('reservations:list')
    return render(request, 'reservations/confirm.html', {'slot': slot})

@login_required
def cancel_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    if request.method == 'POST' and reservation.is_cancellable:
        reservation.status = Reservation.STATUS_CANCELLED
        reservation.save()
        messages.success(request, 'Reserva cancelada.')
    return redirect('reservations:list')
