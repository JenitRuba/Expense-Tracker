import json
from datetime import datetime,date
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.contrib.auth.decorators import login_required
from .models import Category, Expense, Budget,Income
from .forms import CategoryForm, ExpenseForm, BudgetForm, IncomeForm 
import csv
from django.http import HttpResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)   # auto login after signup
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})

# ================= HOME =================
@login_required
def home(request):

    month = request.GET.get('month')

    # ===== RECURRING SYSTEM =====
    today = date.today()

    recurring_alerts = Expense.objects.filter(
    user=request.user,
    is_recurring=True,
    recurring_day=today.day
    )

    recurring_expenses = Expense.objects.filter(
    user=request.user,
    is_recurring=True,
    recurring_day=today.day
)

    for exp in recurring_expenses:

     already_exists = Expense.objects.filter(
        user=request.user,
        category=exp.category,
        description=exp.description,
        date__month=today.month,
        date__year=today.year,
        is_recurring=True
    ).exists()

     if not already_exists:
        Expense.objects.create(
            user=request.user,
            category=exp.category,
            amount=exp.amount,
            description=exp.description,
            date=today,
            is_recurring=True,
            recurring_day=exp.recurring_day
        )
    # ---------------- EXPENSES ----------------
    expenses = Expense.objects.filter(user=request.user)

    if month:
        expenses = expenses.filter(date__month=month)

    expenses = expenses.order_by('-date')

    total_expense = expenses.aggregate(Sum('amount'))['amount__sum'] or 0

    # ---------------- INCOME ----------------
    incomes = Income.objects.filter(user=request.user)

    if month:
        incomes = incomes.filter(date__month=month)

    total_income = incomes.aggregate(Sum('amount'))['amount__sum'] or 0

    # ---------------- SAVINGS ----------------
    savings = total_income - total_expense

    # ---------------- TOTAL CATEGORIES ----------------
    total_categories = Category.objects.filter(user=request.user).count()

    # ---------------- PIE CHART DATA ----------------
    category_data = (
        expenses
        .values('category__name')
        .annotate(total=Sum('amount'))
    )

    labels = [item['category__name'] for item in category_data]
    data = [float(item['total']) for item in category_data]

    # ---------------- BUDGET SECTION ----------------
    current_month = datetime.now().month
    current_year = datetime.now().year

    budgets = Budget.objects.filter(
        user=request.user,
        month=current_month,
        year=current_year
    )

    budget_data = []

    for budget in budgets:

        spent = Expense.objects.filter(
            user=request.user,
            category=budget.category,
            date__month=current_month,
            date__year=current_year
        ).aggregate(Sum('amount'))['amount__sum'] or 0

        remaining = budget.amount - spent

        status = "Safe"
        if spent > budget.amount:
            status = "Over Budget"

        budget_data.append({
            'id': budget.id,
            'category': budget.category.name,
            'budget': budget.amount,
            'spent': spent,
            'remaining': remaining,
            'status': status
        })

# ---------------- BAR CHART DATA (Monthly Income vs Expense) ----------------

    monthly_income = []
    monthly_expense = []
    months = []

    for i in range(1, 13):
        income_sum = Income.objects.filter(
        user=request.user,
        date__month=i
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    expense_sum = Expense.objects.filter(
        user=request.user,
        date__month=i
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    monthly_income.append(float(income_sum))
    monthly_expense.append(float(expense_sum))
    months.append(i)

    # ---------------- CONTEXT ----------------
    context = {
        'total_categories': total_categories,
        'total_expense': total_expense,
        'total_income': total_income,
        'savings': savings,
        'expenses': expenses,
        'selected_month': month,
        'labels': json.dumps(labels),
        'data': json.dumps(data),
        'budget_data': budget_data,
        'months': json.dumps(months),
        'monthly_income': json.dumps(monthly_income),
        'monthly_expense': json.dumps(monthly_expense),
        'recurring_alerts': recurring_alerts,
    }

    return render(request, 'home.html', context)

# ================= CATEGORY =================
@login_required
def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            return redirect('home')
    else:
        form = CategoryForm()

    return render(request, 'add_category.html', {'form': form})


# ================= EXPENSE =================
@login_required
def add_expense(request):
    if request.method == "POST":
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            return redirect('home')
    else:
        form = ExpenseForm()

    return render(request, 'add_expense.html', {'form': form})


@login_required
def edit_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)

    if request.method == "POST":
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = ExpenseForm(instance=expense)

    return render(request, 'add_expense.html', {'form': form})


@login_required
def delete_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)
    expense.delete()
    return redirect('home')


# ================= BUDGET =================
@login_required
def add_budget(request):
    if request.method == "POST":
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            return redirect('home')
    else:
        form = BudgetForm()

    return render(request, 'add_budget.html', {'form': form})


@login_required
def edit_budget(request, budget_id):
    budget = get_object_or_404(Budget, id=budget_id, user=request.user)

    if request.method == "POST":
        form = BudgetForm(request.POST, instance=budget)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = BudgetForm(instance=budget)

    return render(request, 'add_budget.html', {'form': form})


@login_required
def delete_budget(request, budget_id):
    budget = get_object_or_404(Budget, id=budget_id, user=request.user)
    budget.delete()
    return redirect('home')

# ================= INCOME =================
@login_required
def add_income(request):
    if request.method == "POST":
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = request.user
            income.save()
            return redirect('home')
    else:
        form = IncomeForm()

    return render(request, 'add_income.html', {'form': form})

# ================= Export Report =================

@login_required
def export_report(request):

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expense_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Category', 'Amount', 'Date', 'Description'])

    expenses = Expense.objects.filter(user=request.user)

    for expense in expenses:
        writer.writerow([
            expense.category.name,
            expense.amount,
            expense.date,
            expense.description
        ])

    return response