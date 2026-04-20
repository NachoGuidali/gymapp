from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone

from accounts.models import User
from activities.models import Activity, Schedule, TimeSlot
from core.models import Tenant
from memberships.models import Membership, MembershipPlan
from payments.models import Payment
from reservations.models import Reservation

from .forms import (
    ActivityForm, ScheduleForm, GenerateSlotsForm,
    MembershipPlanForm, AssignMembershipForm,
    RegisterPaymentForm, TenantConfigForm, AddMemberForm,
)


def owner_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_owner:
            messages.error(request, 'No tenés permisos para acceder a esta sección.')
            return redirect('home')
        if not request.tenant:
            messages.error(request, 'No hay un establecimiento configurado.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Overview ─────────────────────────────────────────────────────────────────

@owner_required
def index(request):
    tenant = request.tenant
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())

    today_reservations = Reservation.objects.filter(tenant=tenant, slot__date=today)
    active_memberships = Membership.objects.filter(tenant=tenant, status='active', end_date__gte=today)
    pending_payments = Payment.objects.filter(tenant=tenant, status='pending')
    today_revenue = Payment.objects.filter(
        tenant=tenant, status='approved', paid_at__date=today
    ).aggregate(total=Sum('amount'))['total'] or 0
    week_revenue = Payment.objects.filter(
        tenant=tenant, status='approved', paid_at__date__gte=week_start
    ).aggregate(total=Sum('amount'))['total'] or 0

    recent_reservations = today_reservations.select_related('user', 'slot__activity').order_by('slot__start_time')[:10]
    expiring_memberships = Membership.objects.filter(
        tenant=tenant, status='active',
        end_date__range=[today, today + timedelta(days=7)]
    ).select_related('user', 'plan')

    context = {
        'today_reservations_count': today_reservations.count(),
        'active_memberships_count': active_memberships.count(),
        'pending_payments_count': pending_payments.count(),
        'today_revenue': today_revenue,
        'week_revenue': week_revenue,
        'recent_reservations': recent_reservations,
        'expiring_memberships': expiring_memberships,
        'today': today,
    }
    return render(request, 'panel/index.html', context)


# ── Actividades ───────────────────────────────────────────────────────────────

@owner_required
def activity_list(request):
    activities = Activity.objects.filter(tenant=request.tenant).annotate(
        total_slots=Count('slots', filter=Q(slots__date__gte=timezone.now().date()))
    )
    return render(request, 'panel/activities/list.html', {'activities': activities})


@owner_required
def activity_create(request):
    form = ActivityForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        activity = form.save(commit=False)
        activity.tenant = request.tenant
        activity.save()
        messages.success(request, f'Actividad "{activity.name}" creada.')
        return redirect('panel:activity_detail', pk=activity.pk)
    return render(request, 'panel/activities/form.html', {'form': form, 'title': 'Nueva actividad'})


@owner_required
def activity_detail(request, pk):
    activity = get_object_or_404(Activity, pk=pk, tenant=request.tenant)
    schedules = activity.schedules.all()
    today = timezone.now().date()
    upcoming_slots = activity.slots.filter(date__gte=today).order_by('date', 'start_time')[:20]
    return render(request, 'panel/activities/detail.html', {
        'activity': activity,
        'schedules': schedules,
        'upcoming_slots': upcoming_slots,
    })


@owner_required
def activity_edit(request, pk):
    activity = get_object_or_404(Activity, pk=pk, tenant=request.tenant)
    form = ActivityForm(request.POST or None, request.FILES or None, instance=activity)
    if form.is_valid():
        form.save()
        messages.success(request, 'Actividad actualizada.')
        return redirect('panel:activity_detail', pk=activity.pk)
    return render(request, 'panel/activities/form.html', {'form': form, 'title': 'Editar actividad', 'activity': activity})


@owner_required
def activity_toggle(request, pk):
    activity = get_object_or_404(Activity, pk=pk, tenant=request.tenant)
    activity.is_active = not activity.is_active
    activity.save()
    messages.success(request, f'Actividad {"activada" if activity.is_active else "desactivada"}.')
    return redirect('panel:activity_list')


# ── Horarios (Schedule) ───────────────────────────────────────────────────────

@owner_required
def schedule_create(request, activity_pk):
    activity = get_object_or_404(Activity, pk=activity_pk, tenant=request.tenant)
    form = ScheduleForm(request.POST or None)
    if form.is_valid():
        schedule = form.save(commit=False)
        schedule.activity = activity
        schedule.save()
        messages.success(request, 'Horario agregado.')
        return redirect('panel:activity_detail', pk=activity.pk)
    return render(request, 'panel/activities/schedule_form.html', {'form': form, 'activity': activity})


@owner_required
def schedule_delete(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk, activity__tenant=request.tenant)
    activity_pk = schedule.activity.pk
    if request.method == 'POST':
        schedule.delete()
        messages.success(request, 'Horario eliminado.')
    return redirect('panel:activity_detail', pk=activity_pk)


# ── Turnos (TimeSlots) ────────────────────────────────────────────────────────

@owner_required
def generate_slots(request, activity_pk):
    activity = get_object_or_404(Activity, pk=activity_pk, tenant=request.tenant)
    form = GenerateSlotsForm(request.POST or None)
    created = 0
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
        schedules = activity.schedules.filter(is_active=True)
        if not schedules.exists():
            messages.error(request, 'La actividad no tiene horarios configurados.')
        else:
            current = date_from
            while current <= date_to:
                for schedule in schedules.filter(day_of_week=current.weekday()):
                    _, was_created = TimeSlot.objects.get_or_create(
                        activity=activity,
                        date=current,
                        start_time=schedule.start_time,
                        defaults={
                            'end_time': schedule.end_time,
                            'capacity': activity.capacity,
                        }
                    )
                    if was_created:
                        created += 1
                current += timedelta(days=1)
            messages.success(request, f'{created} turno{"s" if created != 1 else ""} generado{"s" if created != 1 else ""}.')
            return redirect('panel:activity_detail', pk=activity.pk)
    return render(request, 'panel/activities/generate_slots.html', {
        'form': form, 'activity': activity, 'created': created,
    })


@owner_required
def slot_delete(request, pk):
    slot = get_object_or_404(TimeSlot, pk=pk, activity__tenant=request.tenant)
    activity_pk = slot.activity.pk
    if request.method == 'POST':
        if slot.reservations.filter(status__in=['pending', 'confirmed']).exists():
            messages.error(request, 'No podés eliminar un turno con reservas activas.')
        else:
            slot.delete()
            messages.success(request, 'Turno eliminado.')
    return redirect('panel:activity_detail', pk=activity_pk)


# ── Socios ────────────────────────────────────────────────────────────────────

@owner_required
def member_list(request):
    tenant = request.tenant
    today = timezone.now().date()
    q = request.GET.get('q', '')
    members = User.objects.filter(tenant=tenant, role=User.ROLE_CLIENT)
    if q:
        members = members.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q)
        )
    members = members.prefetch_related('memberships').order_by('first_name', 'last_name')
    return render(request, 'panel/members/list.html', {'members': members, 'q': q})


@owner_required
def member_detail(request, pk):
    member = get_object_or_404(User, pk=pk, tenant=request.tenant, role=User.ROLE_CLIENT)
    memberships = member.memberships.filter(tenant=request.tenant).select_related('plan').order_by('-start_date')
    reservations = member.reservations.filter(tenant=request.tenant).select_related('slot__activity').order_by('-created_at')[:20]
    payments = member.payments.filter(tenant=request.tenant).order_by('-created_at')[:20]
    return render(request, 'panel/members/detail.html', {
        'member': member,
        'memberships': memberships,
        'reservations': reservations,
        'payments': payments,
    })


@owner_required
def member_add(request):
    form = AddMemberForm(request.POST or None)
    if form.is_valid():
        email = form.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Ya existe un usuario con ese email.')
        else:
            import secrets, string
            password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
            user = User.objects.create_user(
                username=email,
                email=email,
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                phone=form.cleaned_data.get('phone', ''),
                role=User.ROLE_CLIENT,
                tenant=request.tenant,
                password=password,
            )
            messages.success(request, f'Socio {user.get_full_name()} agregado. Contraseña temporal: {password}')
            return redirect('panel:member_detail', pk=user.pk)
    return render(request, 'panel/members/add.html', {'form': form})


# ── Membresías ────────────────────────────────────────────────────────────────

@owner_required
def membership_plan_list(request):
    plans = MembershipPlan.objects.filter(tenant=request.tenant).annotate(
        active_count=Count('memberships', filter=Q(memberships__status='active'))
    )
    return render(request, 'panel/memberships/plan_list.html', {'plans': plans})


@owner_required
def membership_plan_create(request):
    form = MembershipPlanForm(request.POST or None)
    if form.is_valid():
        plan = form.save(commit=False)
        plan.tenant = request.tenant
        plan.save()
        messages.success(request, f'Plan "{plan.name}" creado.')
        return redirect('panel:membership_plan_list')
    return render(request, 'panel/memberships/plan_form.html', {'form': form, 'title': 'Nuevo plan'})


@owner_required
def membership_plan_edit(request, pk):
    plan = get_object_or_404(MembershipPlan, pk=pk, tenant=request.tenant)
    form = MembershipPlanForm(request.POST or None, instance=plan)
    if form.is_valid():
        form.save()
        messages.success(request, 'Plan actualizado.')
        return redirect('panel:membership_plan_list')
    return render(request, 'panel/memberships/plan_form.html', {'form': form, 'title': 'Editar plan', 'plan': plan})


@owner_required
def membership_list(request):
    today = timezone.now().date()
    status_filter = request.GET.get('status', '')
    memberships = Membership.objects.filter(tenant=request.tenant).select_related('user', 'plan').order_by('-start_date')
    if status_filter:
        memberships = memberships.filter(status=status_filter)
    return render(request, 'panel/memberships/list.html', {
        'memberships': memberships,
        'status_filter': status_filter,
        'today': today,
    })


@owner_required
def membership_assign(request):
    form = AssignMembershipForm(request.tenant, request.POST or None)
    if form.is_valid():
        start = form.cleaned_data['start_date']
        membership = Membership.objects.create(
            tenant=request.tenant,
            user=form.cleaned_data['user'],
            plan=form.cleaned_data['plan'],
            start_date=start,
            end_date=start + timedelta(days=30),
        )
        messages.success(request, f'Membresía asignada a {membership.user.get_full_name() or membership.user.email}.')
        return redirect('panel:member_detail', pk=membership.user.pk)
    return render(request, 'panel/memberships/assign.html', {'form': form})


@owner_required
def membership_cancel(request, pk):
    membership = get_object_or_404(Membership, pk=pk, tenant=request.tenant)
    if request.method == 'POST':
        membership.status = Membership.STATUS_SUSPENDED
        membership.save()
        messages.success(request, 'Membresía suspendida.')
    return redirect('panel:member_detail', pk=membership.user.pk)


# ── Reservas ──────────────────────────────────────────────────────────────────

@owner_required
def reservation_list(request):
    today = timezone.now().date()
    date_filter = request.GET.get('date', str(today))
    status_filter = request.GET.get('status', '')
    try:
        from datetime import date
        filter_date = date.fromisoformat(date_filter)
    except ValueError:
        filter_date = today

    reservations = Reservation.objects.filter(
        tenant=request.tenant, slot__date=filter_date
    ).select_related('user', 'slot__activity').order_by('slot__start_time', 'user__first_name')

    if status_filter:
        reservations = reservations.filter(status=status_filter)

    return render(request, 'panel/reservations/list.html', {
        'reservations': reservations,
        'filter_date': filter_date,
        'status_filter': status_filter,
        'today': today,
    })


@owner_required
def reservation_confirm(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, tenant=request.tenant)
    if request.method == 'POST':
        reservation.status = Reservation.STATUS_CONFIRMED
        reservation.save()
        messages.success(request, 'Reserva confirmada.')
    return redirect('panel:reservation_list')


@owner_required
def reservation_cancel(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, tenant=request.tenant)
    if request.method == 'POST':
        reservation.status = Reservation.STATUS_CANCELLED
        reservation.save()
        messages.success(request, 'Reserva cancelada.')
    return redirect('panel:reservation_list')


# ── Pagos ─────────────────────────────────────────────────────────────────────

@owner_required
def payment_list(request):
    status_filter = request.GET.get('status', '')
    payments = Payment.objects.filter(tenant=request.tenant).select_related('user').order_by('-created_at')
    if status_filter:
        payments = payments.filter(status=status_filter)
    total = payments.filter(status='approved').aggregate(t=Sum('amount'))['t'] or 0
    return render(request, 'panel/payments/list.html', {
        'payments': payments,
        'status_filter': status_filter,
        'total': total,
    })


@owner_required
def payment_register(request):
    form = RegisterPaymentForm(request.tenant, request.POST or None)
    if form.is_valid():
        payment = Payment.objects.create(
            tenant=request.tenant,
            user=form.cleaned_data['user'],
            payment_type=form.cleaned_data['payment_type'],
            method=form.cleaned_data['method'],
            amount=form.cleaned_data['amount'],
            status=Payment.STATUS_APPROVED,
            notes=form.cleaned_data.get('notes', ''),
            paid_at=timezone.now(),
        )
        messages.success(request, f'Pago de ${payment.amount} registrado.')
        return redirect('panel:payment_list')
    return render(request, 'panel/payments/register.html', {'form': form})


@owner_required
def payment_approve(request, pk):
    payment = get_object_or_404(Payment, pk=pk, tenant=request.tenant)
    if request.method == 'POST':
        payment.status = Payment.STATUS_APPROVED
        payment.paid_at = timezone.now()
        payment.save()
        if payment.reservation:
            payment.reservation.status = Reservation.STATUS_CONFIRMED
            payment.reservation.save()
        messages.success(request, 'Pago aprobado.')
    return redirect('panel:payment_list')


# ── Configuración ─────────────────────────────────────────────────────────────

@owner_required
def config(request):
    tenant = request.tenant
    form = TenantConfigForm(request.POST or None, request.FILES or None, instance=tenant)
    if form.is_valid():
        form.save()
        messages.success(request, 'Configuración guardada.')
        return redirect('panel:config')
    return render(request, 'panel/config.html', {'form': form})
