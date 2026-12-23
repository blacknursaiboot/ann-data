from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from .models import Wallet, Transaction, DataPlan
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from decimal import Decimal
from .models import Profile
import json
import requests
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt


def splash(request):
    return render(request, 'splash.html')
def welcome(request):
    return render(request, 'welcome.html')
def get_started(request):
    return render(request, 'get_started.html')
def sign_in(request):
    return render(request, 'sign-in.html')
def sign_up(request):
    return render(request, 'sign-up.html')
@login_required
def main(request):
    return render(request, 'main.html')
@login_required
def purchased(request):
    return render(request, 'purchased.html')
@login_required
def passkey(request):
    return render(request, 'passkey.html')
@login_required
def request_page(request):
    return render(request, 'request.html')
@login_required
def profile(request):
    return render(request, 'profile.html')
@login_required
def deposite(request):
    return render(request, 'deposite.html')
@login_required
def wallet(request):
    return render(request, 'wallet.html')
@login_required
def transaction(request):
    return render(request, 'transaction.html')
@login_required
def receipt(request):
    return render(request, 'receipt.html')
@login_required
def edit_profile(request):
    return render(request, 'edit_profile.html')
@login_required
def bills(request):
    return render(request, 'bills.html')
@login_required
def airtime(request):
    return render(request, 'airtime.html')
@login_required
def data_plans(request):
    return render(request, 'data_plans.html')

def welcome(request):
    response = render(request, 'welcome.html')
    if not request.COOKIES.get('ann_visited'):
        response.set_cookie('ann_visited', '1', max_age=60*60*24*365)
    return response

def get_started(request):
    if request.user.is_authenticated or request.COOKIES.get('ann_visited'):
        return redirect('start')
    return render(request, 'get_started.html')

def start(request):
    if request.user.is_authenticated:
        return render(request, 'loading.html')
    if request.COOKIES.get('ann_visited'):
        return render(request, 'loading.html')
    return redirect('welcome')   # ← go to welcome instead of splash

@login_required
def notifications(request):
    latest = Transaction.objects.filter(
        user=request.user
    ).order_by('-created_at').first()
    return render(request, 'notifications.html', {'tx': latest})
def sign_up(request):
    if request.method == 'POST':
        firstname = request.POST.get('firstname')
        surname = request.POST.get('surname')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')
        username = request.POST.get('username')

        # ✅ Check passwords match
        if password != confirm:
            messages.error(request, 'Passwords do not match')
            return render(request, 'sign-up.html')

        # ✅ Check username not taken
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return render(request, 'sign-up.html')

        # ✅ Check password length
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters')
            return render(request, 'sign-up.html')

        # Create user
        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=firstname,
            last_name=surname,
        )
        Wallet.objects.create(user=user)
        Profile.objects.create(user=user, phone=phone)   # ← save phone

        login(request, user)
        return redirect('main')

    return render(request, 'sign-up.html')

def sign_in(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            response = redirect('main')
            response.set_cookie('ann_visited', '1', max_age=60*60*24*365)
            return response
        else:
            messages.error(request, 'Invalid username or password')
            response = render(request, 'sign-in.html')
            response.set_cookie('ann_visited', '1', max_age=60*60*24*365)
            return response

    response = render(request, 'sign-in.html')
    response.set_cookie('ann_visited', '1', max_age=60*60*24*365)
    return response
@login_required
def main(request):
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    return render(request, 'main.html', {'wallet': wallet})

@login_required
def logout_view(request):
    logout(request)
    return redirect('sign_in')

@login_required
def wallet(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')[:20]
    return render(request, 'wallet.html', {'wallet': wallet, 'transactions': transactions})


@login_required
def transaction(request):
    txs = Transaction.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'transaction.html', {'transactions': txs})


@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'profile.html', {'user': request.user, 'profile': profile})

@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        request.user.first_name = request.POST.get('firstname')
        request.user.last_name = request.POST.get('surname')
        request.user.email = request.POST.get('email')
        request.user.save()

        if request.POST.get('phone'):
            profile.phone = request.POST.get('phone')
            profile.save()

        if request.FILES.get('avatar'):
            profile.avatar = request.FILES['avatar']
            profile.save()

        messages.success(request, 'Profile updated')
        return redirect('profile')

    return render(request, 'edit_profile.html', {'profile': profile})

@login_required
def purchased(request):
    plans = DataPlan.objects.all()
    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    return render(request, 'purchased.html', {'plans': plans, 'wallet': wallet})

@login_required
def passkey_page(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    return render(request, 'passkey.html', {'wallet': wallet})

@login_required
def deposite(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'deposite.html', {
        'wallet': wallet,
        'account_number': profile.virtual_account_number,
        'bank_name': profile.virtual_bank_name,
    })

@login_required
def verify_pin(request):
    if request.method != 'POST':
        return redirect('passkey')

    pin = request.POST.get('pin')
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if not profile.pin:
        messages.error(request, 'Please set your PIN first')
        return redirect('set_pin')

    if pin != profile.pin:
        messages.error(request, 'Invalid PIN')
        return redirect('passkey')

    # Correct PIN — mark verified and go to notification
    # In verify_pin — after correct PIN:
    request.session['pin_verified'] = True
    pending = request.session.get('pending_action', 'notifications')
    if pending == 'buy_data':
        return redirect('buy_data')
    elif pending == 'airtime':
        return redirect('airtime')
    elif pending == 'bills':
        return redirect('bills')
    return redirect('notifications')

@login_required
def buy_data(request):
    if request.method != 'POST' and not request.session.get('pin_verified'):
        return redirect('purchased')

    # First pass — store the purchase, send to PIN
    if not request.session.get('pin_verified'):
        request.session['pending_action'] = 'buy_data'
        request.session['pending_data'] = {
            'phone': request.POST.get('phone'),
            'plan_id': request.POST.get('plan_id'),
        }
        return redirect('passkey')

    # Second pass — PIN verified, complete the purchase
    request.session['pin_verified'] = False

    pending = request.session.get('pending_data', {})
    phone = pending.get('phone')
    plan_id = pending.get('plan_id')

    wallet, _ = Wallet.objects.get_or_create(user=request.user)

    try:
        plan = DataPlan.objects.get(id=plan_id)
    except DataPlan.DoesNotExist:
        messages.error(request, 'Invalid plan')
        return redirect('purchased')

    if wallet.balance < plan.price:
        messages.error(request, 'Insufficient balance. Please deposit.')
        return redirect('deposite')

    wallet.balance -= plan.price
    wallet.save()

    Transaction.objects.create(
        user=request.user,
        type='purchase',
        amount=plan.price,
        description=f'{plan.network} {plan.name} for {phone}',
        status='success',
    )

    request.session.pop('pending_data', None)
    request.session.pop('pending_action', None)

    return redirect('notifications')

@login_required
def receipt(request, tx_id):
    tx = Transaction.objects.get(id=tx_id, user=request.user)
    next_url = request.GET.get('next', 'transaction')  # default fallback
    return render(request, 'receipt.html', {'tx': tx, 'next_url': next_url})
@login_required
def airtime(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)

    if request.method != 'POST' and not request.session.get('pin_verified'):
        return render(request, 'airtime.html', {'wallet': wallet})

    if not request.session.get('pin_verified'):
        request.session['pending_action'] = 'airtime'
        request.session['pending_data'] = {
            'phone': request.POST.get('phone'),
            'network': request.POST.get('network'),
            'amount': request.POST.get('amount'),
        }
        return redirect('passkey')

    request.session['pin_verified'] = False
    pending = request.session.get('pending_data', {})
    phone = pending.get('phone')
    network = pending.get('network')
    amount_raw = pending.get('amount', '0')

    try:
        amount = Decimal(amount_raw)
    except:
        messages.error(request, 'Invalid amount')
        return render(request, 'airtime.html', {'wallet': wallet})

    if amount < 100:
        messages.error(request, 'Minimum airtime is ₦100')
    elif wallet.balance < amount:
        messages.error(request, 'Insufficient balance. Please deposit.')
    else:
        wallet.balance -= amount
        wallet.save()
        tx = Transaction.objects.create(
            user=request.user, type='purchase', amount=amount,
            description=f'{network} airtime for {phone}',
            status='success',
        )
        request.session['pin_verified'] = False
        request.session.pop('pending_data', None)
        request.session.pop('pending_action', None)
        return redirect('notifications')

    return render(request, 'airtime.html', {'wallet': wallet})

@login_required
def bills(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)

    if request.method != 'POST' and not request.session.get('pin_verified'):
        return render(request, 'bills.html', {'wallet': wallet})

    if not request.session.get('pin_verified'):
        request.session['pending_action'] = 'bills'
        request.session['pending_data'] = {
            'bill_type': request.POST.get('bill_type'),
            'meter': request.POST.get('meter'),
            'amount': request.POST.get('amount'),
        }
        return redirect('passkey')

    request.session['pin_verified'] = False
    pending = request.session.get('pending_data', {})
    bill_type = pending.get('bill_type')
    meter = pending.get('meter')
    amount_raw = pending.get('amount', '0')

    try:
        amount = Decimal(amount_raw)
    except:
        messages.error(request, 'Invalid amount')
        return render(request, 'bills.html', {'wallet': wallet})

    if not bill_type or not meter:
        messages.error(request, 'Select a bill type and enter the meter number')
    elif amount < 100:
        messages.error(request, 'Minimum bill payment is ₦100')
    elif wallet.balance < amount:
        messages.error(request, 'Insufficient balance. Please deposit.')
    else:
        wallet.balance -= amount
        wallet.save()
        tx = Transaction.objects.create(
            user=request.user, type='purchase', amount=amount,
            description=f'{bill_type} bill — {meter}',
            status='success',
        )
        request.session['pin_verified'] = False
        request.session.pop('pending_data', None)
        request.session.pop('pending_action', None)
        return redirect('notifications')

    return render(request, 'bills.html', {'wallet': wallet})

@login_required
def set_pin(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        pin = request.POST.get('pin')
        if not pin or len(pin) != 4 or not pin.isdigit():
            messages.error(request, 'PIN must be 4 digits')
        else:
            profile.pin = pin
            profile.save()
            messages.success(request, 'PIN set successfully')
            return redirect('profile')
    return render(request, 'set_pin.html', {'profile': profile})


@login_required
def passkey_page(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    next_url = request.GET.get('next', 'main')
    return render(request, 'passkey.html', {'wallet': wallet, 'next_url': next_url})


@login_required
def create_virtual_account(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    # If account already exists, show it directly
    if profile.virtual_account_number:
        return render(request, 'deposite.html', {
            'account_number': profile.virtual_account_number,
            'bank_name': profile.virtual_bank_name,
        })
    
    if request.method == 'POST':
        bvn = request.POST.get('bvn')
        nin = request.POST.get('nin')
        
        if not bvn and not nin:
            messages.error(request, 'Please provide BVN or NIN')
            return render(request, 'deposite.html')
        
        resp = requests.post(
            "https://api.flutterwave.com/v3/virtual-account-numbers",
            headers={
                "Authorization": f"Bearer {settings.FLW_SECRET_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "email": request.user.email,
                "tx_ref": f"ann_user_{request.user.id}",
                "is_permanent": True,          # Static account, never expires
                "firstname": request.user.first_name,
                "lastname": request.user.last_name,
                "narration": "ANN Wallet",
                "bvn": bvn or None,
                "nin": nin or None,
                "phonenumber": profile.phone or "",
            },
            timeout=15,
        )
        result = resp.json()
        
        if result.get("status") == "success":
            data = result["data"]
            profile.virtual_account_number = data["account_number"]
            profile.virtual_bank_name = data["bank_name"]
            profile.save()
            messages.success(request, 'Your dedicated account is ready')
            return render(request, 'deposite.html', {
                'account_number': data["account_number"],
                'bank_name': data["bank_name"],
            })
        else:
            messages.error(request, 'Failed to create account. Check your BVN/NIN.')
    
    return render(request, 'deposite.html')

@csrf_exempt
def flutterwave_webhook(request):
    if request.method != 'POST':
        return HttpResponse(status=405)
    
    # Verify verif-hash (v3)
    signature = request.headers.get('verif-hash', '')
    if not signature or signature != settings.FLW_SECRET_HASH:
        return HttpResponse(status=401)
    
    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponse(status=400)
    
    # Flutterwave v3 transfer webhook event type is usually "charge.completed"
    event = payload.get('event', '')
    data = payload.get('data', {})
    
    if event == 'charge.completed' and data.get('status') == 'successful':
        tx_ref = data.get('tx_ref', '')
        amount = data.get('amount', 0)
        currency = data.get('currency', '')
        
        # Match user from tx_ref
        if tx_ref.startswith('ann_user_'):
            user_id = tx_ref.replace('ann_user_', '')
            try:
                profile = Profile.objects.get(user_id=int(user_id))
                wallet, _ = Wallet.objects.get_or_create(user=profile.user)
                wallet.balance += Decimal(str(amount))
                wallet.save()
                Transaction.objects.create(
                    user=profile.user,
                    type='deposit',
                    amount=Decimal(str(amount)),
                    description=f'Bank transfer deposit — {data.get("flw_ref", "")}',
                    status='success',
                )
            except (Profile.DoesNotExist, ValueError):
                pass
    
    return HttpResponse(status=200)  # Must return 200, otherwise Flutterwave will retry[citation:2]