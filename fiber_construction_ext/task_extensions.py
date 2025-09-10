"""
Task DocType Extensions for Fiber Construction
Handles task-specific validation, equipment tracking, and progress updates
"""

import frappe
from frappe import _
from frappe.utils import now, today, flt, cint, time_diff_in_hours

def before_task_save(doc, method):
    """Handle task operations before save"""
    calculate_work_hours(doc)
    validate_coordinates(doc)
    update_equipment_usage(doc)

def validate_task(doc, method):
    """Validate fiber construction task data"""
    validate_fiber_specifications(doc)
    validate_safety_requirements(doc)
    check_equipment_availability(doc)
    validate_testing_results(doc)

def on_task_update(doc, method):
    """Handle task updates"""
    update_project_progress(doc)
    track_equipment_usage(doc)
    send_task_notifications(doc)
    update_location_tracking(doc)

def calculate_work_hours(doc):
    """Calculate actual work hours from equipment usage"""
    if not doc.equipment_required:
        return
    
    total_hours = 0
    for equipment in doc.equipment_required:
        if equipment.start_time and equipment.end_time:
            hours = time_diff_in_hours(equipment.end_time, equipment.start_time)
            equipment.hours_used = hours
            total_hours += hours
    
    # Update task actual time if not manually set
    if total_hours > 0 and not doc.actual_time:
        doc.actual_time = total_hours

def validate_coordinates(doc):
    """Validate task GPS coordinates"""
    if doc.task_latitude:
        if not (-90 <= flt(doc.task_latitude) <= 90):
            frappe.throw(_("Task Latitude must be between -90 and 90 degrees"))
    
    if doc.task_longitude:
        if not (-180 <= flt(doc.task_longitude) <= 180):
            frappe.throw(_("Task Longitude must be between -180 and 180 degrees"))
    
    # If task has coordinates but project doesn't, suggest updating project
    if doc.task_latitude and doc.task_longitude and doc.project:
        project = frappe.get_doc("Project", doc.project)
        if not project.start_latitude or not project.start_longitude:
            frappe.msgprint(
                _("Consider updating project coordinates based on this task location"),
                alert=True
            )

def validate_fiber_specifications(doc):
    """Validate fiber installation specifications"""
    if doc.fiber_length_installed and flt(doc.fiber_length_installed) < 0:
        frappe.throw(_("Fiber length installed cannot be negative"))
    
    if doc.splice_count and cint(doc.splice_count) < 0:
        frappe.throw(_("Splice count cannot be negative"))
    
    # Validate testing results format
    if doc.testing_results:
        try:
            # Try to extract dB value
            result_str = str(doc.testing_results).lower()
            if 'db' in result_str:
                db_value = float(result_str.replace('db', '').strip())
                if db_value > 1.0:  # Typical loss should be under 1dB for good splices
                    frappe.msgprint(
                        _("Warning: Testing result shows high loss ({0} dB). "
                          "Consider re-splicing if above acceptable limits.").format(db_value),
                        alert=True,
                        indicator="orange"
                    )
        except (ValueError, AttributeError):
            pass  # Non-numeric testing results are acceptable

def validate_safety_requirements(doc):
    """Validate safety requirements for task"""
    # Check if safety checklist is required for certain task types
    high_risk_keywords = ['excavation', 'trenching', 'boring', 'splice', 'test']
    task_subject_lower = (doc.subject or '').lower()
    
    is_high_risk = any(keyword in task_subject_lower for keyword in high_risk_keywords)
    
    if is_high_risk and not doc.safety_checklist:
        frappe.msgprint(
            _("Safety checklist is recommended for this type of task"),
            alert=True,
            indicator="orange"
        )
    
    # Weather-based safety warnings
    if doc.weather_conditions in ['Heavy Rain', 'Storm', 'Snow']:
        frappe.msgprint(
            _("Current weather conditions ({0}) may pose safety risks. "
              "Consider postponing outdoor work.").format(doc.weather_conditions),
            alert=True,
            indicator="red"
        )

def check_equipment_availability(doc):
    """Check if required equipment is available"""
    if not doc.equipment_required:
        return
    
    unavailable_equipment = []
    
    for equipment in doc.equipment_required:
        if equipment.equipment_id:
            # Check if equipment is already allocated to another active task
            conflicting_tasks = frappe.get_all("Task Equipment",
                filters={
                    "equipment_id": equipment.equipment_id,
                    "parent": ["!=", doc.name],
                    "parenttype": "Task"
                },
                fields=["parent"])
            
            if conflicting_tasks:
                # Check if those tasks are still active
                active_conflicts = []
                for conflict in conflicting_tasks:
                    task_status = frappe.get_value("Task", conflict.parent, "status")
                    if task_status not in ["Completed", "Cancelled"]:
                        active_conflicts.append(conflict.parent)
                
                if active_conflicts:
                    unavailable_equipment.append({
                        "equipment": equipment.equipment_name,
                        "conflicting_tasks": active_conflicts
                    })
    
    if unavailable_equipment:
        message = _("Equipment conflicts detected:")
        for item in unavailable_equipment:
            message += f"\n- {item['equipment']} is allocated to task(s): {', '.join(item['conflicting_tasks'])}"
        
        frappe.msgprint(message, alert=True, indicator="orange")

def validate_testing_results(doc):
    """Validate fiber testing results"""
    if not doc.testing_results:
        return
    
    # Parse testing results for common issues
    result_lower = str(doc.testing_results).lower()
    
    # Check for failure keywords
    failure_keywords = ['fail', 'error', 'break', 'no signal', 'high loss']
    if any(keyword in result_lower for keyword in failure_keywords):
        frappe.msgprint(
            _("Testing results indicate possible issues. Please verify and document corrective actions."),
            alert=True,
            indicator="red"
        )
    
    # Check for acceptable loss values
    try:
        if 'db' in result_lower:
            db_value = float(result_lower.split('db')[0].strip().split()[-1])
            if db_value <= 0.3:
                frappe.msgprint(
                    _("Excellent testing results: {0} dB loss").format(db_value),
                    alert=True,
                    indicator="green"
                )
            elif db_value <= 0.7:
                frappe.msgprint(
                    _("Good testing results: {0} dB loss").format(db_value),
                    alert=True,
                    indicator="blue"
                )
    except (ValueError, IndexError):
        pass

def update_equipment_usage(doc):
    """Update equipment usage tracking"""
    if not doc.equipment_required:
        return
    
    for equipment in doc.equipment_required:
        if equipment.equipment_id and equipment.hours_used:
            # Update asset maintenance records
            try:
                asset = frappe.get_doc("Asset", equipment.equipment_id)
                
                # Add usage log entry (if Asset Maintenance app is installed)
                if frappe.db.exists("DocType", "Asset Maintenance Log"):
                    maintenance_log = frappe.get_doc({
                        "doctype": "Asset Maintenance Log",
                        "asset_name": asset.name,
                        "task": doc.name,
                        "maintenance_type": "Usage",
                        "maintenance_status": "Completed", 
                        "completion_date": today(),
                        "description": f"Used for {equipment.hours_used} hours in task: {doc.subject}"
                    })
                    maintenance_log.insert(ignore_permissions=True)
                
            except frappe.DoesNotExistError:
                # Asset doesn't exist, skip
                pass

def update_project_progress(doc):
    """Update project progress based on task completion"""
    if not doc.project:
        return
    
    # Get all tasks for the project
    project_tasks = frappe.get_all("Task",
        filters={"project": doc.project},
        fields=["status", "progress", "expected_time", "actual_time"])
    
    if not project_tasks:
        return
    
    # Calculate overall progress
    total_tasks = len(project_tasks)
    completed_tasks = len([t for t in project_tasks if t.status == "Completed"])
    
    # Weight by expected time if available
    total_weighted_progress = 0
    total_weight = 0
    
    for task in project_tasks:
        weight = flt(task.expected_time) or 1
        progress = 100 if task.status == "Completed" else flt(task.progress or 0)
        
        total_weighted_progress += progress * weight
        total_weight += weight
    
    if total_weight > 0:
        overall_progress = total_weighted_progress / total_weight
    else:
        overall_progress = (completed_tasks / total_tasks) * 100
    
    # Update project progress
    frappe.db.set_value("Project", doc.project, "percent_complete", overall_progress)
    
    # Calculate total fiber installed
    total_fiber_installed = sum(flt(t.fiber_length_installed or 0) 
                               for t in frappe.get_all("Task",
                                   filters={"project": doc.project},
                                   fields=["fiber_length_installed"]))
    
    frappe.db.set_value("Project", doc.project, "custom_total_fiber_installed", total_fiber_installed)

def track_equipment_usage(doc):
    """Track equipment usage patterns"""
    if not doc.equipment_required:
        return
    
    for equipment in doc.equipment_required:
        if equipment.condition_after and equipment.condition_before:
            # Check for equipment degradation
            condition_levels = ["Excellent", "Good", "Fair", "Poor", "Damaged"]
            
            before_level = condition_levels.index(equipment.condition_before)
            after_level = condition_levels.index(equipment.condition_after)
            
            if after_level > before_level:
                frappe.msgprint(
                    _("Equipment {0} condition has degraded from {1} to {2}").format(
                        equipment.equipment_name,
                        equipment.condition_before,
                        equipment.condition_after
                    ),
                    alert=True,
                    indicator="orange"
                )
                
                # Create maintenance request if severely degraded
                if equipment.condition_after in ["Poor", "Damaged"]:
                    create_maintenance_request(equipment, doc)

def send_task_notifications(doc):
    """Send task-related notifications"""
    if doc.has_value_changed("status"):
        # Task completion notification
        if doc.status == "Completed":
            send_task_completion_notification(doc)
        
        # Task delay notification
        elif doc.status == "Working" and doc.exp_end_date and doc.exp_end_date < today():
            send_task_delay_notification(doc)

def update_location_tracking(doc):
    """Update location tracking for mobile crews"""
    if doc.task_latitude and doc.task_longitude:
        # Log location update
        location_log = {
            "task": doc.name,
            "timestamp": now(),
            "latitude": doc.task_latitude,
            "longitude": doc.task_longitude,
            "status": doc.status
        }
        
        # Store in cache for real-time tracking
        frappe.cache().hset("task_locations", doc.name, location_log)

def create_maintenance_request(equipment, task):
    """Create maintenance request for damaged equipment"""
    if frappe.db.exists("DocType", "Asset Maintenance"):
        maintenance_request = frappe.get_doc({
            "doctype": "Asset Maintenance",
            "asset_name": equipment.equipment_id,
            "maintenance_type": "Corrective Maintenance",
            "periodicity": "Manual",
            "maintenance_status": "Planned",
            "description": f"Equipment damaged during task: {task.subject}. "
                         f"Condition: {equipment.condition_after}. "
                         f"Notes: {equipment.notes or 'None'}"
        })
        maintenance_request.insert(ignore_permissions=True)
        
        frappe.msgprint(
            _("Maintenance request created for {0}").format(equipment.equipment_name),
            alert=True,
            indicator="blue"
        )

def send_task_completion_notification(doc):
    """Send notification when task is completed"""
    if doc.project:
        project = frappe.get_doc("Project", doc.project)
        
        # Notify project manager
        if project.user:
            frappe.publish_realtime(
                event="task_completed",
                message={
                    "task": doc.name,
                    "subject": doc.subject,
                    "project": doc.project,
                    "fiber_installed": doc.fiber_length_installed,
                    "testing_results": doc.testing_results
                },
                user=project.user
            )

def send_task_delay_notification(doc):
    """Send notification for delayed tasks"""
    frappe.sendmail(
        recipients=[doc.assigned_to] if doc.assigned_to else [],
        subject=f"Task Delayed: {doc.subject}",
        message=f"""
        <p>Task <strong>{doc.subject}</strong> is past its expected end date.</p>
        <p><strong>Expected End Date:</strong> {doc.exp_end_date}</p>
        <p><strong>Current Status:</strong> {doc.status}</p>
        <p>Please update the task status and provide revised completion estimate.</p>
        """,
        now=True
    )

@frappe.whitelist()
def get_task_location_history(task_name):
    """Get location history for a task"""
    return frappe.cache().hget("task_locations", task_name)

@frappe.whitelist()
def update_task_location(task_name, latitude, longitude):
    """Update task location from mobile app"""
    if not frappe.has_permission("Task", "write", task_name):
        frappe.throw(_("Not permitted to update task location"))
    
    frappe.db.set_value("Task", task_name, {
        "task_latitude": latitude,
        "task_longitude": longitude
    })
    
    # Update location cache
    location_log = {
        "task": task_name,
        "timestamp": now(),
        "latitude": latitude,
        "longitude": longitude
    }
    frappe.cache().hset("task_locations", task_name, location_log)
    
    return {"status": "success", "message": "Location updated"}

@frappe.whitelist()
def get_nearby_tasks(latitude, longitude, radius=5):
    """Get tasks within specified radius (km) of given coordinates"""
    # This would require more complex spatial queries
    # For now, return a simple implementation
    
    tasks = frappe.get_all("Task",
        filters={
            "status": ["not in", ["Completed", "Cancelled"]],
            "task_latitude": ["!=", ""],
            "task_longitude": ["!=", ""]
        },
        fields=["name", "subject", "task_latitude", "task_longitude", "status"])
    
    # Filter by distance (simple approximation)
    nearby_tasks = []
    for task in tasks:
        if task.task_latitude and task.task_longitude:
            distance = calculate_distance(
                latitude, longitude,
                task.task_latitude, task.task_longitude
            )
            if distance <= radius:
                task["distance"] = distance
                nearby_tasks.append(task)
    
    return sorted(nearby_tasks, key=lambda x: x["distance"])

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates"""
    import math
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return c * 6371  # Earth's radius in km


