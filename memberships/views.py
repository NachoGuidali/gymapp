from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Membership, MembershipPlan

@login_required
def membership_list(request):
    memberships = Membership.objects.filter(user=request.user, tenant=request.tenant).select_related('plan')
    return render(request, 'memberships/list.html', {'memberships': memberships})

@login_required
def plan_list(request):
    plans = MembershipPlan.objects.filter(tenant=request.tenant, is_active=True)
    return render(request, 'memberships/plans.html', {'plans': plans})

@login_required
def create_membership(request):
    if request.method == 'POST':
        plan_id = request.POST.get('plan_id')
        plan = get_object_or_404(MembershipPlan, pk=plan_id, tenant=request.tenant)
        today = timezone.now().date()
        Membership.objects.create(
            tenant=request.tenant,
            user=request.user,
            plan=plan,
            start_date=today,
            end_date=today + timedelta(days=30),
        )
        messages.success(request, 'Membresía activada.')
        return redirect('memberships:list')
    return redirect('memberships:plans')
