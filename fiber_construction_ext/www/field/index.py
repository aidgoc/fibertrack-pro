"""
Field PWA page controller for Fiber Construction
"""

import frappe
from frappe.utils import now, getdate, get_fullname
import json

def get_context(context):
    """Set up field PWA page context"""
    
    # Check if user is logged in
    if frappe.session.user == 'Guest':
        frappe.local.flags.redirect_location = '/login?redirect-to=/field/'
        raise frappe.Redirect
    
    # Check basic permissions
    if not frappe.has_permission("Task", "read"):
        frappe.throw("Not permitted to access field application", frappe.PermissionError)
    
    context.title = "Fiber Field App"
    context.no_cache = 1
    context.show_sidebar = 0
    
    # Get user information
    user = frappe.get_doc("User", frappe.session.user)
    
    # Get user's current assignments
    current_assignments = frappe.db.sql("""
        SELECT 
            t.name as task_id,
            t.subject as task_name,
            t.project,
            t.status,
            t.priority,
            t.exp_start_date,
            t.exp_end_date,
            t.progress,
            t.custom_task_latitude as task_lat,
            t.custom_task_longitude as task_lng,
            t.custom_location_description as location_desc,
            p.project_name
        FROM `tabTask` t
        LEFT JOIN `tabProject` p ON t.project = p.name
        WHERE t.assigned_to = %s 
        AND t.status IN ('Open', 'Working')
        AND t.docstatus <= 1
        ORDER BY t.exp_start_date ASC
        LIMIT 20
    """, (frappe.session.user,), as_dict=True)
    
    # Get recent daily reports for reference
    recent_reports = frappe.db.sql("""
        SELECT 
            dr.name as report_id,
            dr.report_date,
            dr.project,
            dr.project_name,
            dr.work_summary,
            dr.completion_percentage
        FROM `tabDaily Report` dr
        WHERE dr.reporting_person = %s
        AND dr.report_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        ORDER BY dr.report_date DESC
        LIMIT 5
    """, (frappe.session.user,), as_dict=True)
    
    # App configuration and initial data
    context.app_config = {
        "user": {
            "email": frappe.session.user,
            "full_name": get_fullname(frappe.session.user),
            "role": frappe.get_roles(frappe.session.user),
            "image": user.user_image
        },
        "api_base": frappe.utils.get_url(),
        "csrf_token": frappe.sessions.get_csrf_token(),
        "current_assignments": current_assignments,
        "recent_reports": recent_reports,
        "app_version": "1.2.0",
        "offline_enabled": True,
        "features": {
            "daily_reports": True,
            "photo_upload": True,
            "task_management": True,
            "gps_tracking": True,
            "offline_sync": True
        }
    }
    
    # Handle action parameters for deep linking
    action = frappe.form_dict.get('action')
    if action:
        context.app_config['initial_action'] = action
        context.app_config['action_params'] = {
            'task_id': frappe.form_dict.get('task'),
            'project_id': frappe.form_dict.get('project')
        }
    
    return context


