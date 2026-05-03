"""
Forms page controller for Fiber Construction
Handles change requests, permits, and quality inspections
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, get_fullname
import json

def get_context(context):
    """Set up forms page context"""
    
    # Check if user is logged in
    if frappe.session.user == 'Guest':
        frappe.local.flags.redirect_location = '/login?redirect-to=/forms/'
        raise frappe.Redirect
    
    # Check basic permissions
    if not frappe.has_permission("Project", "read"):
        frappe.throw("Not permitted to access forms", frappe.PermissionError)
    
    context.title = "Construction Forms"
    context.no_cache = 1
    context.show_sidebar = 0
    
    # Get user information
    user = frappe.get_doc("User", frappe.session.user)
    
    # Get user's projects for form selection
    user_projects = frappe.db.sql("""
        SELECT DISTINCT 
            p.name as project_id,
            p.project_name,
            p.status,
            p.custom_fiber_type as fiber_type,
            p.custom_installation_method as installation_method
        FROM `tabProject` p
        LEFT JOIN `tabTask` t ON t.project = p.name
        WHERE (t.assigned_to = %s OR p.owner = %s OR p.project_manager = %s)
        AND p.docstatus <= 1
        ORDER BY p.modified DESC
        LIMIT 50
    """, (frappe.session.user, frappe.session.user, frappe.session.user), as_dict=True)
    
    # Get existing submissions for current user
    change_requests = frappe.db.sql("""
        SELECT 
            cr.name,
            cr.request_title,
            cr.project,
            cr.project_name,
            cr.status,
            cr.priority,
            cr.creation,
            cr.approval_status
        FROM `tabChange Request` cr
        WHERE cr.requested_by = %s
        ORDER BY cr.creation DESC
        LIMIT 10
    """, (frappe.session.user,), as_dict=True)
    
    permits = frappe.db.sql("""
        SELECT 
            p.name,
            p.permit_title,
            p.project,
            p.project_name,
            p.permit_type,
            p.status,
            p.creation,
            p.expiry_date
        FROM `tabPermit` p
        WHERE p.requested_by = %s
        ORDER BY p.creation DESC
        LIMIT 10
    """, (frappe.session.user,), as_dict=True)
    
    quality_inspections = frappe.db.sql("""
        SELECT 
            qi.name,
            qi.inspection_title,
            qi.project,
            qi.project_name,
            qi.inspection_type,
            qi.status,
            qi.creation,
            qi.inspection_date
        FROM `tabQuality Inspection` qi
        WHERE qi.inspector = %s OR qi.requested_by = %s
        ORDER BY qi.creation DESC
        LIMIT 10
    """, (frappe.session.user, frappe.session.user), as_dict=True)
    
    # Form configuration
    context.form_config = {
        "user": {
            "email": frappe.session.user,
            "full_name": get_fullname(frappe.session.user),
            "roles": frappe.get_roles(frappe.session.user)
        },
        "projects": user_projects,
        "existing_submissions": {
            "change_requests": change_requests,
            "permits": permits,
            "quality_inspections": quality_inspections
        },
        "api_base": frappe.utils.get_url(),
        "csrf_token": frappe.sessions.get_csrf_token(),
        "max_file_size": 10 * 1024 * 1024,  # 10MB
        "allowed_file_types": [".pdf", ".doc", ".docx", ".jpg", ".jpeg", ".png", ".gif"],
        "form_types": {
            "change_request": {
                "title": "Change Request",
                "description": "Submit requests for project changes, scope modifications, or timeline adjustments",
                "icon": "edit",
                "color": "blue"
            },
            "permit": {
                "title": "Permit Application",
                "description": "Apply for construction permits, right-of-way access, or regulatory approvals",
                "icon": "shield",
                "color": "green"
            },
            "quality_inspection": {
                "title": "Quality Inspection",
                "description": "Request quality inspections or submit inspection reports",
                "icon": "search",
                "color": "purple"
            }
        }
    }
    
    # Handle form type parameter
    form_type = frappe.form_dict.get('type')
    if form_type and form_type in context.form_config['form_types']:
        context.form_config['initial_form'] = form_type
    
    return context


