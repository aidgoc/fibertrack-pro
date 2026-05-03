"""
Dashboard page controller for Fiber Construction
"""

import frappe

def get_context(context):
    """Set up dashboard page context"""
    
    # Check permissions
    if not frappe.has_permission("Project", "read"):
        frappe.throw("Not permitted to access dashboard", frappe.PermissionError)
    
    context.title = "Fiber Construction Dashboard"
    context.no_cache = 1
    
    # Add any server-side data needed for initial load
    context.initial_data = {
        "user": frappe.session.user,
        "user_roles": frappe.get_roles(),
        "api_base": frappe.utils.get_url()
    }
    
    return context


