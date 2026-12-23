from django.contrib import admin
from .models import Wallet, Transaction, DataPlan
from .models import Profile

admin.site.register(Profile)
admin.site.register(Wallet)
admin.site.register(Transaction)
admin.site.register(DataPlan)