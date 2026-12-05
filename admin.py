from django.contrib import admin
from django.contrib.auth.models import User
from .models import Transaction


# ===============================
# ⭐ Transaction Admin
# ===============================
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "amount",
        "transaction_type",
        "is_fraud",
    )
    list_filter = ("is_fraud", "transaction_type")
    search_fields = ("user__username",)


# ===============================
# ⭐ Enhanced User Admin
# ===============================
class CustomUserAdmin(admin.ModelAdmin):
    list_display = (
        "username",
        "email",
        "is_staff",      # ⭐ added (very useful)
        "last_login",
        "date_joined",
    )
    search_fields = ("username", "email")


# ✅ SAFE unregister (VERY IMPORTANT)
try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

# ✅ Register enhanced admin
admin.site.register(User, CustomUserAdmin)
