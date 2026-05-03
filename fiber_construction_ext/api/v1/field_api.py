"""
Field PWA API endpoints for mobile application
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, flt, cint, get_fullname
import json
import base64
import os
from datetime import datetime

@frappe.whitelist(allow_guest=False)
def submit_daily_report(**kwargs):
    """
    Submit daily report from field PWA
    
    Args:
        report_data (dict): Daily report data from mobile app
    
    Returns:
        dict: Response with created report ID
    """
    
    if not frappe.has_permission("Daily Report", "write"):
        frappe.throw(_("Not permitted to create daily reports"), frappe.PermissionError)
    
    try:
        # Parse report data
        report_data = kwargs.get('report_data') or kwargs
        
        # Create new daily report
        daily_report = frappe.new_doc("Daily Report")
        
        # Set basic fields
        daily_report.report_date = getdate(report_data.get('report_date', now()))
        daily_report.project = report_data.get('project')
        daily_report.project_name = report_data.get('project_name')
        daily_report.reporting_person = report_data.get('reporting_person', frappe.session.user)
        daily_report.shift = report_data.get('shift', 'Day Shift')
        
        # Work details
        daily_report.work_summary = report_data.get('work_summary', '')
        daily_report.hours_worked = flt(report_data.get('hours_worked', 8))
        daily_report.overtime_hours = flt(report_data.get('overtime_hours', 0))
        daily_report.completion_percentage = flt(report_data.get('completion_percentage', 0))
        
        # Weather and conditions
        daily_report.weather_conditions = report_data.get('weather_conditions', 'Clear')
        daily_report.issues_encountered = report_data.get('issues_encountered', '')
        daily_report.next_day_plan = report_data.get('next_day_plan', '')
        
        # Fiber installation details
        daily_report.total_fiber_installed = flt(report_data.get('total_fiber_installed', 0))
        daily_report.total_distance_covered = flt(report_data.get('total_distance_covered', 0))
        
        # Safety
        daily_report.custom_safety_checklist = cint(report_data.get('safety_checklist', 0))
        
        # Save the document
        daily_report.insert()
        
        # Add crew members if provided
        crew_members = report_data.get('crew_members', [])
        for crew_data in crew_members:
            crew_row = daily_report.append('crew_members', {})
            crew_row.crew_member = crew_data.get('crew_member')
            crew_row.crew_role = crew_data.get('crew_role')
            crew_row.hours_worked = flt(crew_data.get('hours_worked', 8))
            crew_row.performance_rating = crew_data.get('performance_rating', 'Good')
        
        # Add materials used if provided
        materials_used = report_data.get('materials_used', [])
        for material_data in materials_used:
            material_row = daily_report.append('materials_used', {})
            material_row.material_name = material_data.get('material_name')
            material_row.quantity_used = flt(material_data.get('quantity_used', 0))
            material_row.unit_of_measure = material_data.get('unit_of_measure', 'pcs')
            material_row.unit_cost = flt(material_data.get('unit_cost', 0))
            material_row.total_cost = flt(material_data.get('total_cost', 0))
        
        # Add equipment used if provided
        equipment_used = report_data.get('equipment_used', [])
        for equipment_data in equipment_used:
            equipment_row = daily_report.append('equipment_used', {})
            equipment_row.equipment_name = equipment_data.get('equipment_name')
            equipment_row.hours_used = flt(equipment_data.get('hours_used', 0))
            equipment_row.condition_status = equipment_data.get('condition_status', 'Good')
        
        # Add safety incidents if any
        safety_incidents = report_data.get('safety_incidents', [])
        for incident_data in safety_incidents:
            incident_row = daily_report.append('safety_incidents', {})
            incident_row.incident_type = incident_data.get('incident_type')
            incident_row.description = incident_data.get('description')
            incident_row.severity = incident_data.get('severity', 'Low')
            incident_row.action_taken = incident_data.get('action_taken', '')
        
        # Save with child tables
        daily_report.save()
        
        # Submit if requested
        if report_data.get('submit', False):
            daily_report.submit()
        
        frappe.db.commit()
        
        return {
            "status": "success",
            "message": "Daily report submitted successfully",
            "report_id": daily_report.name,
            "report_name": daily_report.name
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to submit daily report: {str(e)}")
        frappe.throw(_("Failed to submit daily report: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def update_task_progress(**kwargs):
    """
    Update task progress from field PWA
    
    Args:
        task_id (str): Task ID to update
        progress (float): Progress percentage (0-100)
        status (str): New task status
        notes (str): Optional progress notes
        location (dict): Optional GPS coordinates
    
    Returns:
        dict: Response with update confirmation
    """
    
    task_id = kwargs.get('task_id')
    progress = flt(kwargs.get('progress', 0))
    status = kwargs.get('status')
    notes = kwargs.get('notes', '')
    location = kwargs.get('location')
    
    if not task_id:
        frappe.throw(_("Task ID is required"))
    
    if not frappe.has_permission("Task", "write", task_id):
        frappe.throw(_("Not permitted to update this task"), frappe.PermissionError)
    
    try:
        # Get the task
        task = frappe.get_doc("Task", task_id)
        
        # Update progress and status
        task.progress = min(100, max(0, progress))
        
        if status:
            task.status = status
        
        # Update location if provided
        if location:
            task.custom_task_latitude = flt(location.get('latitude'))
            task.custom_task_longitude = flt(location.get('longitude'))
            task.custom_location_accuracy = flt(location.get('accuracy', 0))
            task.custom_location_timestamp = location.get('timestamp', now())
        
        # Add progress notes if provided
        if notes:
            task.description = (task.description or '') + f"\n\n[{now()}] Progress Update: {notes}"
        
        # Save the task
        task.save()
        frappe.db.commit()
        
        # Create task progress log
        progress_log = frappe.new_doc("Task Progress Log")
        progress_log.task = task_id
        progress_log.progress = progress
        progress_log.status = status or task.status
        progress_log.notes = notes
        progress_log.updated_by = frappe.session.user
        progress_log.timestamp = now()
        
        if location:
            progress_log.latitude = flt(location.get('latitude'))
            progress_log.longitude = flt(location.get('longitude'))
        
        progress_log.insert(ignore_permissions=True)
        
        return {
            "status": "success",
            "message": "Task progress updated successfully",
            "task_id": task_id,
            "progress": progress,
            "task_status": task.status
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to update task progress: {str(e)}")
        frappe.throw(_("Failed to update task progress: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def upload_field_photo(**kwargs):
    """
    Upload photo from field PWA
    
    Args:
        photo_data (str): Base64 encoded photo data
        filename (str): Photo filename
        doctype (str): Related document type
        docname (str): Related document name
        description (str): Photo description
        location (dict): GPS coordinates
    
    Returns:
        dict: Response with file URL
    """
    
    if not frappe.has_permission("File", "write"):
        frappe.throw(_("Not permitted to upload files"), frappe.PermissionError)
    
    try:
        photo_data = kwargs.get('photo_data')
        filename = kwargs.get('filename', f'photo_{now()}.jpg')
        doctype = kwargs.get('doctype', 'Daily Report')
        docname = kwargs.get('docname')
        description = kwargs.get('description', '')
        location = kwargs.get('location')
        
        if not photo_data:
            frappe.throw(_("Photo data is required"))
        
        # Decode base64 photo data
        try:
            if ',' in photo_data:
                photo_data = photo_data.split(',')[1]
            
            photo_bytes = base64.b64decode(photo_data)
        except Exception:
            frappe.throw(_("Invalid photo data format"))
        
        # Create file document
        file_doc = frappe.new_doc("File")
        file_doc.file_name = filename
        file_doc.is_private = 0
        file_doc.attached_to_doctype = doctype
        file_doc.attached_to_name = docname
        file_doc.content = photo_bytes
        
        # Add metadata
        if description:
            file_doc.description = description
        
        if location:
            file_doc.custom_latitude = flt(location.get('latitude'))
            file_doc.custom_longitude = flt(location.get('longitude'))
            file_doc.custom_location_timestamp = location.get('timestamp', now())
        
        file_doc.insert()
        frappe.db.commit()
        
        return {
            "status": "success",
            "message": "Photo uploaded successfully",
            "file_url": file_doc.file_url,
            "file_name": file_doc.name
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to upload photo: {str(e)}")
        frappe.throw(_("Failed to upload photo: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def get_field_assignments(**kwargs):
    """
    Get field assignments for current user
    
    Returns:
        dict: User's current task assignments
    """
    
    if not frappe.has_permission("Task", "read"):
        frappe.throw(_("Not permitted to access tasks"), frappe.PermissionError)
    
    try:
        user = frappe.session.user
        
        # Get current assignments
        assignments = frappe.db.sql("""
            SELECT 
                t.name as task_id,
                t.subject as task_name,
                t.project,
                t.status,
                t.priority,
                t.exp_start_date,
                t.exp_end_date,
                t.progress,
                t.description,
                t.custom_task_latitude as task_lat,
                t.custom_task_longitude as task_lng,
                t.custom_location_description as location_desc,
                t.custom_fiber_length_required as fiber_required,
                t.custom_fiber_length_installed as fiber_installed,
                t.custom_crew_size as crew_size,
                t.custom_equipment_required as equipment_required,
                t.modified as last_updated,
                p.project_name,
                p.custom_fiber_type as fiber_type,
                p.custom_installation_method as installation_method
            FROM `tabTask` t
            LEFT JOIN `tabProject` p ON t.project = p.name
            WHERE t.assigned_to = %s 
            AND t.status IN ('Open', 'Working')
            AND t.docstatus <= 1
            ORDER BY t.exp_start_date ASC, t.priority DESC
        """, (user,), as_dict=True)
        
        # Get recent completed tasks for reference
        recent_completed = frappe.db.sql("""
            SELECT 
                t.name as task_id,
                t.subject as task_name,
                t.project,
                t.status,
                t.progress,
                t.actual_end_date,
                p.project_name
            FROM `tabTask` t
            LEFT JOIN `tabProject` p ON t.project = p.name
            WHERE t.assigned_to = %s 
            AND t.status = 'Completed'
            AND t.docstatus <= 1
            ORDER BY t.actual_end_date DESC
            LIMIT 5
        """, (user,), as_dict=True)
        
        return {
            "status": "success",
            "data": {
                "current_assignments": assignments,
                "recent_completed": recent_completed,
                "user": {
                    "email": user,
                    "full_name": get_fullname(user)
                }
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get field assignments: {str(e)}")
        frappe.throw(_("Failed to get field assignments: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def sync_offline_data(**kwargs):
    """
    Sync offline data from field PWA
    
    Args:
        sync_data (dict): Offline data to sync
    
    Returns:
        dict: Sync results
    """
    
    try:
        sync_data = kwargs.get('sync_data', {})
        results = {
            "status": "success",
            "synced": {
                "daily_reports": 0,
                "task_updates": 0,
                "photos": 0
            },
            "failed": {
                "daily_reports": 0,
                "task_updates": 0,
                "photos": 0
            },
            "errors": []
        }
        
        # Sync daily reports
        daily_reports = sync_data.get('daily_reports', [])
        for report_data in daily_reports:
            try:
                result = submit_daily_report(report_data=report_data)
                if result.get('status') == 'success':
                    results["synced"]["daily_reports"] += 1
                else:
                    results["failed"]["daily_reports"] += 1
                    results["errors"].append(f"Daily report sync failed: {result.get('message', 'Unknown error')}")
            except Exception as e:
                results["failed"]["daily_reports"] += 1
                results["errors"].append(f"Daily report sync error: {str(e)}")
        
        # Sync task updates
        task_updates = sync_data.get('task_updates', [])
        for update_data in task_updates:
            try:
                result = update_task_progress(**update_data)
                if result.get('status') == 'success':
                    results["synced"]["task_updates"] += 1
                else:
                    results["failed"]["task_updates"] += 1
                    results["errors"].append(f"Task update sync failed: {result.get('message', 'Unknown error')}")
            except Exception as e:
                results["failed"]["task_updates"] += 1
                results["errors"].append(f"Task update sync error: {str(e)}")
        
        # Sync photos
        photos = sync_data.get('photos', [])
        for photo_data in photos:
            try:
                result = upload_field_photo(**photo_data)
                if result.get('status') == 'success':
                    results["synced"]["photos"] += 1
                else:
                    results["failed"]["photos"] += 1
                    results["errors"].append(f"Photo sync failed: {result.get('message', 'Unknown error')}")
            except Exception as e:
                results["failed"]["photos"] += 1
                results["errors"].append(f"Photo sync error: {str(e)}")
        
        return results
        
    except Exception as e:
        frappe.log_error(f"Failed to sync offline data: {str(e)}")
        return {
            "status": "error",
            "message": str(e),
            "synced": {"daily_reports": 0, "task_updates": 0, "photos": 0},
            "failed": {"daily_reports": 0, "task_updates": 0, "photos": 0},
            "errors": [str(e)]
        }

@frappe.whitelist(allow_guest=False)
def get_field_app_config():
    """
    Get configuration for field PWA
    
    Returns:
        dict: App configuration and user data
    """
    
    try:
        user = frappe.session.user
        user_doc = frappe.get_doc("User", user)
        
        # Get user's projects
        user_projects = frappe.db.sql("""
            SELECT DISTINCT 
                p.name as project_id,
                p.project_name,
                p.status,
                p.custom_fiber_type as fiber_type,
                p.custom_installation_method as installation_method
            FROM `tabProject` p
            INNER JOIN `tabTask` t ON t.project = p.name
            WHERE t.assigned_to = %s
            AND p.docstatus <= 1
            ORDER BY p.modified DESC
        """, (user,), as_dict=True)
        
        config = {
            "user": {
                "email": user,
                "full_name": get_fullname(user),
                "roles": frappe.get_roles(user),
                "image": user_doc.user_image,
                "mobile": user_doc.mobile_no,
                "department": user_doc.department
            },
            "projects": user_projects,
            "app_settings": {
                "offline_enabled": True,
                "photo_quality": 0.8,
                "max_photo_size": 5 * 1024 * 1024,  # 5MB
                "sync_interval": 5 * 60 * 1000,  # 5 minutes
                "gps_enabled": True,
                "auto_sync": True
            },
            "features": {
                "daily_reports": frappe.has_permission("Daily Report", "write"),
                "task_updates": frappe.has_permission("Task", "write"),
                "photo_upload": frappe.has_permission("File", "write"),
                "location_tracking": True
            },
            "api_endpoints": {
                "submit_report": "/api/method/fiber_construction_ext.api.v1.field_api.submit_daily_report",
                "update_task": "/api/method/fiber_construction_ext.api.v1.field_api.update_task_progress",
                "upload_photo": "/api/method/fiber_construction_ext.api.v1.field_api.upload_field_photo",
                "sync_data": "/api/method/fiber_construction_ext.api.v1.field_api.sync_offline_data"
            }
        }
        
        return {
            "status": "success",
            "config": config
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get field app config: {str(e)}")
        frappe.throw(_("Failed to get app configuration: {0}").format(str(e)))


