from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from functools import wraps
from marketing.models import DailyMetric, Campaign
from sales.models import Meeting
from finance.models import Transaction
from django.db.models import Sum, Count, Q, Avg, F
from django.db.models.functions import Cast
from .reports import generate_dashboard_pdf
from .models import UserProfile

# ──────────────────────────────────────
# Role-based access: staff/superuser only
# Regular users are restricted to Dashboard + Marketing
# ──────────────────────────────────────
def staff_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_staff or request.user.is_superuser):
            return redirect('dashboard')  # silently redirect to dashboard
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
def dashboard(request):
    return render(request, 'core/dashboard.html')

@login_required
def marketing_list(request):
    # Aggregating metrics per campaign and calculating ROAS directly
    campaigns = Campaign.objects.annotate(
        total_spend=Sum('metrics__spend'),
        total_conversions=Sum('metrics__conversions'),
        total_conv_value=Sum('metrics__conversion_value'),
        total_clicks=Sum('metrics__clicks')
    ).order_by('-total_spend')
    
    # Add ROAS to each campaign object
    for campaign in campaigns:
        if campaign.total_spend and campaign.total_spend > 0:
            campaign.roas = campaign.total_conv_value / campaign.total_spend
        else:
            campaign.roas = 0
            
    return render(request, 'core/marketing.html', {'campaigns': campaigns})

@staff_required
def meetings_list(request):
    meetings = Meeting.objects.all().order_by('-date')
    return render(request, 'core/meetings.html', {'meetings': meetings})

@staff_required
def finance_list(request):
    transactions = Transaction.objects.all().order_by('-date')
    return render(request, 'core/finance.html', {'transactions': transactions})

@staff_required
def ai_dashboard(request):
    return render(request, 'core/ai_dashboard.html')

@staff_required
def users_list(request):
    users = User.objects.all().order_by('-date_joined')
    # Attach role label to each user
    for u in users:
        if u.is_superuser:
            u.role_label = 'Admin Master'
        elif u.is_staff:
            u.role_label = 'Gerente'
        else:
            u.role_label = 'Usuário'
    total = users.count()
    admins = users.filter(is_staff=True).count()
    active_today = users.filter(last_login__date=__import__('datetime').date.today()).count()
    return render(request, 'core/users.html', {
        'users': users,
        'total': total,
        'admins': admins,
        'active_today': active_today,
    })

@staff_required
def user_invite(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name  = request.POST.get('last_name', '').strip()
        email      = request.POST.get('email', '').strip()
        password   = request.POST.get('password', '').strip()
        role       = request.POST.get('role', 'user')

        if not email or not password:
            return redirect('users')

        if not User.objects.filter(username=email).exists():
            new_user = User.objects.create_user(
                username=email, email=email,
                first_name=first_name, last_name=last_name,
                password=password,
                is_staff=(role in ('staff', 'superuser')),
                is_superuser=(role == 'superuser'),
            )
    return redirect('users')

@staff_required
def user_edit(request, user_id):
    if request.method == 'POST':
        try:
            u = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return redirect('users')
        u.first_name = request.POST.get('first_name', u.first_name).strip()
        u.last_name  = request.POST.get('last_name', u.last_name).strip()
        u.email      = request.POST.get('email', u.email).strip()
        role         = request.POST.get('role', '')
        if role == 'superuser':
            u.is_staff = True; u.is_superuser = True
        elif role == 'staff':
            u.is_staff = True; u.is_superuser = False
        else:
            u.is_staff = False; u.is_superuser = False
        new_password = request.POST.get('password', '').strip()
        if new_password:
            u.set_password(new_password)
        u.save()
    return redirect('users')

@staff_required
def user_delete(request, user_id):
    if request.method == 'POST':
        MASTER = 'alex_duarte1001@hotmail.com'
        try:
            u = User.objects.get(pk=user_id)
            if u.username != MASTER and u.pk != request.user.pk:
                u.delete()
        except User.DoesNotExist:
            pass
    return redirect('users')

@staff_required
def export_pdf_report(request):
    # Aggregation logic (same as DashboardSummaryView)
    marketing_stats = DailyMetric.objects.aggregate(
        total_spend=Sum('spend'),
        total_conversions=Sum('conversions'),
        total_clicks=Sum('clicks'),
        total_conv_value=Sum('conversion_value')
    )
    
    sales_stats = Meeting.objects.aggregate(
        total_meetings=Count('id'),
        completed_meetings=Count('id', filter=Q(status='completed')),
        total_closed_value=Sum('closed_value')
    )
    
    finance_stats = Transaction.objects.aggregate(
        total_income=Sum('amount', filter=Q(transaction_type='income')),
        total_expense=Sum('amount', filter=Q(transaction_type='expense'))
    )
    
    total_spend = marketing_stats['total_spend'] or 0
    total_conversions = marketing_stats['total_conversions'] or 0
    
    data = {
        'marketing': {
            'spend': float(total_spend),
            'conversions': int(total_conversions),
            'roas': float(marketing_stats['total_conv_value'] / total_spend if total_spend > 0 else 0),
            'cac': float(total_spend / total_conversions if total_conversions > 0 else 0)
        },
        'sales': {
            'total': int(sales_stats['total_meetings'] or 0),
            'completed': int(sales_stats['completed_meetings'] or 0),
            'conversion_rate': float((sales_stats['completed_meetings'] / sales_stats['total_meetings'] * 100) if sales_stats['total_meetings'] > 0 else 0)
        },
        'finance': {
            'income': float(finance_stats['total_income'] or 0),
            'expense': float(finance_stats['total_expense'] or 0),
            'net_profit': float((finance_stats['total_income'] or 0) - (finance_stats['total_expense'] or 0))
        }
    }
    
    pdf_content = generate_dashboard_pdf(data)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Relatorio_Axel_Marketing.pdf"'
    response.write(pdf_content)
    return response

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('username')
        password = request.POST.get('password')
        
        # Especial logic for Master Admin
        if email == 'alex_duarte1001@hotmail.com':
            # Auto-create master admin if not exists (for demo/dev purposes)
            user, created = User.objects.get_or_create(
                username=email,
                defaults={'email': email, 'is_staff': True, 'is_superuser': True}
            )
            if created:
                user.set_password(password)
                user.save()
        
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            # Verifica se precisa trocar a senha
            profile = UserProfile.objects.filter(user=user).first()
            if profile and profile.must_change_password:
                return redirect('change_password')
            return redirect('dashboard')
        else:
            return render(request, 'core/login.html', {'error': 'E-mail ou senha inválidos.'})
            
    return render(request, 'core/login.html')


@login_required
def change_password_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    # Se não precisa trocar, redireciona ao dashboard
    if not profile.must_change_password:
        return redirect('dashboard')
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()
        
        if len(new_password) < 8:
            return render(request, 'core/change_password.html', {
                'error': 'A senha deve ter pelo menos 8 caracteres.'
            })
        if new_password != confirm_password:
            return render(request, 'core/change_password.html', {
                'error': 'As senhas não conferem. Tente novamente.'
            })
        
        request.user.set_password(new_password)
        request.user.save()
        profile.must_change_password = False
        profile.save()
        
        # Mantém a sessão ativa após a troca de senha
        update_session_auth_hash(request, request.user)
        return redirect('dashboard')
    
    return render(request, 'core/change_password.html')


def logout_view(request):
    logout(request)
    return redirect('login')
