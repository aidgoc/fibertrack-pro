"""
Project DocType Extensions for Fiber Construction
Handles validation, business logic, and automated workflows
"""

import frappe
from frappe import _
from frappe.utils import today, add_days, flt, cint
import math

def validate_project(doc, method):
    """Validate fiber construction project data"""
    validate_coordinates(doc)
    validate_route_specifications(doc)
    calculate_estimated_costs(doc)
    validate_permits(doc)

def on_project_update(doc, method):
    """Handle project updates"""
    update_task_locations(doc)
    check_equipment_allocation(doc)
    update_progress_notifications(doc)

def on_project_submit(doc, method):
    """Handle project submission"""
    create_default_tasks(doc)
    allocate_equipment(doc)
    send_project_start_notifications(doc)

def validate_coordinates(doc):
    """Validate GPS coordinates are within valid ranges"""
    if doc.start_latitude:
        if not (-90 <= flt(doc.start_latitude) <= 90):
            frappe.throw(_("Start Latitude must be between -90 and 90 degrees"))
    
    if doc.start_longitude:
        if not (-180 <= flt(doc.start_longitude) <= 180):
            frappe.throw(_("Start Longitude must be between -180 and 180 degrees"))
    
    if doc.end_latitude:
        if not (-90 <= flt(doc.end_latitude) <= 90):
            frappe.throw(_("End Latitude must be between -90 and 90 degrees"))
    
    if doc.end_longitude:
        if not (-180 <= flt(doc.end_longitude) <= 180):
            frappe.throw(_("End Longitude must be between -180 and 180 degrees"))
    
    # Calculate route distance if coordinates are provided
    if all([doc.start_latitude, doc.start_longitude, doc.end_latitude, doc.end_longitude]):
        calculated_distance = calculate_distance(
            doc.start_latitude, doc.start_longitude,
            doc.end_latitude, doc.end_longitude
        )
        
        # If route length is specified, check for significant variance
        if doc.fiber_route_length and abs(calculated_distance - flt(doc.fiber_route_length)) > 0.5:
            frappe.msgprint(
                _("Calculated straight-line distance ({0} km) differs significantly from specified route length ({1} km). "
                  "This is normal for routes with waypoints or curved paths.").format(
                    calculated_distance, doc.fiber_route_length
                ),
                alert=True
            )

def validate_route_specifications(doc):
    """Validate fiber route technical specifications"""
    if doc.burial_depth and flt(doc.burial_depth) < 0.6:
        frappe.msgprint(
            _("Warning: Burial depth of {0}m is below the recommended minimum of 0.6m").format(doc.burial_depth),
            alert=True
        )
    
    if doc.burial_depth and flt(doc.burial_depth) > 3.0:
        frappe.msgprint(
            _("Warning: Burial depth of {0}m is unusually deep and may increase costs significantly").format(doc.burial_depth),
            alert=True
        )
    
    # Validate fiber type and installation method compatibility
    if doc.fiber_type == "Aerial" and doc.installation_method in ["Trenching", "Directional Drilling", "Microtrenching"]:
        frappe.throw(_("Aerial fiber type is not compatible with underground installation methods"))
    
    if doc.fiber_type in ["Underground"] and doc.installation_method == "Aerial":
        frappe.throw(_("Underground fiber type is not compatible with aerial installation method"))

def calculate_estimated_costs(doc):
    """Calculate estimated project costs based on specifications"""
    if not doc.fiber_route_length:
        return
    
    # Cost per km based on installation method
    cost_rates = {
        "Trenching": 15000,
        "Directional Drilling": 25000, 
        "Aerial": 8000,
        "Duct Installation": 12000,
        "Microtrenching": 10000,
        "Boring": 20000
    }
    
    base_cost = flt(doc.fiber_route_length) * cost_rates.get(doc.installation_method, 15000)
    
    # Additional costs for armored cables
    if doc.fiber_type in ["Armored"]:
        base_cost *= 1.3
    
    # Add permit costs estimate
    permit_cost = 0
    if doc.environmental_permits:
        permit_cost += 5000
    if doc.excavation_permits:
        permit_cost += 3000
    if doc.utility_clearances:
        permit_cost += 2000
    
    total_estimated_cost = base_cost + permit_cost
    
    # Update project cost estimate if not already set
    if not doc.total_costing_amount:
        doc.total_costing_amount = total_estimated_cost
        frappe.msgprint(
            _("Estimated project cost calculated: ${0:,.2f} based on route specifications").format(total_estimated_cost),
            alert=True
        )

def validate_permits(doc):
    """Validate permit requirements and status"""
    if doc.permit_expiry_date and doc.permit_expiry_date < today():
        frappe.throw(_("Permit expiry date cannot be in the past"))
    
    # Check if permits are required but status is not set
    permits_required = any([doc.environmental_permits, doc.excavation_permits, doc.utility_clearances])
    
    if permits_required and not doc.permit_status:
        doc.permit_status = "Pending Application"
    
    # Warn if project is starting without permits
    if (doc.status in ["Open", "Working"] and 
        permits_required and 
        doc.permit_status not in ["Approved"]):
        frappe.msgprint(
            _("Warning: Project is active but required permits are not approved"),
            alert=True,
            indicator="orange"
        )

def update_task_locations(doc):
    """Update related task locations when project coordinates change"""
    if not doc.name:
        return
    
    # Get all tasks for this project
    tasks = frappe.get_all("Task", 
        filters={"project": doc.name},
        fields=["name", "task_latitude", "task_longitude"])
    
    # If tasks don't have coordinates but project does, suggest updating
    if doc.start_latitude and doc.start_longitude:
        tasks_without_coordinates = [t for t in tasks if not t.task_latitude or not t.task_longitude]
        
        if tasks_without_coordinates:
            frappe.msgprint(
                _("{0} tasks in this project don't have GPS coordinates. "
                  "Consider updating them for better tracking.").format(len(tasks_without_coordinates)),
                alert=True
            )

def check_equipment_allocation(doc):
    """Check equipment allocation status"""
    if not doc.fiber_equipment:
        return
    
    total_equipment = len(doc.fiber_equipment)
    allocated_equipment = sum(1 for eq in doc.fiber_equipment if eq.allocated)
    
    if total_equipment > 0:
        allocation_percentage = (allocated_equipment / total_equipment) * 100
        
        if allocation_percentage < 50:
            frappe.msgprint(
                _("Only {0}% of required equipment is allocated. "
                  "Consider allocating equipment before project start.").format(int(allocation_percentage)),
                alert=True,
                indicator="orange"
            )

def update_progress_notifications(doc):
    """Send progress update notifications"""
    if doc.has_value_changed("percent_complete"):
        # Check for milestone completions (25%, 50%, 75%, 100%)
        old_percent = flt(doc._doc_before_save.percent_complete if doc._doc_before_save else 0)
        new_percent = flt(doc.percent_complete)
        
        milestones = [25, 50, 75, 100]
        for milestone in milestones:
            if old_percent < milestone <= new_percent:
                send_milestone_notification(doc, milestone)

def create_default_tasks(doc):
    """Create default fiber construction tasks when project is submitted"""
    if frappe.db.exists("Task", {"project": doc.name}):
        return  # Tasks already exist
    
    default_tasks = [
        {
            "subject": "Site Survey and Route Planning",
            "description": "Conduct detailed site survey and finalize route plans",
            "priority": "High",
            "expected_time": 16  # hours
        },
        {
            "subject": "Permit Applications and Approvals", 
            "description": "Submit and obtain all required permits",
            "priority": "High",
            "expected_time": 8
        },
        {
            "subject": "Equipment Procurement and Setup",
            "description": "Procure and set up required equipment",
            "priority": "Medium", 
            "expected_time": 24
        },
        {
            "subject": "Excavation and Trenching",
            "description": "Excavate route according to specifications",
            "priority": "High",
            "expected_time": 40
        },
        {
            "subject": "Conduit Installation",
            "description": "Install conduits and protective measures", 
            "priority": "High",
            "expected_time": 32
        },
        {
            "subject": "Fiber Cable Installation",
            "description": "Pull and install fiber optic cables",
            "priority": "High",
            "expected_time": 24
        },
        {
            "subject": "Splicing and Termination",
            "description": "Splice fibers and install terminations",
            "priority": "High", 
            "expected_time": 20
        },
        {
            "subject": "Testing and Commissioning",
            "description": "Test fiber links and commission system",
            "priority": "High",
            "expected_time": 16
        },
        {
            "subject": "Documentation and As-Built",
            "description": "Complete documentation and as-built drawings",
            "priority": "Medium",
            "expected_time": 12
        }
    ]
    
    for i, task_data in enumerate(default_tasks):
        task = frappe.get_doc({
            "doctype": "Task",
            "subject": task_data["subject"],
            "description": task_data["description"],
            "project": doc.name,
            "priority": task_data["priority"],
            "expected_time": task_data["expected_time"],
            "status": "Open"
        })
        
        # Set coordinates for location-based tasks
        if i >= 3 and i <= 6:  # Excavation through installation tasks
            if doc.start_latitude and doc.start_longitude:
                task.task_latitude = doc.start_latitude
                task.task_longitude = doc.start_longitude
        
        task.insert(ignore_permissions=True)
    
    frappe.msgprint(
        _("Created {0} default fiber construction tasks").format(len(default_tasks)),
        alert=True,
        indicator="green"
    )

def allocate_equipment(doc):
    """Auto-allocate available equipment to project"""
    if not doc.fiber_equipment:
        return
    
    for equipment in doc.fiber_equipment:
        if not equipment.allocated and equipment.equipment_type:
            # Find available equipment of this type
            available_equipment = frappe.get_all("Asset",
                filters={
                    "asset_category": equipment.equipment_type,
                    "status": "Submitted",
                    "docstatus": 1
                },
                fields=["name", "asset_name"],
                limit=equipment.quantity
            )
            
            if available_equipment:
                equipment.allocated = 1
                equipment.equipment_id = available_equipment[0].name
                frappe.msgprint(
                    _("Allocated {0} to project").format(available_equipment[0].asset_name),
                    alert=True
                )

def send_project_start_notifications(doc):
    """Send notifications when project starts"""
    recipients = []
    
    # Add project manager
    if doc.user:
        recipients.append(doc.user)
    
    # Add team members
    team_members = frappe.get_all("Project User", 
        filters={"parent": doc.name},
        fields=["user"])
    recipients.extend([member.user for member in team_members])
    
    if recipients:
        frappe.sendmail(
            recipients=recipients,
            subject=f"Fiber Construction Project Started: {doc.project_name}",
            message=f"""
            <p>The fiber construction project <strong>{doc.project_name}</strong> has been started.</p>
            <h4>Project Details:</h4>
            <ul>
                <li>Route Length: {doc.fiber_route_length or 'TBD'} km</li>
                <li>Fiber Type: {doc.fiber_type or 'TBD'}</li>
                <li>Installation Method: {doc.installation_method or 'TBD'}</li>
                <li>Expected End Date: {doc.expected_end_date or 'TBD'}</li>
            </ul>
            <p>Please check your task assignments and begin work accordingly.</p>
            """,
            now=True
        )

def send_milestone_notification(doc, milestone):
    """Send notification for project milestone"""
    frappe.publish_realtime(
        event="project_milestone",
        message={
            "project": doc.name,
            "project_name": doc.project_name,
            "milestone": milestone,
            "fiber_route_length": doc.fiber_route_length,
            "fiber_type": doc.fiber_type
        },
        user=doc.user
    )

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two GPS coordinates in kilometers"""
    # Convert latitude and longitude from degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Radius of earth in kilometers
    r = 6371
    
    return round(c * r, 2)

@frappe.whitelist()
def get_fiber_cost_center(project_name):
    """Get or create cost center for fiber project"""
    cost_center = f"Fiber Construction - {project_name}"
    
    if not frappe.db.exists("Cost Center", cost_center):
        # Create cost center for this project
        company = frappe.defaults.get_user_default("Company")
        parent_cost_center = frappe.get_value("Cost Center", 
            filters={"is_group": 1, "company": company}, 
            fieldname="name")
        
        if parent_cost_center:
            cost_center_doc = frappe.get_doc({
                "doctype": "Cost Center",
                "cost_center_name": cost_center,
                "parent_cost_center": parent_cost_center,
                "company": company
            })
            cost_center_doc.insert(ignore_permissions=True)
    
    return cost_center

@frappe.whitelist()
def get_route_statistics(project_name):
    """Get route statistics for a project"""
    project = frappe.get_doc("Project", project_name)
    
    stats = {
        "total_route_length": project.fiber_route_length or 0,
        "installation_method": project.installation_method,
        "fiber_type": project.fiber_type,
        "estimated_cost": project.total_costing_amount or 0,
        "permit_status": project.permit_status
    }
    
    # Get task statistics
    tasks = frappe.get_all("Task",
        filters={"project": project_name},
        fields=["status", "fiber_length_installed", "expected_time", "actual_time"])
    
    stats.update({
        "total_tasks": len(tasks),
        "completed_tasks": len([t for t in tasks if t.status == "Completed"]),
        "fiber_installed": sum(flt(t.fiber_length_installed or 0) for t in tasks),
        "estimated_hours": sum(flt(t.expected_time or 0) for t in tasks),
        "actual_hours": sum(flt(t.actual_time or 0) for t in tasks)
    })
    
    return stats


