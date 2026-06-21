# plots/views.py

import openpyxl
from datetime import date, datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg, F
from django.utils import timezone
from datetime import timedelta
from functools import wraps
import json

from .models import Plot, PlotHistory, PlotDocument
from .forms import PlotForm, PlotDocumentForm, UserCreateForm, UserEditForm


# ═══════════════════════════════════════════════════════════════
# DECORATORS
# ═══════════════════════════════════════════════════════════════

def login_required_custom(view_func):
    """Redirect to custom login page if not authenticated."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def editor_required(view_func):
    """Only Admin and Data Entry roles can access."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.can_edit():
            messages.error(request, 'Access denied. You have view-only access.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Only Admin role can access."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_admin():
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


# ═══════════════════════════════════════════════════════════════
# AUTH VIEWS
# ═══════════════════════════════════════════════════════════════

def login_view(request):
    """Custom login page."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'plots/login.html')


def logout_view(request):
    """Log the user out and redirect to login."""
    logout(request)
    return redirect('login')


# ═══════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════

@login_required_custom
def dashboard(request):
    """Main dashboard with stats and charts."""

    # ── Basic stats ──
    total_plots        = Plot.objects.count()
    total_area         = Plot.objects.aggregate(Sum('total_area'))['total_area__sum'] or 0
    avg_area           = Plot.objects.aggregate(Avg('total_area'))['total_area__avg'] or 0
    possession_yes     = Plot.objects.filter(possession_status='YES').count()
    possession_no      = Plot.objects.filter(possession_status='NO').count()
    operational_plots  = Plot.objects.filter(on_ground_status='OPERATIONAL').count()
    under_construction = Plot.objects.filter(construction_status='IN_PROGRESS').count()
    with_violations    = Plot.objects.exclude(violation_status='NO_VIOLATION').count()

    # ── Category distribution ──
    category_data   = Plot.objects.values('plot_category').annotate(count=Count('plot_category')).order_by('plot_category')
    categories      = [i['plot_category'] for i in category_data]
    category_counts = [i['count'] for i in category_data]

    # ── Construction status chart ──
    construction_map = {
        'NOT_STARTED': 'Not Started',
        'IN_PROGRESS': 'In Progress',
        'COMPLETED':   'Completed',
        'HALTED':      'Halted',
    }
    construction_data   = Plot.objects.values('construction_status').annotate(count=Count('construction_status'))
    construction_labels = [construction_map.get(i['construction_status'], i['construction_status']) for i in construction_data]
    construction_counts = [i['count'] for i in construction_data]

    # ── On ground status chart ──
    ground_map = {
        'VACANT':          'Vacant',
        'CONSTRUCTION':    'Under Construction',
        'OPERATIONAL':     'Operational',
        'NON_OPERATIONAL': 'Non Operational',
        'CLOSED':          'Closed',
    }
    ground_data   = Plot.objects.values('on_ground_status').annotate(count=Count('on_ground_status'))
    ground_labels = [ground_map.get(i['on_ground_status'], i['on_ground_status']) for i in ground_data]
    ground_counts = [i['count'] for i in ground_data]

    # ── Violation status chart ──
    violation_color_map = {
        'NO_VIOLATION': ('#28a745', 'No Violation'),
        'MINOR':        ('#ffc107', 'Minor'),
        'MAJOR':        ('#dc3545', 'Major'),
        'CRITICAL':     ('#721c24', 'Critical'),
    }
    violation_data   = Plot.objects.values('violation_status').annotate(count=Count('violation_status'))
    violation_labels = []
    violation_counts = []
    violation_colors = []
    for i in violation_data:
        color, label = violation_color_map.get(i['violation_status'], ('#6c757d', i['violation_status']))
        violation_labels.append(label)
        violation_colors.append(color)
        violation_counts.append(i['count'])

    # ── Monthly additions (last 6 months) ──
    end_date       = timezone.now().date()
    monthly_labels = []
    monthly_data   = []
    for i in range(5, -1, -1):
        m_end   = end_date - timedelta(days=30 * i)
        m_start = m_end   - timedelta(days=30)
        monthly_labels.append(m_start.strftime('%b %Y'))
        monthly_data.append(
            Plot.objects.filter(created_at__date__gte=m_start, created_at__date__lte=m_end).count()
        )

    # ── Ownership distribution ──
    ownership_map  = {
        'OWNER':      'Owner',
        'LEASEHOLD':  'Leasehold',
        'RENTED':     'Rented',
        'GOVERNMENT': 'Government',
        'OTHER':      'Other',
    }
    ownership_data   = Plot.objects.values('owning_type').annotate(count=Count('owning_type'))
    ownership_labels = [ownership_map.get(i['owning_type'], i['owning_type']) for i in ownership_data]
    ownership_counts = [i['count'] for i in ownership_data]

    # ── Recent activity ──
    recent_plots   = Plot.objects.order_by('-created_at')[:5]
    recent_updates = Plot.objects.exclude(updated_at=F('created_at')).order_by('-updated_at')[:5]
    top_projects   = Plot.objects.values('project_name').annotate(total_area=Sum('total_area')).order_by('-total_area')[:5]

    context = {
        # Stats
        'total_plots':        total_plots,
        'total_area':         round(total_area, 2),
        'avg_area':           round(avg_area, 2),
        'possession_yes':     possession_yes,
        'possession_no':      possession_no,
        'operational_plots':  operational_plots,
        'under_construction': under_construction,
        'with_violations':    with_violations,

        # Chart data (JSON for JS)
        'categories':          json.dumps(categories),
        'category_counts':     json.dumps(category_counts),
        'construction_labels': json.dumps(construction_labels),
        'construction_counts': json.dumps(construction_counts),
        'ground_labels':       json.dumps(ground_labels),
        'ground_counts':       json.dumps(ground_counts),
        'violation_labels':    json.dumps(violation_labels),
        'violation_counts':    json.dumps(violation_counts),
        'violation_colors':    json.dumps(violation_colors),
        'monthly_labels':      json.dumps(monthly_labels),
        'monthly_data':        json.dumps(monthly_data),
        'ownership_labels':    json.dumps(ownership_labels),
        'ownership_counts':    json.dumps(ownership_counts),

        # Tables
        'recent_plots':   recent_plots,
        'recent_updates': recent_updates,
        'top_projects':   top_projects,
    }

    return render(request, 'plots/dashboard.html', context)


# ═══════════════════════════════════════════════════════════════
# PLOT LIST
# ═══════════════════════════════════════════════════════════════

@login_required_custom
def plot_list(request):
    """List all plots with search, filter, and pagination."""

    plots     = Plot.objects.all()
    all_plots = Plot.objects.all()   # unfiltered, used for sidebar stats

    # ── Search ──
    search_query = request.GET.get('search', '').strip()
    if search_query:
        plots = plots.filter(
            Q(plot_no__icontains=search_query)       |
            Q(project_name__icontains=search_query)  |
            Q(owner_name__icontains=search_query)    |
            Q(owner_cnic__icontains=search_query)
        )

    # ── Filters ──
    category   = request.GET.get('category', '')
    possession = request.GET.get('possession', '')
    status     = request.GET.get('status', '')
    estate     = request.GET.get('estate', '')

    if category:   plots = plots.filter(plot_category=category)
    if possession: plots = plots.filter(possession_status=possession)
    if status:     plots = plots.filter(on_ground_status=status)
    if estate:     plots = plots.filter(estate_name=estate)

    # ── Sidebar counts (always from unfiltered set) ──
    possession_count   = all_plots.filter(possession_status='YES').count()
    construction_count = all_plots.filter(construction_status='IN_PROGRESS').count()
    operational_count  = all_plots.filter(on_ground_status='OPERATIONAL').count()

    # ── Pagination (20 per page) ──
    paginator = Paginator(plots, 20)
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'plots/plot_list.html', {
        'page_obj':          page_obj,
        'search_query':      search_query,
        'category':          category,
        'possession':        possession,
        'status':            status,
        'estate':            estate,
        'possession_count':  possession_count,
        'construction_count':construction_count,
        'operational_count': operational_count,
    })


# ═══════════════════════════════════════════════════════════════
# PLOT DETAIL
# ═══════════════════════════════════════════════════════════════

@login_required_custom
def plot_detail(request, pk):
    """View full details of a single plot."""
    plot     = get_object_or_404(Plot, pk=pk)
    history  = plot.history.all()[:10]
    documents = plot.documents.all()

    return render(request, 'plots/plot_detail.html', {
        'plot':      plot,
        'history':   history,
        'documents': documents,
    })


# ═══════════════════════════════════════════════════════════════
# PLOT CREATE
# ═══════════════════════════════════════════════════════════════

@editor_required
def plot_create(request):
    """Create a new plot record. Also handles optional PDF document upload."""
    if request.method == 'POST':
        form     = PlotForm(request.POST)
        doc_form = PlotDocumentForm(request.POST, request.FILES)

        if form.is_valid():
            # Save plot
            plot             = form.save(commit=False)
            plot.created_by  = request.user
            plot.updated_by  = request.user
            plot._changed_by = request.user
            plot.save()

            # Save document only if a file was actually uploaded
            if request.FILES.get('file'):
                if doc_form.is_valid():
                    doc             = doc_form.save(commit=False)
                    doc.plot        = plot
                    doc.uploaded_by = request.user
                    doc.save()
                else:
                    messages.warning(request, 'Plot saved but document upload failed. Please check the file.')

            messages.success(request, f'Plot {plot.plot_no} created successfully!')
            return redirect('plot_detail', pk=plot.plot_no)

    else:
        form     = PlotForm()
        doc_form = PlotDocumentForm()

    return render(request, 'plots/plot_form.html', {
        'form':        form,
        'doc_form':    doc_form,
        'title':       'Add New Plot',
        'button_text': 'Create Plot',
    })


# ═══════════════════════════════════════════════════════════════
# PLOT UPDATE
# ═══════════════════════════════════════════════════════════════

@editor_required
def plot_update(request, pk):
    """Update an existing plot. Also handles new PDF document uploads."""
    plot = get_object_or_404(Plot, pk=pk)

    if request.method == 'POST':
        form     = PlotForm(request.POST, instance=plot)
        doc_form = PlotDocumentForm(request.POST, request.FILES)

        if form.is_valid():
            # Save plot
            plot             = form.save(commit=False)
            plot.updated_by  = request.user
            plot._changed_by = request.user
            plot.save()

            # Save document only if a file was actually uploaded
            if request.FILES.get('file'):
                if doc_form.is_valid():
                    doc             = doc_form.save(commit=False)
                    doc.plot        = plot
                    doc.uploaded_by = request.user
                    doc.save()
                else:
                    messages.warning(request, 'Plot saved but document upload failed. Please check the file.')

            messages.success(request, f'Plot {plot.plot_no} updated successfully!')
            return redirect('plot_detail', pk=plot.plot_no)

    else:
        form     = PlotForm(instance=plot)
        doc_form = PlotDocumentForm()

    return render(request, 'plots/plot_form.html', {
        'form':          form,
        'doc_form':      doc_form,
        'title':         f'Edit Plot {plot.plot_no}',
        'button_text':   'Save Changes',
        'plot':          plot,
        'existing_docs': plot.documents.all(),
    })


# ═══════════════════════════════════════════════════════════════
# PLOT DELETE
# ═══════════════════════════════════════════════════════════════

@admin_required
def plot_delete(request, pk):
    """Delete a plot record. Admin only."""
    plot = get_object_or_404(Plot, pk=pk)

    if request.method == 'POST':
        plot_no = plot.plot_no
        plot.delete()
        messages.success(request, f'Plot {plot_no} has been deleted.')
        return redirect('plot_list')

    return redirect('plot_list')


# ═══════════════════════════════════════════════════════════════
# DOCUMENT DELETE
# ═══════════════════════════════════════════════════════════════

@editor_required
def document_delete(request, pk):
    """Delete a single PDF document attached to a plot."""
    doc     = get_object_or_404(PlotDocument, pk=pk)
    plot_no = doc.plot.plot_no

    if request.method == 'POST':
        doc.file.delete(save=False)   # remove file from disk
        doc.delete()
        messages.success(request, 'Document deleted successfully.')

    return redirect('plot_update', pk=plot_no)


# ═══════════════════════════════════════════════════════════════
# INDUSTRIAL ESTATES (static page)
# ═══════════════════════════════════════════════════════════════

@login_required_custom
def estates(request):
    """Static page showing all 4 industrial estates."""
    return render(request, 'plots/estates.html')


# ═══════════════════════════════════════════════════════════════
# USER MANAGEMENT  (Admin only)
# ═══════════════════════════════════════════════════════════════

@admin_required
def user_list(request):
    """List all system users."""
    from django.contrib.auth import get_user_model
    User  = get_user_model()
    users = User.objects.all().order_by('username')
    return render(request, 'plots/user_list.html', {'users': users})


@admin_required
def user_create(request):
    """Create a new user with a role."""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully!')
            return redirect('user_list')
    else:
        form = UserCreateForm()

    return render(request, 'plots/user_form.html', {
        'form':        form,
        'title':       'Create New User',
        'button_text': 'Create User',
    })


@admin_required
def user_edit(request, pk):
    """Edit an existing user's details or role."""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    user = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.username} updated successfully!')
            return redirect('user_list')
    else:
        form = UserEditForm(instance=user)

    return render(request, 'plots/user_form.html', {
        'form':        form,
        'title':       f'Edit User: {user.username}',
        'button_text': 'Save Changes',
        'edit_user':   user,
    })


@admin_required
def user_delete(request, pk):
    """Delete a user. Admin cannot delete their own account."""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    user = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        if user == request.user:
            messages.error(request, 'You cannot delete your own account.')
        else:
            username = user.username
            user.delete()
            messages.success(request, f'User {username} deleted.')
        return redirect('user_list')

    return redirect('user_list')







# ═══════════════════════════════════════════════════════════════
# EXCEL BULK UPLOAD  — replace the entire excel_upload section
# at the bottom of plots/views.py with this
# ═══════════════════════════════════════════════════════════════

import openpyxl
from datetime import date, datetime as dt


DATE_FIELDS    = {"possession_date","construction_start_date","expected_completion_date","actual_completion_date","violation_date"}
DECIMAL_FIELDS = {"total_area","excess_area","less_area","total_covered_area","total_open_space"}


def _to_date(val):
    if val is None: return None
    if isinstance(val, date): return val
    if isinstance(val, dt):   return val.date()
    s = str(val).strip()
    if not s: return None
    for fmt in ("%Y-%m-%d","%d-%m-%Y","%d/%m/%Y","%m/%d/%Y"):
        try: return dt.strptime(s, fmt).date()
        except ValueError: pass
    return None


def _to_decimal(val):
    if val is None or str(val).strip() == "": return None
    try: return float(str(val).replace(",",""))
    except: return None


def _str(val):
    if val is None: return None
    s = str(val).strip()
    return s if s else None


# Fixed column order — MUST match the template exactly (columns A→AJ)
FIELD_ORDER = [
    "plot_no","project_name","estate_name","nature","plot_category",
    "on_ground_status","line_of_production",
    "owner_name","owner_cnic","owning_type","owner_phone","owner_email",
    "owner_address","contact_person_name","contact_person_phone","contact_person_email",
    "total_area","excess_area","less_area","area_remarks",
    "possession_status","possession_letter_no","possession_date",
    "building_plan_status","total_covered_area","total_open_space",
    "construction_status","construction_start_date","expected_completion_date","actual_completion_date",
    "violation_status","violation_details","violation_date",
    "legal_status","court_case_no","legal_history",
]


@editor_required
def excel_upload(request):
    if request.method == "GET":
        return render(request, "plots/excel_upload.html")

    uploaded_file = request.FILES.get("excel_file")
    if not uploaded_file:
        messages.error(request, "No file selected.")
        return render(request, "plots/excel_upload.html")

    if not uploaded_file.name.lower().endswith((".xlsx", ".xls")):
        messages.error(request, "Only .xlsx or .xls files are accepted.")
        return render(request, "plots/excel_upload.html")

    try:
        wb = openpyxl.load_workbook(uploaded_file, data_only=True)
    except Exception as e:
        messages.error(request, f"Could not read file: {e}")
        return render(request, "plots/excel_upload.html")

    ws = wb.active

    # Data starts at row 7 (rows 1-3 title, 4 section headers, 5 col headers, 6 hints)
    DATA_START = 7

    created = []
    skipped = []
    errors  = []

    for row in ws.iter_rows(min_row=DATA_START):
        # Read values by position
        vals = [cell.value for cell in row]

        # Skip completely empty rows
        if not any(v for v in vals if v is not None and str(v).strip()):
            continue

        # Build field dict from fixed positions
        raw = {}
        for i, field in enumerate(FIELD_ORDER):
            raw[field] = vals[i] if i < len(vals) else None

        plot_no = _str(raw.get("plot_no"))
        if not plot_no:
            continue

        row_num = row[0].row

        # Skip duplicates
        if Plot.objects.filter(plot_no=plot_no).exists():
            skipped.append({"plot_no": plot_no, "reason": "Already exists"})
            continue

        # Validate required fields
        missing = []
        for rf in ["plot_no", "project_name", "owner_name", "total_area"]:
            if not raw.get(rf):
                missing.append(rf)
        if missing:
            errors.append({"row": row_num, "plot_no": plot_no, "reason": f"Missing: {', '.join(missing)}"})
            continue

        # Build kwargs
        kwargs = {"created_by": request.user, "updated_by": request.user}

        for field, value in raw.items():
            if field in DECIMAL_FIELDS:
                parsed = _to_decimal(value)
                if parsed is not None:
                    kwargs[field] = parsed
            elif field in DATE_FIELDS:
                parsed = _to_date(value)
                if parsed:
                    kwargs[field] = parsed
            else:
                parsed = _str(value)
                if parsed:
                    kwargs[field] = parsed

        # Defaults for choice fields
        kwargs.setdefault("plot_category",       "A")
        kwargs.setdefault("estate_name",         "JHELUM")
        kwargs.setdefault("nature",              "INDUSTRIAL")
        kwargs.setdefault("possession_status",   "NO")
        kwargs.setdefault("building_plan_status","PENDING")
        kwargs.setdefault("construction_status", "NOT_STARTED")
        kwargs.setdefault("violation_status",    "NO_VIOLATION")
        kwargs.setdefault("on_ground_status",    "VACANT")
        kwargs.setdefault("owning_type",         "OWNER")

        try:
            plot = Plot(**kwargs)
            plot._changed_by = request.user
            plot.save()
            created.append(plot_no)
        except Exception as e:
            errors.append({"row": row_num, "plot_no": plot_no, "reason": str(e)})

    # Messages
    if created:
        messages.success(request, f"{len(created)} plot(s) imported successfully.")
    if skipped:
        messages.warning(request, f"{len(skipped)} row(s) skipped (already exist).")
    if errors:
        messages.error(request, f"{len(errors)} row(s) had errors.")

    return render(request, "plots/excel_upload.html", {
        "created":       created,
        "skipped":       skipped,
        "errors":        errors,
        "created_count": len(created),
        "skipped_count": len(skipped),
        "error_count":   len(errors),
    })


@editor_required
def download_template(request):
    import os
    from django.http import FileResponse, Http404
    template_path = os.path.join(
        __import__('django').conf.settings.BASE_DIR,
        "plots", "static", "plot_upload_template.xlsx"
    )
    if not os.path.exists(template_path):
        raise Http404("Template not found.")
    response = FileResponse(
        open(template_path, "rb"),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="PSIC_Plot_Upload_Template.xlsx"'
    return response
