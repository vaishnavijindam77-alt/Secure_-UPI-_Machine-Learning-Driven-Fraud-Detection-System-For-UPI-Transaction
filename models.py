from django.db import models
from django.contrib.auth.models import User


class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.FloatField()
    transaction_type = models.CharField(max_length=50)
    oldbalanceOrg = models.FloatField()
    newbalanceOrig = models.FloatField()
    oldbalanceDest = models.FloatField()
    newbalanceDest = models.FloatField()
    is_fraud = models.BooleanField(default=False)

    # ⭐ IMPORTANT — ADD THIS
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount}"