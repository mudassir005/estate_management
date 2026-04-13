# plots/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg, F
from django.utils import timezone
from datetime import timedelta
import json
from .models import Plot, PlotHistory
from .forms import PlotForm

@login_required(login_url='/admin/login/')
def dashboard(request):
    """Enhanced Dashboard with charts and metrics"""
    
    # Basic Stats
    total_plots = Plot.objects.count()
    total_area = Plot.objects.aggregate(Sum('total_area'))['total_area__sum'] or 0
    avg_area = Plot.objects.aggregate(Avg('total_area'))['total_area__avg'] or 0
    
    # Status Counts
    possession_yes = Plot.objects.filter(possession_status='YES').count()
    possession_no = Plot.objects.filter(possession_status='NO').count()
    
    # Category Distribution
    category_data = Plot.objects.values('plot_category').annotate(
        count=Count('plot_category')
    ).order_by('plot_category')
    
    categories = [item['plot_category'] for item in category_data]
    category_counts = [item['count'] for item in category_data]
    
    # Construction Status
    construction_data = Plot.objects.values('construction_status').annotate(
        count=Count('construction_status')
    )
    
    construction_labels = []
    construction_counts = []
    for item in construction_data:
        status = item['construction_status']
        if status == 'NOT_STARTED':
            construction_labels.append('Not Started')
        elif status == 'IN_PROGRESS':
            construction_labels.append('In Progress')
        elif status == 'COMPLETED':
            construction_labels.append('Completed')
        elif status == 'HALTED':
            construction_labels.append('Halted')
        else:
            construction_labels.append(status)
        construction_counts.append(item['count'])
    
    # On Ground Status
    ground_status_data = Plot.objects.values('on_ground_status').annotate(
        count=Count('on_ground_status')
    )
    
    ground_labels = []
    ground_counts = []
    for item in ground_status_data:
        status = item['on_ground_status']
        if status == 'VACANT':
            ground_labels.append('Vacant')
        elif status == 'CONSTRUCTION':
            ground_labels.append('Under Construction')
        elif status == 'OPERATIONAL':
            ground_labels.append('Operational')
        elif status == 'NON_OPERATIONAL':
            ground_labels.append('Non Operational')
        elif status == 'CLOSED':
            ground_labels.append('Closed')
        else:
            ground_labels.append(status)
        ground_counts.append(item['count'])
    
    # Violation Status
    violation_data = Plot.objects.values('violation_status').annotate(
        count=Count('violation_status')
    )
    
    violation_labels = []
    violation_counts = []
    violation_colors = []
    for item in violation_data:
        status = item['violation_status']
        if status == 'NO_VIOLATION':
            violation_labels.append('No Violation')
            violation_colors.append('#28a745')
        elif status == 'MINOR':
            violation_labels.append('Minor')
            violation_colors.append('#ffc107')
        elif status == 'MAJOR':
            violation_labels.append('Major')
            violation_colors.append('#dc3545')
        elif status == 'CRITICAL':
            violation_labels.append('Critical')
            violation_colors.append('#721c24')
        else:
            violation_labels.append(status)
            violation_colors.append('#6c757d')
        violation_counts.append(item['count'])
    
    # Monthly Additions (Last 6 months)
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=180)
    
    monthly_data = []
    monthly_labels = []
    
    for i in range(5, -1, -1):
        month_end = end_date - timedelta(days=30*i)
        month_start = month_end - timedelta(days=30)
        
        count = Plot.objects.filter(
            created_at__date__gte=month_start,
            created_at__date__lte=month_end
        ).count()
        
        monthly_data.append(count)
        monthly_labels.append(month_start.strftime('%b %Y'))
    
    # Recent Activity
    recent_plots = Plot.objects.order_by('-created_at')[:5]
    recent_updates = Plot.objects.exclude(
        updated_at=F('created_at')
    ).order_by('-updated_at')[:5]
    
    # Top Projects by Area
    top_projects = Plot.objects.values('project_name').annotate(
        total_area=Sum('total_area')
    ).order_by('-total_area')[:5]
    
    # Ownership Type Distribution
    ownership_data = Plot.objects.values('owning_type').annotate(
        count=Count('owning_type')
    )
    
    ownership_labels = []
    ownership_counts = []
    for item in ownership_data:
        owning_type = item['owning_type']
        if owning_type == 'OWNER':
            ownership_labels.append('Owner')
        elif owning_type == 'LEASEHOLD':
            ownership_labels.append('Leasehold')
        elif owning_type == 'RENTED':
            ownership_labels.append('Rented')
        elif owning_type == 'GOVERNMENT':
            ownership_labels.append('Government')
        elif owning_type == 'OTHER':
            ownership_labels.append('Other')
        else:
            ownership_labels.append(owning_type)
        ownership_counts.append(item['count'])
    
    # Quick Stats for Cards
    operational_plots = Plot.objects.filter(on_ground_status='OPERATIONAL').count()
    under_construction = Plot.objects.filter(construction_status='IN_PROGRESS').count()
    with_violations = Plot.objects.exclude(violation_status='NO_VIOLATION').count()
    
    context = {
        'total_plots': total_plots,
        'total_area': round(total_area, 2),
        'avg_area': round(avg_area, 2),
        'possession_yes': possession_yes,
        'possession_no': possession_no,
        'operational_plots': operational_plots,
        'under_construction': under_construction,
        'with_violations': with_violations,
        
        # Chart Data
        'categories': json.dumps(categories),
        'category_counts': json.dumps(category_counts),
        'construction_labels': json.dumps(construction_labels),
        'construction_counts': json.dumps(construction_counts),
        'ground_labels': json.dumps(ground_labels),
        'ground_counts': json.dumps(ground_counts),
        'violation_labels': json.dumps(violation_labels),
        'violation_counts': json.dumps(violation_counts),
        'violation_colors': json.dumps(violation_colors),
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_data': json.dumps(monthly_data),
        'ownership_labels': json.dumps(ownership_labels),
        'ownership_counts': json.dumps(ownership_counts),
        
        # Recent Activity
        'recent_plots': recent_plots,
        'recent_updates': recent_updates,
        'top_projects': top_projects,
    }
    
    return render(request, 'plots/dashboard.html', context)

@login_required(login_url='/admin/login/')
def plot_create(request):
    """Create a new plot record"""
    if request.method == 'POST':
        form = PlotForm(request.POST)
        if form.is_valid():
            plot = form.save(commit=False)
            plot.created_by = request.user
            plot.updated_by = request.user
            plot.save()
            
            messages.success(request, f'Plot {plot.plot_no} created successfully!')
            return redirect('plot_detail', pk=plot.plot_no)
    else:
        form = PlotForm()
    
    return render(request, 'plots/plot_form.html', {
        'form': form,
        'title': 'Add New Plot',
        'button_text': 'Create Plot'
    })

@login_required(login_url='/admin/login/')
def plot_update(request, pk):
    """Update an existing plot record"""
    plot = get_object_or_404(Plot, pk=pk)
    
    if request.method == 'POST':
        form = PlotForm(request.POST, instance=plot)
        if form.is_valid():
            plot = form.save(commit=False)
            plot.updated_by = request.user
            plot.save()
            
            messages.success(request, f'Plot {plot.plot_no} updated successfully!')
            return redirect('plot_detail', pk=plot.plot_no)
    else:
        form = PlotForm(instance=plot)
    
    return render(request, 'plots/plot_form.html', {
        'form': form,
        'title': f'Edit Plot {plot.plot_no}',
        'button_text': 'Update Plot',
        'plot': plot
    })

@login_required(login_url='/admin/login/')
def plot_detail(request, pk):
    """View plot details"""
    plot = get_object_or_404(Plot, pk=pk)
    history = plot.history.all()[:10]  # Last 10 changes
    
    return render(request, 'plots/plot_detail.html', {
        'plot': plot,
        'history': history
    })

@login_required(login_url='/admin/login/')
def plot_list(request):
    """List all plots with search and filter"""
    plots = Plot.objects.all()
    
    # Store original queryset for stats
    all_plots = plots
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        plots = plots.filter(
            Q(plot_no__icontains=search_query) |
            Q(project_name__icontains=search_query) |
            Q(owner_name__icontains=search_query)
        )
    
    # Filter by category
    category = request.GET.get('category', '')
    if category:
        plots = plots.filter(plot_category=category)
    
    # Filter by possession status
    possession = request.GET.get('possession', '')
    if possession:
        plots = plots.filter(possession_status=possession)
    
    # Filter by on ground status
    status = request.GET.get('status', '')
    if status:
        plots = plots.filter(on_ground_status=status)
    
    # Calculate stats
    possession_count = all_plots.filter(possession_status='YES').count()
    construction_count = all_plots.filter(construction_status='IN_PROGRESS').count()
    operational_count = all_plots.filter(on_ground_status='OPERATIONAL').count()
    
    # Pagination
    paginator = Paginator(plots, 20)  # Show 20 plots per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'plots/plot_list.html', {
        'page_obj': page_obj,
        'search_query': search_query,
        'category': category,
        'possession': possession,
        'possession_count': possession_count,
        'construction_count': construction_count,
        'operational_count': operational_count,
    })

@login_required(login_url='/admin/login/')
def plot_delete(request, pk):
    """Delete a plot record"""
    plot = get_object_or_404(Plot, pk=pk)
    
    if request.method == 'POST':
        plot_no = plot.plot_no
        plot.delete()
        messages.success(request, f'Plot {plot_no} deleted successfully!')
        return redirect('plot_list')
    
    return redirect('plot_list')
