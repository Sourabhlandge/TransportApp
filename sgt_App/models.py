from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

# Create your models here.
class Firm(models.Model):
    firm_name = models.CharField(max_length=50)

    def __str__(self):
        return self.firm_name


class Entries(models.Model):
    STATUS_CHOICES = (("pending", "Pending"), ("done", "Done"), ("cancel", "Cancel"))
    # FIRM_CHOICES = (('new gandhi roadline', 'New Gandhi Roadline'), ('shri ganesh roadline','Shri Ganesh Roadline'))
    firm_name = models.ForeignKey(Firm, on_delete=models.CASCADE)
    date = models.DateField()
    lr_no = models.IntegerField()
    vehicle_no = models.CharField(max_length=100, db_index=True)
    location = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=200, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    cash = models.DecimalField(max_digits=10, decimal_places=2)
    diesel = models.DecimalField(max_digits=10, decimal_places=2)
    rtgs = models.DecimalField(max_digits=10, decimal_places=2)
    company_frade = models.DecimalField(max_digits=10, decimal_places=2)
    # frade = models.DecimalField(max_digits=10, decimal_places=2)
    commission = models.DecimalField(max_digits=10, decimal_places=2)
    total_balance = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="done")
    flag = models.BooleanField(default=True)

    class Meta:
        db_table = "entries"

    def __str__(self):
        return self.vehicle_no

    def get_absolute_url(self):
        return reverse("entry_detail", args=[self.id])


class CashHistory(models.Model):
    cash_entry = models.ForeignKey(Entries, related_name="my_cash", on_delete=models.CASCADE)
    cash_history = models.DecimalField(max_digits=10, decimal_places=2)
    cash_date = models.DateField()

    def __str__(self):
        return str(self.cash_entry)

class DieselHistory(models.Model):
    diesel_entry = models.ForeignKey(Entries, related_name="my_diesel", on_delete=models.CASCADE)
    diesel_history = models.DecimalField(max_digits=10, decimal_places=2)
    diesel_date = models.DateField()


class RtgsHistory(models.Model):
    rtgs_entry = models.ForeignKey(Entries, related_name="my_rtgs", on_delete=models.CASCADE)
    rtgs_history = models.DecimalField(max_digits=10, decimal_places=2)
    rtgs_date = models.DateField()
