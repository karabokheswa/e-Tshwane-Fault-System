from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from faults.models import FaultReport, FaultCategory, FaultUpdate
from django.contrib.auth.models import User
from datetime import datetime, timedelta

def is_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Main admin dashboard"""
    # Get statistics
    total_reports = FaultReport.objects.count()
    pending_reports = FaultReport.objects.filter(status='pending').count()
    in_progress_reports = FaultReport.objects.filter(status='in_progress').count()
    resolved_reports = FaultReport.objects.filter(status='resolved').count()
    
    # Get recent reports
    recent_reports = FaultReport.objects.all()[:10]
    
    # Get reports by category
    category_stats = FaultCategory.objects.annotate(
        count=Count('faultreport')
    ).values('name', 'count')
    
    # Get reports by status
    status_stats = FaultReport.objects.values('status').annotate(count=Count('status'))
    
    # Get reports by priority
    priority_stats = FaultReport.objects.values('priority').annotate(count=Count('priority'))
    
    # Get reports from last 7 days
    last_week = timezone.now() - timedelta(days=7)
    weekly_reports = FaultReport.objects.filter(created_at__gte=last_week).count()
    
    context = {
        'total_reports': total_reports,
        'pending_reports': pending_reports,
        'in_progress_reports': in_progress_reports,
        'resolved_reports': resolved_reports,
        'weekly_reports': weekly_reports,
        'recent_reports': recent_reports,
        'category_stats': category_stats,
        'status_stats': status_stats,
        'priority_stats': priority_stats,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def manage_reports(request):
    """Manage all fault reports"""
    reports = FaultReport.objects.all()
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    
    if status_filter:
        reports = reports.filter(status=status_filter)
    if category_filter:
        reports = reports.filter(category__name=category_filter)
    
    context = {
        'reports': reports,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'categories': FaultCategory.objects.all(),
    }
    return render(request, 'dashboard/manage_reports.html', context)

@login_required
@user_passes_test(is_admin)
def update_report_status(request, report_id):
    """Update report status"""
    report = get_object_or_404(FaultReport, id=report_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        admin_notes = request.POST.get('admin_notes', '')
        assigned_to_id = request.POST.get('assigned_to')
        
        old_status = report.status
        report.status = new_status
        report.admin_notes = admin_notes
        
        if assigned_to_id:
            report.assigned_to = get_object_or_404(User, id=assigned_to_id)
        
        if new_status == 'resolved' and not report.resolved_at:
            report.resolved_at = timezone.now()
        
        report.save()
        
        # Create update record
        FaultUpdate.objects.create(
            fault=report,
            status=new_status,
            comment=f"Status changed from {old_status} to {new_status}. {admin_notes}",
            updated_by=request.user
        )
        
        messages.success(request, f'Report {report.reference_number} status updated successfully!')
    
    return redirect('manage_reports')

@login_required
@user_passes_test(is_admin)
def report_detail(request, report_id):
    """View report details"""
    report = get_object_or_404(FaultReport, id=report_id)
    staff_users = User.objects.filter(is_staff=True)
    
    context = {
        'report': report,
        'staff_users': staff_users,
        'status_choices': FaultReport.STATUS_CHOICES,
    }
    return render(request, 'dashboard/report_detail.html', context)