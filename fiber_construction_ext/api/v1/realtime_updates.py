"""
Real-time Updates API for Fiber Construction
Provides real-time project progress, daily reports, and crew assignments
"""

import frappe
from frappe import _
from frappe.utils import today, getdate, flt, cint, get_datetime, now
from datetime import datetime, timedelta
import json
import math

@frappe.whitelist(allow_guest=False)
def get_realtime_updates(**kwargs):
    """
    Get real-time updates for fiber construction projects
    
    Args:
        date_from (str): Start date filter (YYYY-MM-DD)
        date_to (str): End date filter (YYYY-MM-DD) 
        latitude (float): Center latitude for location filter
        longitude (float): Center longitude for location filter
        radius (float): Radius in kilometers for location filter
        project_ids (list): List of specific project IDs to filter
        include_progress (bool): Include project progress data
        include_reports (bool): Include daily reports data
        include_assignments (bool): Include crew assignments data
        limit (int): Maximum number of records per type
        offset (int): Offset for pagination
        
    Returns:
        dict: Real-time updates data with project progress, daily reports, crew assignments
    """
    
    # Parse and validate parameters
    filters = parse_request_parameters(kwargs)
    
    # Check permissions
    if not frappe.has_permission("Project", "read"):
        frappe.throw(_("Not permitted to access project data"), frappe.PermissionError)
    
    response_data = {
        "status": "success",
        "timestamp": now(),
        "filters_applied": filters,
        "data": {}
    }
    
    try:
        # Get project progress updates
        if filters.get("include_progress", True):
            response_data["data"]["project_progress"] = get_project_progress_updates(filters)
        
        # Get daily reports
        if filters.get("include_reports", True):
            response_data["data"]["daily_reports"] = get_daily_reports_updates(filters)
        
        # Get crew assignments
        if filters.get("include_assignments", True):
            response_data["data"]["crew_assignments"] = get_crew_assignments_updates(filters)
        
        # Add summary statistics
        response_data["data"]["summary"] = generate_summary_statistics(response_data["data"])
        
    except Exception as e:
        frappe.log_error(f"API Error in get_realtime_updates: {str(e)}")
        response_data["status"] = "error"
        response_data["message"] = str(e)
    
    return response_data

def parse_request_parameters(kwargs):
    """Parse and validate request parameters"""
    filters = {}
    
    # Date filters
    filters["date_from"] = kwargs.get("date_from", today())
    filters["date_to"] = kwargs.get("date_to", today())
    
    try:
        filters["date_from"] = getdate(filters["date_from"])
        filters["date_to"] = getdate(filters["date_to"])
    except:
        frappe.throw(_("Invalid date format. Use YYYY-MM-DD"))
    
    if filters["date_from"] > filters["date_to"]:
        frappe.throw(_("Start date cannot be after end date"))
    
    # Location filters
    if kwargs.get("latitude") and kwargs.get("longitude"):
        try:
            filters["latitude"] = flt(kwargs.get("latitude"))
            filters["longitude"] = flt(kwargs.get("longitude"))
            filters["radius"] = flt(kwargs.get("radius", 10))  # Default 10km radius
            
            # Validate coordinates
            if not (-90 <= filters["latitude"] <= 90):
                frappe.throw(_("Latitude must be between -90 and 90"))
            if not (-180 <= filters["longitude"] <= 180):
                frappe.throw(_("Longitude must be between -180 and 180"))
            if filters["radius"] <= 0:
                frappe.throw(_("Radius must be positive"))
                
        except ValueError:
            frappe.throw(_("Invalid coordinates format"))
    
    # Project filters
    if kwargs.get("project_ids"):
        project_ids = kwargs.get("project_ids")
        if isinstance(project_ids, str):
            try:
                project_ids = json.loads(project_ids)
            except:
                project_ids = [p.strip() for p in project_ids.split(",")]
        filters["project_ids"] = project_ids
    
    # Content filters
    filters["include_progress"] = cint(kwargs.get("include_progress", 1))
    filters["include_reports"] = cint(kwargs.get("include_reports", 1))
    filters["include_assignments"] = cint(kwargs.get("include_assignments", 1))
    
    # Pagination
    filters["limit"] = min(cint(kwargs.get("limit", 100)), 1000)  # Max 1000
    filters["offset"] = cint(kwargs.get("offset", 0))
    
    return filters

def get_project_progress_updates(filters):
    """Get project progress updates with location and date filtering"""
    
    # Build base query
    conditions = ["p.docstatus = 1"]
    values = []
    
    # Date filter on project modification
    conditions.append("DATE(p.modified) BETWEEN %s AND %s")
    values.extend([filters["date_from"], filters["date_to"]])
    
    # Project ID filter
    if filters.get("project_ids"):
        placeholders = ", ".join(["%s"] * len(filters["project_ids"]))
        conditions.append(f"p.name IN ({placeholders})")
        values.extend(filters["project_ids"])
    
    # Location filter
    location_condition = ""
    if filters.get("latitude") and filters.get("longitude"):
        location_condition = """
        AND (
            calculate_distance(p.custom_start_latitude, p.custom_start_longitude, %s, %s) <= %s
            OR calculate_distance(p.custom_end_latitude, p.custom_end_longitude, %s, %s) <= %s
        )
        """
        values.extend([
            filters["latitude"], filters["longitude"], filters["radius"],
            filters["latitude"], filters["longitude"], filters["radius"]
        ])
    
    query = f"""
        SELECT 
            p.name as project_id,
            p.project_name,
            p.status,
            p.percent_complete,
            p.custom_fiber_type as fiber_type,
            p.custom_fiber_route_length as route_length,
            p.custom_installation_method as installation_method,
            p.custom_start_latitude as start_lat,
            p.custom_start_longitude as start_lng,
            p.custom_end_latitude as end_lat,
            p.custom_end_longitude as end_lng,
            p.expected_end_date,
            p.modified as last_updated,
            p.total_costing_amount as budget,
            p.user as project_manager,
            (
                SELECT COUNT(*) 
                FROM `tabTask` t 
                WHERE t.project = p.name AND t.status = 'Completed'
            ) as completed_tasks,
            (
                SELECT COUNT(*) 
                FROM `tabTask` t 
                WHERE t.project = p.name
            ) as total_tasks,
            (
                SELECT SUM(COALESCE(t.custom_fiber_length_installed, 0))
                FROM `tabTask` t 
                WHERE t.project = p.name AND t.status = 'Completed'
            ) as fiber_installed_meters
        FROM `tabProject` p
        WHERE {' AND '.join(conditions)} {location_condition}
        ORDER BY p.modified DESC
        LIMIT %s OFFSET %s
    """
    
    values.extend([filters["limit"], filters["offset"]])
    
    projects = frappe.db.sql(query, values, as_dict=True)
    
    # Enhance project data
    for project in projects:
        # Calculate completion rate
        if project.total_tasks > 0:
            project["task_completion_rate"] = (project.completed_tasks / project.total_tasks) * 100
        else:
            project["task_completion_rate"] = 0
        
        # Calculate fiber installation progress
        if project.route_length:
            route_length_meters = project.route_length * 1000
            project["fiber_completion_rate"] = min(100, (project.fiber_installed_meters or 0) / route_length_meters * 100)
        else:
            project["fiber_completion_rate"] = 0
        
        # Add recent activity
        project["recent_activities"] = get_recent_project_activities(project.project_id, filters["date_from"])
        
        # Calculate distance from search center if location filter applied
        if filters.get("latitude") and filters.get("longitude"):
            if project.start_lat and project.start_lng:
                project["distance_from_center"] = calculate_distance(
                    filters["latitude"], filters["longitude"],
                    project.start_lat, project.start_lng
                )
    
    return {
        "count": len(projects),
        "projects": projects
    }

def get_daily_reports_updates(filters):
    """Get daily reports with location and date filtering"""
    
    conditions = ["dr.docstatus <= 1"]
    values = []
    
    # Date filter
    conditions.append("dr.report_date BETWEEN %s AND %s")
    values.extend([filters["date_from"], filters["date_to"]])
    
    # Project filter
    if filters.get("project_ids"):
        placeholders = ", ".join(["%s"] * len(filters["project_ids"]))
        conditions.append(f"dr.project IN ({placeholders})")
        values.extend(filters["project_ids"])
    
    # Location filter - join with project coordinates
    location_join = ""
    location_condition = ""
    if filters.get("latitude") and filters.get("longitude"):
        location_join = "LEFT JOIN `tabProject` p ON dr.project = p.name"
        location_condition = """
        AND (
            calculate_distance(p.custom_start_latitude, p.custom_start_longitude, %s, %s) <= %s
            OR calculate_distance(p.custom_end_latitude, p.custom_end_longitude, %s, %s) <= %s
        )
        """
        values.extend([
            filters["latitude"], filters["longitude"], filters["radius"],
            filters["latitude"], filters["longitude"], filters["radius"]
        ])
    
    query = f"""
        SELECT 
            dr.name as report_id,
            dr.report_date,
            dr.project,
            dr.project_name,
            dr.reporting_person,
            dr.shift,
            dr.weather_conditions,
            dr.total_fiber_installed,
            dr.total_distance_covered,
            dr.hours_worked,
            dr.overtime_hours,
            dr.completion_percentage as daily_progress,
            dr.work_summary,
            dr.issues_encountered,
            dr.next_day_plan,
            dr.modified as last_updated,
            (
                SELECT COUNT(*) 
                FROM `tabDaily Report Crew` drc 
                WHERE drc.parent = dr.name
            ) as crew_count,
            (
                SELECT COUNT(*) 
                FROM `tabSafety Incident` si 
                WHERE si.parent = dr.name
            ) as safety_incidents,
            (
                SELECT COUNT(*) 
                FROM `tabDaily Report Photo` drp 
                WHERE drp.parent = dr.name
            ) as photos_count
        FROM `tabDaily Report` dr
        {location_join}
        WHERE {' AND '.join(conditions)} {location_condition}
        ORDER BY dr.report_date DESC, dr.modified DESC
        LIMIT %s OFFSET %s
    """
    
    values.extend([filters["limit"], filters["offset"]])
    
    reports = frappe.db.sql(query, values, as_dict=True)
    
    # Enhance report data
    for report in reports:
        # Get crew details
        report["crew_members"] = get_report_crew_details(report.report_id)
        
        # Get material usage summary
        report["materials_used"] = get_report_materials_summary(report.report_id)
        
        # Get equipment usage summary
        report["equipment_used"] = get_report_equipment_summary(report.report_id)
        
        # Get safety status
        report["safety_status"] = "safe" if report.safety_incidents == 0 else "incidents_reported"
    
    return {
        "count": len(reports),
        "reports": reports
    }

def get_crew_assignments_updates(filters):
    """Get crew assignments with location and date filtering"""
    
    conditions = ["t.docstatus <= 1"]
    values = []
    
    # Date filter - tasks modified or due in date range
    conditions.append("""
        (DATE(t.modified) BETWEEN %s AND %s 
         OR t.exp_start_date BETWEEN %s AND %s 
         OR t.exp_end_date BETWEEN %s AND %s)
    """)
    values.extend([
        filters["date_from"], filters["date_to"],
        filters["date_from"], filters["date_to"],
        filters["date_from"], filters["date_to"]
    ])
    
    # Project filter
    if filters.get("project_ids"):
        placeholders = ", ".join(["%s"] * len(filters["project_ids"]))
        conditions.append(f"t.project IN ({placeholders})")
        values.extend(filters["project_ids"])
    
    # Location filter
    location_condition = ""
    if filters.get("latitude") and filters.get("longitude"):
        location_condition = """
        AND (
            calculate_distance(t.custom_task_latitude, t.custom_task_longitude, %s, %s) <= %s
            OR calculate_distance(p.custom_start_latitude, p.custom_start_longitude, %s, %s) <= %s
        )
        """
        values.extend([
            filters["latitude"], filters["longitude"], filters["radius"],
            filters["latitude"], filters["longitude"], filters["radius"]
        ])
    
    query = f"""
        SELECT 
            t.name as task_id,
            t.subject as task_name,
            t.project,
            t.status,
            t.priority,
            t.assigned_to,
            t.assigned_by,
            t.exp_start_date,
            t.exp_end_date,
            t.custom_task_latitude as task_lat,
            t.custom_task_longitude as task_lng,
            t.custom_location_description as location_desc,
            t.custom_fiber_length_installed as fiber_installed,
            t.custom_crew_size as crew_size,
            t.custom_weather_conditions as weather,
            t.custom_safety_checklist as safety_complete,
            t.progress,
            t.modified as last_updated,
            p.project_name,
            p.custom_start_latitude as project_start_lat,
            p.custom_start_longitude as project_start_lng,
            u.full_name as assigned_to_name,
            u.email as assigned_to_email
        FROM `tabTask` t
        LEFT JOIN `tabProject` p ON t.project = p.name
        LEFT JOIN `tabUser` u ON t.assigned_to = u.name
        WHERE {' AND '.join(conditions)} {location_condition}
        ORDER BY t.modified DESC
        LIMIT %s OFFSET %s
    """
    
    values.extend([filters["limit"], filters["offset"]])
    
    assignments = frappe.db.sql(query, values, as_dict=True)
    
    # Enhance assignment data
    for assignment in assignments:
        # Get current equipment assignments
        assignment["equipment_assigned"] = get_task_equipment_assignments(assignment.task_id)
        
        # Calculate days until due
        if assignment.exp_end_date:
            days_until_due = (getdate(assignment.exp_end_date) - getdate(today())).days
            assignment["days_until_due"] = days_until_due
            assignment["urgency"] = get_task_urgency(days_until_due, assignment.priority)
        
        # Get last location update
        assignment["last_location_update"] = get_last_location_update(assignment.task_id)
        
        # Calculate distance from search center
        if filters.get("latitude") and filters.get("longitude"):
            if assignment.task_lat and assignment.task_lng:
                assignment["distance_from_center"] = calculate_distance(
                    filters["latitude"], filters["longitude"],
                    assignment.task_lat, assignment.task_lng
                )
    
    return {
        "count": len(assignments),
        "assignments": assignments
    }

def get_recent_project_activities(project_id, since_date):
    """Get recent activities for a project"""
    activities = frappe.db.sql("""
        SELECT 
            'task_update' as type,
            t.subject as description,
            t.modified as timestamp,
            t.modified_by as user
        FROM `tabTask` t
        WHERE t.project = %s 
        AND DATE(t.modified) >= %s
        ORDER BY t.modified DESC
        LIMIT 5
    """, (project_id, since_date), as_dict=True)
    
    return activities

def get_report_crew_details(report_id):
    """Get crew details for a daily report"""
    return frappe.db.sql("""
        SELECT 
            drc.crew_member,
            drc.crew_role,
            drc.hours_worked,
            drc.performance_rating
        FROM `tabDaily Report Crew` drc
        WHERE drc.parent = %s
        ORDER BY drc.hours_worked DESC
    """, (report_id,), as_dict=True)

def get_report_materials_summary(report_id):
    """Get materials summary for a daily report"""
    return frappe.db.sql("""
        SELECT 
            drm.material_name,
            drm.quantity_used,
            drm.unit_of_measure,
            drm.total_cost
        FROM `tabDaily Report Material` drm
        WHERE drm.parent = %s
        ORDER BY drm.total_cost DESC
        LIMIT 10
    """, (report_id,), as_dict=True)

def get_report_equipment_summary(report_id):
    """Get equipment summary for a daily report"""
    return frappe.db.sql("""
        SELECT 
            dre.equipment_name,
            dre.hours_used,
            dre.condition_status
        FROM `tabDaily Report Equipment` dre
        WHERE dre.parent = %s
        ORDER BY dre.hours_used DESC
        LIMIT 10
    """, (report_id,), as_dict=True)

def get_task_equipment_assignments(task_id):
    """Get equipment assignments for a task"""
    return frappe.db.sql("""
        SELECT 
            te.equipment_name,
            te.equipment_id,
            te.start_time,
            te.end_time,
            te.condition_before,
            te.condition_after
        FROM `tabTask Equipment` te
        WHERE te.parent = %s
        ORDER BY te.start_time DESC
    """, (task_id,), as_dict=True)

def get_task_urgency(days_until_due, priority):
    """Calculate task urgency based on days until due and priority"""
    if days_until_due < 0:
        return "overdue"
    elif days_until_due == 0:
        return "due_today"
    elif days_until_due == 1:
        return "due_tomorrow"
    elif days_until_due <= 3 and priority == "High":
        return "urgent"
    elif days_until_due <= 7:
        return "upcoming"
    else:
        return "normal"

def get_last_location_update(task_id):
    """Get last location update for a task"""
    # This would typically come from a real-time tracking system
    # For now, return the task's stored coordinates with modification time
    return frappe.db.get_value("Task", task_id, 
        ["custom_task_latitude", "custom_task_longitude", "modified"], 
        as_dict=True)

def generate_summary_statistics(data):
    """Generate summary statistics from the response data"""
    summary = {
        "total_projects": 0,
        "total_reports": 0,
        "total_assignments": 0,
        "average_progress": 0,
        "total_fiber_installed": 0,
        "active_crew_members": 0,
        "safety_incidents": 0
    }
    
    # Project statistics
    if "project_progress" in data:
        projects = data["project_progress"]["projects"]
        summary["total_projects"] = len(projects)
        
        if projects:
            total_progress = sum(p.get("percent_complete", 0) for p in projects)
            summary["average_progress"] = total_progress / len(projects)
            
            summary["total_fiber_installed"] = sum(
                p.get("fiber_installed_meters", 0) for p in projects
            )
    
    # Report statistics
    if "daily_reports" in data:
        reports = data["daily_reports"]["reports"]
        summary["total_reports"] = len(reports)
        
        summary["safety_incidents"] = sum(
            r.get("safety_incidents", 0) for r in reports
        )
    
    # Assignment statistics
    if "crew_assignments" in data:
        assignments = data["crew_assignments"]["assignments"]
        summary["total_assignments"] = len(assignments)
        
        # Count unique crew members
        crew_members = set()
        for assignment in assignments:
            if assignment.get("assigned_to"):
                crew_members.add(assignment["assigned_to"])
        summary["active_crew_members"] = len(crew_members)
    
    return summary

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates using Haversine formula"""
    if not all([lat1, lon1, lat2, lon2]):
        return None
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Earth's radius in kilometers
    r = 6371
    
    return round(c * r, 2)

@frappe.whitelist(allow_guest=False)
def get_location_updates(**kwargs):
    """
    Get real-time location updates for active tasks and crew
    
    Args:
        latitude (float): Center latitude for search
        longitude (float): Center longitude for search  
        radius (float): Search radius in kilometers
        include_crew (bool): Include crew member locations
        include_equipment (bool): Include equipment locations
    
    Returns:
        dict: Location updates with coordinates and timestamps
    """
    
    if not frappe.has_permission("Task", "read"):
        frappe.throw(_("Not permitted to access task data"), frappe.PermissionError)
    
    try:
        latitude = flt(kwargs.get("latitude"))
        longitude = flt(kwargs.get("longitude"))
        radius = flt(kwargs.get("radius", 50))  # Default 50km
    except:
        frappe.throw(_("Invalid coordinates provided"))
    
    # Get active tasks with locations
    active_tasks = frappe.db.sql("""
        SELECT 
            t.name as task_id,
            t.subject as task_name,
            t.project,
            t.status,
            t.assigned_to,
            t.custom_task_latitude as latitude,
            t.custom_task_longitude as longitude,
            t.modified as last_update,
            p.project_name,
            u.full_name as assigned_to_name
        FROM `tabTask` t
        LEFT JOIN `tabProject` p ON t.project = p.name
        LEFT JOIN `tabUser` u ON t.assigned_to = u.name
        WHERE t.status IN ('Open', 'Working')
        AND t.custom_task_latitude IS NOT NULL
        AND t.custom_task_longitude IS NOT NULL
        AND calculate_distance(t.custom_task_latitude, t.custom_task_longitude, %s, %s) <= %s
        ORDER BY t.modified DESC
    """, (latitude, longitude, radius), as_dict=True)
    
    # Calculate distances and add to response
    for task in active_tasks:
        task["distance_km"] = calculate_distance(
            latitude, longitude,
            task.latitude, task.longitude
        )
    
    return {
        "status": "success",
        "timestamp": now(),
        "search_center": {"latitude": latitude, "longitude": longitude},
        "radius_km": radius,
        "active_tasks": active_tasks,
        "count": len(active_tasks)
    }

@frappe.whitelist(allow_guest=False) 
def update_task_location(task_id, latitude, longitude, **kwargs):
    """
    Update task location from mobile device
    
    Args:
        task_id (str): Task ID to update
        latitude (float): New latitude
        longitude (float): New longitude
        timestamp (str): Optional timestamp of location capture
        accuracy (float): Optional GPS accuracy in meters
    
    Returns:
        dict: Update confirmation
    """
    
    if not frappe.has_permission("Task", "write", task_id):
        frappe.throw(_("Not permitted to update task location"), frappe.PermissionError)
    
    try:
        lat = flt(latitude)
        lng = flt(longitude)
        
        if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
            frappe.throw(_("Invalid coordinates"))
            
    except:
        frappe.throw(_("Invalid coordinate format"))
    
    # Update task location
    frappe.db.set_value("Task", task_id, {
        "custom_task_latitude": lat,
        "custom_task_longitude": lng
    })
    
    # Log location update
    location_log = {
        "task_id": task_id,
        "latitude": lat,
        "longitude": lng,
        "timestamp": kwargs.get("timestamp", now()),
        "accuracy": flt(kwargs.get("accuracy", 0)),
        "updated_by": frappe.session.user
    }
    
    # Store in cache for real-time tracking
    frappe.cache().hset("task_locations", task_id, location_log)
    
    # Publish real-time update
    frappe.publish_realtime(
        event="task_location_updated",
        message=location_log,
        room=f"project_{frappe.get_value('Task', task_id, 'project')}"
    )
    
    return {
        "status": "success",
        "message": "Location updated successfully",
        "task_id": task_id,
        "coordinates": {"latitude": lat, "longitude": lng},
        "timestamp": now()
    }


