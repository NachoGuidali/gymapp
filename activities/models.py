from django.db import models


class Activity(models.Model):
    TYPE_COURT = 'court'
    TYPE_CLASS = 'class'
    TYPE_CHOICES = [
        (TYPE_COURT, 'Cancha'),
        (TYPE_CLASS, 'Clase/Gimnasio'),
    ]

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, related_name='activities')
    name = models.CharField(max_length=100)
    activity_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='activities/', blank=True, null=True)
    capacity = models.PositiveIntegerField(default=1)
    duration_minutes = models.PositiveIntegerField(default=60)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = 'activities'

    def __str__(self):
        return f"{self.tenant} - {self.name}"


class Schedule(models.Model):
    DAYS = [
        (0, 'Lunes'), (1, 'Martes'), (2, 'Miércoles'),
        (3, 'Jueves'), (4, 'Viernes'), (5, 'Sábado'), (6, 'Domingo'),
    ]

    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.IntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.activity.name} - {self.get_day_of_week_display()} {self.start_time}"


class TimeSlot(models.Model):
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    capacity = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ['activity', 'date', 'start_time']

    @property
    def available_spots(self):
        confirmed = self.reservations.filter(status__in=['confirmed', 'pending']).count()
        return max(0, self.capacity - confirmed)

    @property
    def is_full(self):
        return self.available_spots == 0

    def __str__(self):
        return f"{self.activity.name} - {self.date} {self.start_time}"
