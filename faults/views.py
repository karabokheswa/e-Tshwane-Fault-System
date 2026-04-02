from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from .models import FaultReport, FaultCategory, FaultUpdate
from .forms import FaultReportForm
import folium
from folium.plugins import MarkerCluster
from datetime import datetime

def home(request):
    """Home page view with map"""
    # Create base map centered on Pretoria
    m = folium.Map(
        location=[-25.7461, 28.1881],
        zoom_start=12,
        tiles='OpenStreetMap'
    )
    
    # Add marker cluster
    marker_cluster = MarkerCluster().add_to(m)
    
    # Add all fault reports to map
    faults = FaultReport.objects.filter(latitude__isnull=False, longitude__isnull=False)
    
    for fault in faults:
        # Determine color based on status
        status_colors = {
            'pending': 'red',
            'assigned': 'orange',
            'in_progress': 'blue',
            'resolved': 'green',
            'rejected': 'gray',
        }
        color = status_colors.get(fault.status, 'red')
        
        popup_html = f"""
        <div style="font-family: Arial; min-width: 200px;">
            <h5>{fault.title}</h5>
            <p><strong>Reference:</strong> {fault.reference_number}</p>
            <p><strong>Status:</strong> {fault.get_status_display()}</p>
            <p><strong>Category:</strong> {fault.category.get_name_display()}</p>
            <p><strong>Reported:</strong> {fault.created_at.strftime('%Y-%m-%d')}</p>
            <a href="/faults/track/{fault.reference_number}/" target="_blank">View Details</a>
        </div>
        """
        
        folium.Marker(
            location=[float(fault.latitude), float(fault.longitude)],
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(color=color, icon='info-sign')
        ).add_to(marker_cluster)
    
    # Convert map to HTML
    map_html = m._repr_html_()
    
    # Get statistics
    total_faults = FaultReport.objects.count()
    pending_faults = FaultReport.objects.filter(status='pending').count()
    resolved_faults = FaultReport.objects.filter(status='resolved').count()
    
    context = {
        'map_html': map_html,
        'total_faults': total_faults,
        'pending_faults': pending_faults,
        'resolved_faults': resolved_faults,
        'categories': FaultCategory.objects.all(),
    }
    return render(request, 'faults/home.html', context)

def report_fault(request):
    """Report a new fault"""
    if request.method == 'POST':
        form = FaultReportForm(request.POST, request.FILES)
        if form.is_valid():
            fault = form.save()
            messages.success(request, f'Fault reported successfully! Your reference number is: {fault.reference_number}')
            return redirect('track_fault', reference_number=fault.reference_number)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = FaultReportForm()
    
    return render(request, 'faults/report_fault.html', {'form': form})

def track_fault(request, reference_number):
    """Track a specific fault"""
    fault = get_object_or_404(FaultReport, reference_number=reference_number)
    
    # Create map for this specific fault
    if fault.latitude and fault.longitude:
        m = folium.Map(
            location=[float(fault.latitude), float(fault.longitude)],
            zoom_start=15,
            tiles='OpenStreetMap'
        )
        
        status_colors = {
            'pending': 'red',
            'assigned': 'orange',
            'in_progress': 'blue',
            'resolved': 'green',
            'rejected': 'gray',
        }
        color = status_colors.get(fault.status, 'red')
        
        folium.Marker(
            location=[float(fault.latitude), float(fault.longitude)],
            popup=fault.title,
            icon=folium.Icon(color=color, icon='info-sign')
        ).add_to(m)
        
        map_html = m._repr_html_()
    else:
        map_html = None
    
    context = {
        'fault': fault,
        'map_html': map_html,
    }
    return render(request, 'faults/track_fault.html', context)

def my_reports(request):
    """View all reports by email"""
    email = request.GET.get('email', '')
    reports = []
    
    if email:
        reports = FaultReport.objects.filter(reporter_email=email)
    
    context = {'reports': reports, 'search_email': email}
    return render(request, 'faults/my_reports.html', context)