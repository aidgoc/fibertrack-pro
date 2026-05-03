"""
Role-based Permission System for Workflow Automation
Defines dynamic permissions based on user roles and document states
"""

import frappe
from frappe import _

def get_permit_query_conditions(user):
    """
    Filter permits based on user role and permissions
    """
    
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # System Manager and Fiber Manager see all permits
    if "System Manager" in user_roles or "Fiber Manager" in user_roles:
        return ""
    
    # Permit Managers see all permits in their domain
    if "Permit Manager" in user_roles:
        return ""
    
    # Permit Reviewers see permits assigned for review
    if "Permit Reviewer" in user_roles:
        return """(
            `tabPermit`.`approval_status` IN ('Under Review', 'Pending Review') 
            OR `tabPermit`.`requested_by` = '{user}'
        )""".format(user=user)
    
    # Environmental Specialists see environmental permits
    if "Environmental Specialist" in user_roles:
        return """(
            `tabPermit`.`permit_type` IN ('Environmental', 'Environmental Impact', 'Wetlands')
            OR `tabPermit`.`requested_by` = '{user}'
        )""".format(user=user)
    
    # Project Managers see their project permits
    if "Project Manager" in user_roles:
        project_filter = get_user_projects_filter(user)
        return """(
            `tabPermit`.`project` IN ({projects})
            OR `tabPermit`.`requested_by` = '{user}'
        )""".format(projects=project_filter, user=user)
    
    # Permit Requestors see only their own permits
    if "Permit Requestor" in user_roles:
        return "`tabPermit`.`requested_by` = '{user}'".format(user=user)
    
    # Default: see only own permits
    return "`tabPermit`.`requested_by` = '{user}'".format(user=user)

def get_quality_inspection_query_conditions(user):
    """
    Filter quality inspections based on user role and permissions
    """
    
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # System Manager, Fiber Manager, and Quality Manager see all inspections
    if any(role in user_roles for role in ["System Manager", "Fiber Manager", "Quality Manager"]):
        return ""
    
    # Quality Inspectors see inspections they're assigned to or requested
    if "Quality Inspector" in user_roles:
        return """(
            `tabQuality Inspection`.`inspector` = '{user}'
            OR `tabQuality Inspection`.`requested_by` = '{user}'
        )""".format(user=user)
    
    # Project Managers see inspections for their projects
    if "Project Manager" in user_roles:
        project_filter = get_user_projects_filter(user)
        return """(
            `tabQuality Inspection`.`project` IN ({projects})
            OR `tabQuality Inspection`.`requested_by` = '{user}'
        )""".format(projects=project_filter, user=user)
    
    # Fiber Technicians see inspections related to their work
    if "Fiber Technician" in user_roles:
        return """(
            `tabQuality Inspection`.`requested_by` = '{user}'
            OR `tabQuality Inspection`.`inspector` = '{user}'
        )""".format(user=user)
    
    # Default: see only own inspections
    return "`tabQuality Inspection`.`requested_by` = '{user}'".format(user=user)

def get_fiber_route_query_conditions(user):
    """
    Filter fiber routes based on user role and permissions
    """
    
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # System Manager and Fiber Manager see all routes
    if "System Manager" in user_roles or "Fiber Manager" in user_roles:
        return ""
    
    # Project Managers see routes for their projects
    if "Project Manager" in user_roles:
        project_filter = get_user_projects_filter(user)
        return "`tabFiber Route`.`project` IN ({projects})".format(projects=project_filter)
    
    # Fiber Technicians see routes they're working on
    if "Fiber Technician" in user_roles:
        project_filter = get_user_projects_filter(user)
        return "`tabFiber Route`.`project` IN ({projects})".format(projects=project_filter)
    
    # Quality roles see routes for inspection purposes
    if any(role in user_roles for role in ["Quality Inspector", "Quality Manager"]):
        return ""  # Can see all routes for quality purposes
    
    # Default: no access
    return "1=0"

def has_permit_permission(doc, user, permission_type):
    """
    Check if user has specific permission on permit document
    """
    
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # System Manager has all permissions
    if "System Manager" in user_roles:
        return True
    
    # Fiber Manager has all permissions
    if "Fiber Manager" in user_roles:
        return True
    
    # Document owner has read/write permissions
    if doc.owner == user or doc.requested_by == user:
        return permission_type in ["read", "write", "create"]
    
    # Role-based permissions
    if permission_type == "read":
        return check_permit_read_permission(doc, user, user_roles)
    elif permission_type == "write":
        return check_permit_write_permission(doc, user, user_roles)
    elif permission_type == "submit":
        return check_permit_submit_permission(doc, user, user_roles)
    elif permission_type == "cancel":
        return check_permit_cancel_permission(doc, user, user_roles)
    elif permission_type == "delete":
        return check_permit_delete_permission(doc, user, user_roles)
    
    return False

def has_quality_inspection_permission(doc, user, permission_type):
    """
    Check if user has specific permission on quality inspection document
    """
    
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # System Manager has all permissions
    if "System Manager" in user_roles:
        return True
    
    # Quality Manager has all permissions
    if "Quality Manager" in user_roles:
        return True
    
    # Fiber Manager has all permissions
    if "Fiber Manager" in user_roles:
        return True
    
    # Document stakeholders have specific permissions
    if doc.inspector == user or doc.requested_by == user or doc.owner == user:
        return permission_type in ["read", "write", "submit"]
    
    # Role-based permissions
    if permission_type == "read":
        return check_quality_read_permission(doc, user, user_roles)
    elif permission_type == "write":
        return check_quality_write_permission(doc, user, user_roles)
    elif permission_type == "submit":
        return check_quality_submit_permission(doc, user, user_roles)
    
    return False

def check_permit_read_permission(doc, user, user_roles):
    """Check read permission for permits"""
    
    # Permit roles can read relevant permits
    if "Permit Manager" in user_roles or "Permit Reviewer" in user_roles:
        return True
    
    # Environmental Specialist can read environmental permits
    if "Environmental Specialist" in user_roles:
        environmental_types = ["Environmental", "Environmental Impact", "Wetlands"]
        return doc.permit_type in environmental_types
    
    # Project Manager can read project permits
    if "Project Manager" in user_roles:
        user_projects = get_user_projects(user)
        return doc.project in user_projects
    
    return False

def check_permit_write_permission(doc, user, user_roles):
    """Check write permission for permits"""
    
    # State-based write permissions
    permit_state = getattr(doc, 'workflow_state', doc.approval_status)
    
    # Draft state: Owner and Permit Requestors can edit
    if permit_state in ['Draft']:
        return "Permit Requestor" in user_roles and doc.requested_by == user
    
    # Under Review: Permit Reviewers can edit
    if permit_state in ['Under Review', 'Submitted']:
        return "Permit Reviewer" in user_roles or "Permit Manager" in user_roles
    
    # Additional Info Required: Original requestor can edit
    if permit_state in ['Additional Info Required']:
        return doc.requested_by == user
    
    # Manager Approval: Permit Managers can edit
    if permit_state in ['Manager Approval']:
        return "Permit Manager" in user_roles
    
    # Permit Managers can always edit (except final states)
    if "Permit Manager" in user_roles:
        return permit_state not in ['Approved', 'Rejected']
    
    return False

def check_permit_submit_permission(doc, user, user_roles):
    """Check submit permission for permits"""
    
    permit_state = getattr(doc, 'workflow_state', doc.approval_status)
    
    # Draft to Submitted: Permit Requestors
    if permit_state == 'Draft':
        return "Permit Requestor" in user_roles and doc.requested_by == user
    
    # Review process: Permit Reviewers and Managers
    if permit_state in ['Under Review', 'Manager Approval']:
        return any(role in user_roles for role in ["Permit Reviewer", "Permit Manager"])
    
    return False

def check_permit_cancel_permission(doc, user, user_roles):
    """Check cancel permission for permits"""
    
    # Only managers can cancel permits
    if "Permit Manager" in user_roles or "System Manager" in user_roles:
        return True
    
    # Document owner can cancel in draft state
    if doc.requested_by == user and doc.approval_status == 'Draft':
        return True
    
    return False

def check_permit_delete_permission(doc, user, user_roles):
    """Check delete permission for permits"""
    
    # Only System Managers and Permit Managers can delete
    return any(role in user_roles for role in ["System Manager", "Permit Manager"])

def check_quality_read_permission(doc, user, user_roles):
    """Check read permission for quality inspections"""
    
    # Quality roles can read all inspections
    if any(role in user_roles for role in ["Quality Inspector", "Quality Manager"]):
        return True
    
    # Project Manager can read project inspections
    if "Project Manager" in user_roles:
        user_projects = get_user_projects(user)
        return doc.project in user_projects
    
    # Fiber Technician can read related inspections
    if "Fiber Technician" in user_roles:
        return doc.project in get_user_projects(user)
    
    return False

def check_quality_write_permission(doc, user, user_roles):
    """Check write permission for quality inspections"""
    
    inspection_state = getattr(doc, 'workflow_state', doc.inspection_status)
    
    # Draft state: Quality Inspector who created it
    if inspection_state in ['Draft']:
        return "Quality Inspector" in user_roles and doc.requested_by == user
    
    # Assigned inspector can edit during inspection process
    if inspection_state in ['Requested', 'Scheduled', 'In Progress']:
        return ("Quality Inspector" in user_roles and 
                (doc.inspector == user or doc.requested_by == user))
    
    # Completed inspections: Only Quality Manager can edit
    if inspection_state in ['Completed', 'Passed', 'Failed']:
        return "Quality Manager" in user_roles
    
    return False

def check_quality_submit_permission(doc, user, user_roles):
    """Check submit permission for quality inspections"""
    
    inspection_state = getattr(doc, 'workflow_state', doc.inspection_status)
    
    # Quality Inspector can submit their inspections
    if "Quality Inspector" in user_roles:
        return doc.inspector == user or doc.requested_by == user
    
    # Quality Manager can submit any inspection
    if "Quality Manager" in user_roles:
        return True
    
    return False

def get_user_projects(user):
    """Get list of projects user has access to"""
    
    try:
        user_roles = frappe.get_roles(user)
        
        # System managers see all projects
        if "System Manager" in user_roles or "Fiber Manager" in user_roles:
            projects = frappe.get_all("Project", pluck="name")
            return projects
        
        # Project managers see assigned projects
        if "Project Manager" in user_roles:
            projects = frappe.get_all("Project", 
                                    filters={"project_manager": user},
                                    pluck="name")
            return projects
        
        # Get projects from task assignments
        task_projects = frappe.get_all("Task", 
                                     filters={"assigned_to": ["like", f"%{user}%"]},
                                     pluck="project")
        
        # Get projects from team member assignments
        team_projects = frappe.db.sql("""
            SELECT DISTINCT project 
            FROM `tabProject Team` 
            WHERE user = %s
        """, (user,), pluck=True)
        
        # Combine all project sources
        all_projects = list(set((task_projects or []) + (team_projects or [])))
        return [p for p in all_projects if p]  # Filter out None values
        
    except Exception as e:
        frappe.log_error(f"Failed to get user projects: {str(e)}")
        return []

def get_user_projects_filter(user):
    """Get SQL filter for user projects"""
    
    projects = get_user_projects(user)
    if not projects:
        return "''"
    
    # Return quoted project names for SQL IN clause
    quoted_projects = [f"'{project}'" for project in projects]
    return ", ".join(quoted_projects)

def validate_workflow_transition(doc, workflow_name, current_state, next_state, user):
    """
    Validate if user can perform workflow transition
    """
    
    try:
        user_roles = frappe.get_roles(user)
        
        # Get workflow definition
        workflow = frappe.get_doc("Workflow", workflow_name)
        
        # Find the transition
        transition = None
        for t in workflow.transitions:
            if t.state == current_state and t.next_state == next_state:
                transition = t
                break
        
        if not transition:
            return False, "Invalid workflow transition"
        
        # Check if user has required role
        if transition.allowed not in user_roles:
            return False, f"Role '{transition.allowed}' required for this action"
        
        # Check self-approval rules
        if not transition.allow_self_approval and doc.owner == user:
            return False, "Self-approval not allowed for this transition"
        
        # Evaluate transition condition if specified
        if transition.condition:
            try:
                # Create evaluation context
                context = {
                    'doc': doc,
                    'frappe': frappe,
                    'user': user,
                    'getdate': frappe.utils.getdate,
                    'today': frappe.utils.today
                }
                
                # Evaluate condition
                result = eval(transition.condition, {"__builtins__": {}}, context)
                if not result:
                    return False, "Transition condition not met"
                    
            except Exception as e:
                frappe.log_error(f"Workflow condition evaluation failed: {str(e)}")
                return False, "Failed to evaluate transition condition"
        
        return True, "Transition allowed"
        
    except Exception as e:
        frappe.log_error(f"Workflow transition validation failed: {str(e)}")
        return False, "Workflow validation error"

def get_allowed_workflow_actions(doc, workflow_name, user):
    """
    Get list of workflow actions user can perform on document
    """
    
    try:
        user_roles = frappe.get_roles(user)
        current_state = getattr(doc, 'workflow_state', None)
        
        if not current_state:
            return []
        
        # Get workflow definition
        workflow = frappe.get_doc("Workflow", workflow_name)
        
        allowed_actions = []
        
        # Check each transition from current state
        for transition in workflow.transitions:
            if transition.state == current_state:
                # Check role permission
                if transition.allowed in user_roles:
                    # Check self-approval rules
                    if transition.allow_self_approval or doc.owner != user:
                        # Check transition condition
                        if not transition.condition or evaluate_transition_condition(doc, transition.condition, user):
                            allowed_actions.append({
                                'action': transition.action,
                                'next_state': transition.next_state,
                                'allowed_role': transition.allowed
                            })
        
        return allowed_actions
        
    except Exception as e:
        frappe.log_error(f"Failed to get workflow actions: {str(e)}")
        return []

def evaluate_transition_condition(doc, condition, user):
    """
    Safely evaluate workflow transition condition
    """
    
    try:
        # Create safe evaluation context
        context = {
            'doc': doc,
            'frappe': frappe,
            'user': user,
            'getdate': frappe.utils.getdate,
            'today': frappe.utils.today,
            'flt': frappe.utils.flt,
            'cint': frappe.utils.cint,
            'get_fullname': frappe.utils.get_fullname
        }
        
        # Evaluate condition with restricted builtins
        result = eval(condition, {"__builtins__": {}}, context)
        return bool(result)
        
    except Exception as e:
        frappe.log_error(f"Condition evaluation failed: {condition} - {str(e)}")
        return False

def check_document_access(doctype, doc_name, user, permission_type):
    """
    Generic function to check document access based on permissions
    """
    
    try:
        # Check standard Frappe permissions first
        if frappe.has_permission(doctype, permission_type, doc_name, user):
            return True
        
        # Check custom permission logic
        doc = frappe.get_doc(doctype, doc_name)
        
        if doctype == "Permit":
            return has_permit_permission(doc, user, permission_type)
        elif doctype == "Quality Inspection":
            return has_quality_inspection_permission(doc, user, permission_type)
        else:
            return False
            
    except Exception as e:
        frappe.log_error(f"Document access check failed: {str(e)}")
        return False

def get_role_based_filters(doctype, user):
    """
    Get role-based filters for document queries
    """
    
    filters = {}
    user_roles = frappe.get_roles(user)
    
    try:
        if doctype == "Permit":
            if "Permit Requestor" in user_roles and "Permit Reviewer" not in user_roles:
                filters["requested_by"] = user
            elif "Environmental Specialist" in user_roles:
                filters["permit_type"] = ["in", ["Environmental", "Environmental Impact", "Wetlands"]]
        
        elif doctype == "Quality Inspection":
            if "Quality Inspector" in user_roles and "Quality Manager" not in user_roles:
                filters["inspector"] = user
        
        elif doctype == "Project":
            if "Project Manager" in user_roles and "Fiber Manager" not in user_roles:
                filters["project_manager"] = user
        
        return filters
        
    except Exception as e:
        frappe.log_error(f"Role-based filter generation failed: {str(e)}")
        return {}

# Permission validation hooks for workflow states
def validate_permit_state_change(doc, method=None):
    """Validate permit workflow state changes"""
    
    if not hasattr(doc, '_workflow_state_changed'):
        return
    
    old_state = doc._doc_before_save.workflow_state if doc._doc_before_save else None
    new_state = doc.workflow_state
    user = frappe.session.user
    
    if old_state != new_state:
        is_valid, message = validate_workflow_transition(doc, "Permit Approval Workflow", old_state, new_state, user)
        if not is_valid:
            frappe.throw(f"Workflow transition not allowed: {message}")

def validate_quality_state_change(doc, method=None):
    """Validate quality inspection workflow state changes"""
    
    if not hasattr(doc, '_workflow_state_changed'):
        return
    
    old_state = doc._doc_before_save.workflow_state if doc._doc_before_save else None
    new_state = doc.workflow_state
    user = frappe.session.user
    
    if old_state != new_state:
        is_valid, message = validate_workflow_transition(doc, "Quality Control Workflow", old_state, new_state, user)
        if not is_valid:
            frappe.throw(f"Workflow transition not allowed: {message}")


