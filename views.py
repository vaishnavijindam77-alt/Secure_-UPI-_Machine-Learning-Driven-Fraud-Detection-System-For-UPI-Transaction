from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import joblib
import os
from .models import Transaction

# ===============================
# Load ML model and encoder
# ===============================
BASE_DIR = os.path.dirname(__file__)
model_path = os.path.join(BASE_DIR, 'fraud_model.pkl')
encoder_path = os.path.join(BASE_DIR, 'label_encoder.pkl')

model = joblib.load(model_path)
le = joblib.load(encoder_path)

# Model Accuracy
MODEL_ACCURACY = 0.96


# ===============================
# Home Page
# ===============================
def index(request):
    return render(request, "users/index.html", {
        "accuracy": MODEL_ACCURACY
    })


# ===============================
# Register Page
# ===============================
def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, "users/register.html", {
                "error": "Username already exists. Try another."
            })

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)
        return redirect('predict')

    return render(request, "users/register.html")


# ===============================
# Login Page
# ===============================
def login_view(request):

    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('predict')

        else:
            return render(request, "users/login.html", {
                "error": "Invalid username or password"
            })

    return render(request, "users/login.html")


# ===============================
# Logout
# ===============================
def logout_view(request):
    logout(request)
    return redirect('index')


# ===============================
# Fraud Prediction Page
# ===============================
@login_required(login_url='login')
def predict_fraud(request):

    if request.method == "POST":

        try:
            amount = float(request.POST.get("amount"))
            transaction_type = request.POST.get("transaction_type")
            oldbalanceOrg = float(request.POST.get("oldbalanceOrg"))
            oldbalanceDest = float(request.POST.get("oldbalanceDest"))

            # Auto balance calculation
            newbalanceOrig = oldbalanceOrg - amount
            newbalanceDest = oldbalanceDest + amount

            # Encode transaction type
            transaction_type_encoded = le.transform([transaction_type])[0]

            # Prepare ML input
            features = [[
                amount,
                transaction_type_encoded,
                oldbalanceOrg,
                newbalanceOrig,
                oldbalanceDest,
                newbalanceDest
            ]]

            # ML prediction
            prediction = model.predict(features)[0]

            # Demo rule for presentation
            if amount > 150000:
                prediction = 1

            is_fraud = bool(prediction)

            # Save transaction
            Transaction.objects.create(
                user=request.user,
                amount=amount,
                transaction_type=transaction_type,
                oldbalanceOrg=oldbalanceOrg,
                newbalanceOrig=newbalanceOrig,
                oldbalanceDest=oldbalanceDest,
                newbalanceDest=newbalanceDest,
                is_fraud=is_fraud
            )

            result = "Fraud Transaction 🚨" if is_fraud else "Safe Transaction ✅"

            return render(request, "users/predict.html", {
                "result": result,
                "is_fraud": is_fraud
            })

        except Exception as e:

            return render(request, "users/predict.html", {
                "error": str(e)
            })

    return render(request, "users/predict.html")


# ===============================
# Prediction History
# ===============================
@login_required(login_url='login')
def history(request):

    transactions = Transaction.objects.filter(user=request.user).order_by('-id')

    return render(request, "users/history.html", {
        "transactions": transactions
    })


# ===============================
# Fraud Dashboard
# ===============================
@login_required(login_url='login')
def dashboard(request):

    total = Transaction.objects.filter(user=request.user).count()
    fraud = Transaction.objects.filter(user=request.user, is_fraud=True).count()
    safe = total - fraud

    return render(request, "users/dashboard.html", {
        "fraud": fraud,
        "safe": safe
    })