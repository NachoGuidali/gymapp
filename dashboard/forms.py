from django import forms
from django.utils import timezone
from datetime import timedelta
from activities.models import Activity, Schedule, TimeSlot
from memberships.models import MembershipPlan, Membership
from payments.models import Payment
from accounts.models import User
from core.models import Tenant


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = ['name', 'activity_type', 'description', 'image', 'capacity', 'duration_minutes', 'price', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Ej: Cancha 1, Yoga, CrossFit'}),
            'activity_type': forms.Select(attrs={'class': 'input-field'}),
            'description': forms.Textarea(attrs={'class': 'input-field', 'rows': 3}),
            'capacity': forms.NumberInput(attrs={'class': 'input-field', 'min': 1}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'input-field', 'min': 15}),
            'price': forms.NumberInput(attrs={'class': 'input-field', 'min': 0, 'step': '0.01'}),
        }


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['day_of_week', 'start_time', 'end_time', 'is_active']
        widgets = {
            'day_of_week': forms.Select(attrs={'class': 'input-field'}),
            'start_time': forms.TimeInput(attrs={'class': 'input-field', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'input-field', 'type': 'time'}),
        }


class GenerateSlotsForm(forms.Form):
    date_from = forms.DateField(
        label='Desde',
        widget=forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
        initial=timezone.now().date,
    )
    date_to = forms.DateField(
        label='Hasta',
        widget=forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
        initial=lambda: timezone.now().date() + timedelta(days=30),
    )

    def clean(self):
        cleaned = super().clean()
        d_from = cleaned.get('date_from')
        d_to = cleaned.get('date_to')
        if d_from and d_to:
            if d_to < d_from:
                raise forms.ValidationError('La fecha de fin debe ser posterior a la de inicio.')
            if (d_to - d_from).days > 90:
                raise forms.ValidationError('No podés generar turnos por más de 90 días a la vez.')
        return cleaned


class MembershipPlanForm(forms.ModelForm):
    class Meta:
        model = MembershipPlan
        fields = ['name', 'description', 'price', 'sessions_per_week', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input-field'}),
            'description': forms.Textarea(attrs={'class': 'input-field', 'rows': 2}),
            'price': forms.NumberInput(attrs={'class': 'input-field', 'min': 0, 'step': '0.01'}),
            'sessions_per_week': forms.NumberInput(attrs={'class': 'input-field', 'min': 1, 'placeholder': 'Vacío = ilimitado'}),
        }


class AssignMembershipForm(forms.Form):
    user = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label='Socio',
        widget=forms.Select(attrs={'class': 'input-field'}),
    )
    plan = forms.ModelChoiceField(
        queryset=MembershipPlan.objects.none(),
        label='Plan',
        widget=forms.Select(attrs={'class': 'input-field'}),
    )
    start_date = forms.DateField(
        label='Fecha de inicio',
        widget=forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
        initial=timezone.now().date,
    )

    def __init__(self, tenant, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(tenant=tenant, role=User.ROLE_CLIENT)
        self.fields['plan'].queryset = MembershipPlan.objects.filter(tenant=tenant, is_active=True)


class RegisterPaymentForm(forms.Form):
    METHOD_CHOICES = [
        (Payment.METHOD_CASH, 'Efectivo'),
        (Payment.METHOD_TRANSFER, 'Transferencia'),
    ]
    user = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label='Socio',
        widget=forms.Select(attrs={'class': 'input-field'}),
    )
    payment_type = forms.ChoiceField(
        choices=Payment.TYPE_CHOICES,
        label='Tipo',
        widget=forms.Select(attrs={'class': 'input-field'}),
    )
    method = forms.ChoiceField(
        choices=METHOD_CHOICES,
        label='Método',
        widget=forms.Select(attrs={'class': 'input-field'}),
    )
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2,
        label='Monto',
        widget=forms.NumberInput(attrs={'class': 'input-field', 'min': 0, 'step': '0.01'}),
    )
    notes = forms.CharField(
        required=False,
        label='Notas',
        widget=forms.Textarea(attrs={'class': 'input-field', 'rows': 2}),
    )

    def __init__(self, tenant, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].queryset = User.objects.filter(tenant=tenant, role=User.ROLE_CLIENT)


class TenantConfigForm(forms.ModelForm):
    class Meta:
        model = Tenant
        fields = ['name', 'logo', 'primary_color', 'address', 'phone', 'email']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input-field'}),
            'primary_color': forms.TextInput(attrs={'class': 'input-field', 'type': 'color'}),
            'address': forms.TextInput(attrs={'class': 'input-field'}),
            'phone': forms.TextInput(attrs={'class': 'input-field'}),
            'email': forms.EmailInput(attrs={'class': 'input-field'}),
        }


class AddMemberForm(forms.Form):
    first_name = forms.CharField(label='Nombre', widget=forms.TextInput(attrs={'class': 'input-field'}))
    last_name = forms.CharField(label='Apellido', widget=forms.TextInput(attrs={'class': 'input-field'}))
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'input-field'}))
    phone = forms.CharField(required=False, label='Teléfono', widget=forms.TextInput(attrs={'class': 'input-field'}))
