import random
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext as _
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from .models import CustomUser, OTPVerification,Profile
from .forms import SignUpForm, OTPForm, EditProfileForm, EditProfileExtraForm


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    
                    user = form.save(commit=False)
                    user.is_active = False
                    user.save()
                    
                    otp = str(random.randint(100000, 999999))
                    
                    
                    OTPVerification.objects.create(
                        phone_number=user.mobile_number,  
                        otp=otp
                    )
                    
                    messages.success(
                        request, 
                        f'OTP sent to {user.mobile_number}. (dev-only: {otp})'
                    )
                    return redirect('accounts:verify_otp', phone=user.mobile_number)
                    
            except IntegrityError as e:
                messages.error(request, f'Registration failed: {str(e)}')
                form.add_error(None, 'Registration failed. Please try again.')
        else:
            
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SignUpForm()
    
    return render(request, 'accounts/signup.html', {'form': form})

def verify_otp_view(request, phone):
    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            
            try:
                
                otp_record = OTPVerification.objects.filter(
                    phone_number=phone, 
                    otp=otp, 
                    is_verified=False
                ).first()
                
                if otp_record:
                  
                    user = CustomUser.objects.get(mobile_number=phone)
                    user.is_active = True
                    user.is_mobile_verified = True
                    user.save()
                    
                   
                    otp_record.is_verified = True
                    otp_record.save()
                    
                    login(request, user)
                    messages.success(request, _('Account verified successfully!'))
                    return redirect('products:home')
                else:
                    messages.error(request, _('Invalid or expired OTP'))
                    
            except CustomUser.DoesNotExist:
                messages.error(request, _('User not found'))
        else:
            messages.error(request, _('Please enter a valid OTP'))
    else:
        form = OTPForm()
    
    return render(request, 'accounts/verify_otp.html', {'form': form, 'phone': phone})

def resend_otp_view(request, phone):
    try:
        otp_record = OTPVerification.objects.filter(
            phone_number=phone, 
            is_verified=False
        ).first()
        
        if otp_record:
          
            new_otp = str(random.randint(100000, 999999))
            otp_record.otp = new_otp
            otp_record.save()
            
            messages.success(
                request, 
                f'OTP resent to {phone}. (dev-only: {new_otp})'
            )
        else:
            messages.error(request, _('No pending OTP found for this number.'))
            
    except Exception as e:
        messages.error(request, f'Failed to resend OTP: {str(e)}')
    
    return redirect('accounts:verify_otp', phone=phone)

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next', 'products:home')
            return redirect(next_url)
        else:
            messages.error(request, _('Invalid username or password.'))
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, _('Logged out successfully.'))
    return redirect('accounts:login')

@login_required
def profile_view(request):
    orders = getattr(request.user, 'order_set', None)
    if orders:
        orders = orders.all()[:10]
    return render(request, 'accounts/profile.html', {'orders': orders})

@login_required
def settings_view(request):
    return render(request, 'accounts/settings.html')
@login_required
def edit_profile(request):
    user = request.user
    profile, created = Profile.objects.get_or_create(user=user) 

    if request.method == 'POST':
        user_form = EditProfileForm(request.POST, instance=user)
        extra_form = EditProfileExtraForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and extra_form.is_valid():
            user_form.save()
            profile = extra_form.save(commit=False)
            profile.user = user  
            profile.save()

            messages.success(request, _('Profile updated successfully!'))
            return redirect('accounts:profile')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        user_form = EditProfileForm(instance=user)
        extra_form = EditProfileExtraForm(instance=profile)

    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'extra_form': extra_form
    })
