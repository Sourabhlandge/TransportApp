from django.contrib import admin
from sgt_App.models import Entries, Firm, CashHistory, DieselHistory, RtgsHistory

# Register your models here.
@admin.register(Entries)
class EntriesAdmin(admin.ModelAdmin):
    list_display = ['id', 'date', 'firm_name', 'lr_no', 'vehicle_no', 'location',
                    'amount','cash','diesel','rtgs','commission', 'company_frade', 'total_balance', 'status']
    list_filter = ['vehicle_no','date','lr_no']
    search_fields = ('vehicle_no','date','location','lr_no',)
    list_editable = ['amount','cash','diesel','rtgs','commission']
    prepopulated_fields = {'slug': ('vehicle_no',)}

admin.site.register(Firm)
admin.site.register(CashHistory)
admin.site.register(DieselHistory)
admin.site.register(RtgsHistory)