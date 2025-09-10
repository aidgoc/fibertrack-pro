"""
Dashboard customizations for Project and Task DocTypes
Provides fiber construction specific dashboard data and analytics
"""

import frappe
from frappe import _
from frappe.utils import flt, cint, today, add_days

def get_project_dashboard_data(data):
    """Enhance Project dashboard with fiber construction metrics"""
    
    # Get original dashboard data
    original_data = get_original_project_dashboard()
    
    # Add fiber construction specific sections
    fiber_data = {
        'fieldname': 'project',
        'non_standard_fieldnames': {
            'Task': 'project',
            'Timesheet': 'project'
        },
        'transactions': [
            {
                'label': _('Fiber Construction'),
                'items': ['Task', 'Asset', 'Stock Entry']
            },
            {
                'label': _('Progress Tracking'), 
                'items': ['Timesheet', 'Project Update']
            },
            {
                'label': _('Documentation'),
                'items': ['File', 'Communication']
            }
        ]
    }
    
    # Merge with original data
    if original_data:
        # Extend transactions
        fiber_data['transactions'].extend(original_data.get('transactions', []))
    
    return fiber_data

def get_task_dashboard_data(data):
    """Enhance Task dashboard with fiber construction metrics"""
    
    return {
        'fieldname': 'task',
        'transactions': [
            {
                'label': _('Equipment & Resources'),
                'items': ['Asset', 'Stock Entry', 'Material Request']
            },
            {
                'label': _('Time Tracking'),
                'items': ['Timesheet', 'Activity Log']
            },
            {
                'label': _('Documentation'),
                'items': ['File', 'Communication', 'Comment']
            }
        ]
    }

def get_original_project_dashboard():
    """Get original ERPNext project dashboard data"""
    try:
        from erpnext.projects.doctype.project.project import get_dashboard_data
        return get_dashboard_data()
    except ImportError:
        return None

@frappe.whitelist()
def get_project_fiber_metrics(project_name):
    """Get fiber construction specific metrics for a project"""
    
    if not frappe.has_permission("Project", "read", project_name):
        frappe.throw(_("Not permitted to access project data"))
    
    project = frappe.get_doc("Project", project_name)
    
    # Basic project info
    metrics = {
        'project_name': project.project_name,
        'fiber_type': getattr(project, 'custom_fiber_type', ''),
        'route_length': flt(getattr(project, 'custom_fiber_route_length', 0)),
        'installation_method': getattr(project, 'custom_installation_method', ''),
        'permit_status': getattr(project, 'custom_permit_status', ''),
        'progress_percentage': flt(project.percent_complete or 0)
    }
    
    # Task statistics
    task_stats = get_project_task_statistics(project_name)
    metrics.update(task_stats)
    
    # Equipment usage
    equipment_stats = get_project_equipment_statistics(project_name)
    metrics.update(equipment_stats)
    
    # Progress timeline
    progress_data = get_project_progress_timeline(project_name)
    metrics['progress_timeline'] = progress_data
    
    # Cost analysis
    cost_data = get_project_cost_analysis(project_name)
    metrics.update(cost_data)
    
    return metrics

def get_project_task_statistics(project_name):
    """Get task statistics for a project"""
    
    tasks = frappe.get_all("Task",
        filters={"project": project_name},
        fields=[
            "name", "status", "progress", "custom_fiber_length_installed",
            "expected_time", "actual_time", "custom_splice_count"
        ])
    
    if not tasks:
        return {
            'total_tasks': 0,
            'completed_tasks': 0,
            'in_progress_tasks': 0,
            'total_fiber_installed': 0,
            'total_splices': 0,
            'estimated_hours': 0,
            'actual_hours': 0
        }
    
    stats = {
        'total_tasks': len(tasks),
        'completed_tasks': len([t for t in tasks if t.status == "Completed"]),
        'in_progress_tasks': len([t for t in tasks if t.status == "Working"]),
        'total_fiber_installed': sum(flt(t.custom_fiber_length_installed or 0) for t in tasks),
        'total_splices': sum(cint(t.custom_splice_count or 0) for t in tasks),
        'estimated_hours': sum(flt(t.expected_time or 0) for t in tasks),
        'actual_hours': sum(flt(t.actual_time or 0) for t in tasks)
    }
    
    # Calculate completion rate
    stats['completion_rate'] = (stats['completed_tasks'] / stats['total_tasks']) * 100 if stats['total_tasks'] > 0 else 0
    
    # Calculate efficiency (actual vs estimated hours)
    if stats['estimated_hours'] > 0:
        stats['time_efficiency'] = (stats['estimated_hours'] / stats['actual_hours']) * 100 if stats['actual_hours'] > 0 else 100
    else:
        stats['time_efficiency'] = 100
    
    return stats

def get_project_equipment_statistics(project_name):
    """Get equipment usage statistics for a project"""
    
    equipment_usage = frappe.db.sql("""
        SELECT 
            te.equipment_name,
            COUNT(*) as usage_count,
            SUM(te.hours_used) as total_hours,
            AVG(te.hours_used) as avg_hours_per_use,
            te.equipment_id
        FROM `tabTask Equipment` te
        JOIN `tabTask` t ON te.parent = t.name
        WHERE t.project = %s
        AND te.hours_used > 0
        GROUP BY te.equipment_name, te.equipment_id
        ORDER BY total_hours DESC
    """, (project_name,), as_dict=True)
    
    # Equipment condition tracking
    condition_data = frappe.db.sql("""
        SELECT 
            te.condition_after,
            COUNT(*) as count
        FROM `tabTask Equipment` te
        JOIN `tabTask` t ON te.parent = t.name
        WHERE t.project = %s
        AND te.condition_after IS NOT NULL
        GROUP BY te.condition_after
    """, (project_name,), as_dict=True)
    
    return {
        'equipment_usage': equipment_usage,
        'equipment_condition_summary': condition_data,
        'total_equipment_hours': sum(flt(eq.total_hours or 0) for eq in equipment_usage),
        'unique_equipment_used': len(equipment_usage)
    }

def get_project_progress_timeline(project_name):
    """Get project progress timeline data"""
    
    # Get task completion dates
    completed_tasks = frappe.db.sql("""
        SELECT 
            DATE(modified) as completion_date,
            COUNT(*) as tasks_completed,
            SUM(custom_fiber_length_installed) as fiber_installed
        FROM `tabTask`
        WHERE project = %s
        AND status = 'Completed'
        GROUP BY DATE(modified)
        ORDER BY completion_date
    """, (project_name,), as_dict=True)
    
    # Calculate cumulative progress
    cumulative_tasks = 0
    cumulative_fiber = 0
    
    for entry in completed_tasks:
        cumulative_tasks += entry.tasks_completed
        cumulative_fiber += flt(entry.fiber_installed or 0)
        entry['cumulative_tasks'] = cumulative_tasks
        entry['cumulative_fiber'] = cumulative_fiber
    
    return completed_tasks

def get_project_cost_analysis(project_name):
    """Get project cost analysis"""
    
    project = frappe.get_doc("Project", project_name)
    
    # Get actual costs from timesheets and expenses
    actual_costs = frappe.db.sql("""
        SELECT 
            COALESCE(SUM(ts.total_billable_amount), 0) as timesheet_costs
        FROM `tabTimesheet` ts
        WHERE ts.project = %s
        AND ts.docstatus = 1
    """, (project_name,), as_dict=True)[0]
    
    # Get material costs (if Stock Entry is linked to project)
    material_costs = frappe.db.sql("""
        SELECT 
            COALESCE(SUM(se.total_outgoing_value), 0) as material_costs
        FROM `tabStock Entry` se
        WHERE se.project = %s
        AND se.docstatus = 1
    """, (project_name,), as_dict=True)[0]
    
    estimated_cost = flt(project.total_costing_amount or 0)
    actual_labor_cost = flt(actual_costs.timesheet_costs or 0)
    actual_material_cost = flt(material_costs.material_costs or 0)
    total_actual_cost = actual_labor_cost + actual_material_cost
    
    cost_variance = estimated_cost - total_actual_cost if estimated_cost > 0 else 0
    cost_variance_percentage = (cost_variance / estimated_cost) * 100 if estimated_cost > 0 else 0
    
    return {
        'estimated_cost': estimated_cost,
        'actual_labor_cost': actual_labor_cost,
        'actual_material_cost': actual_material_cost,
        'total_actual_cost': total_actual_cost,
        'cost_variance': cost_variance,
        'cost_variance_percentage': cost_variance_percentage,
        'budget_utilization': (total_actual_cost / estimated_cost) * 100 if estimated_cost > 0 else 0
    }

@frappe.whitelist()
def get_task_fiber_metrics(task_name):
    """Get fiber construction specific metrics for a task"""
    
    if not frappe.has_permission("Task", "read", task_name):
        frappe.throw(_("Not permitted to access task data"))
    
    task = frappe.get_doc("Task", task_name)
    
    metrics = {
        'task_name': task.subject,
        'status': task.status,
        'progress': flt(task.progress or 0),
        'fiber_installed': flt(getattr(task, 'custom_fiber_length_installed', 0)),
        'splice_count': cint(getattr(task, 'custom_splice_count', 0)),
        'testing_results': getattr(task, 'custom_testing_results', ''),
        'safety_checklist': getattr(task, 'custom_safety_checklist', 0),
        'weather_conditions': getattr(task, 'custom_weather_conditions', ''),
        'crew_size': cint(getattr(task, 'custom_crew_size', 0))
    }
    
    # Equipment usage for this task
    if hasattr(task, 'custom_equipment_required') and task.custom_equipment_required:
        equipment_data = []
        total_equipment_hours = 0
        
        for equipment in task.custom_equipment_required:
            equipment_info = {
                'name': equipment.equipment_name,
                'hours_used': flt(equipment.hours_used or 0),
                'condition_before': equipment.condition_before,
                'condition_after': equipment.condition_after,
                'maintenance_required': equipment.maintenance_required
            }
            equipment_data.append(equipment_info)
            total_equipment_hours += equipment_info['hours_used']
        
        metrics['equipment_usage'] = equipment_data
        metrics['total_equipment_hours'] = total_equipment_hours
    
    # Photo documentation count
    if hasattr(task, 'custom_installation_photos') and task.custom_installation_photos:
        metrics['photo_count'] = len(task.custom_installation_photos)
        metrics['photos_by_category'] = {}
        
        for photo in task.custom_installation_photos:
            category = photo.photo_category or 'Other'
            metrics['photos_by_category'][category] = metrics['photos_by_category'].get(category, 0) + 1
    else:
        metrics['photo_count'] = 0
        metrics['photos_by_category'] = {}
    
    return metrics

@frappe.whitelist()
def get_fiber_construction_summary():
    """Get overall fiber construction summary across all projects"""
    
    # Get all active fiber construction projects
    projects = frappe.get_all("Project",
        filters={
            "status": ["in", ["Open", "Working"]],
            "custom_fiber_type": ["!=", ""]
        },
        fields=["name", "project_name", "percent_complete", "custom_fiber_route_length", "total_costing_amount"])
    
    if not projects:
        return {
            'active_projects': 0,
            'total_route_length': 0,
            'average_progress': 0,
            'total_budget': 0
        }
    
    summary = {
        'active_projects': len(projects),
        'total_route_length': sum(flt(p.custom_fiber_route_length or 0) for p in projects),
        'average_progress': sum(flt(p.percent_complete or 0) for p in projects) / len(projects),
        'total_budget': sum(flt(p.total_costing_amount or 0) for p in projects)
    }
    
    # Get equipment utilization across all projects
    equipment_utilization = frappe.db.sql("""
        SELECT 
            COUNT(DISTINCT te.equipment_id) as unique_equipment,
            SUM(te.hours_used) as total_hours
        FROM `tabTask Equipment` te
        JOIN `tabTask` t ON te.parent = t.name
        JOIN `tabProject` p ON t.project = p.name
        WHERE p.status IN ('Open', 'Working')
        AND p.custom_fiber_type != ''
        AND te.hours_used > 0
    """, as_dict=True)[0]
    
    summary.update({
        'equipment_in_use': cint(equipment_utilization.unique_equipment or 0),
        'total_equipment_hours': flt(equipment_utilization.total_hours or 0)
    })
    
    # Safety statistics
    safety_stats = frappe.db.sql("""
        SELECT 
            COUNT(*) as total_tasks_with_safety_check,
            COUNT(CASE WHEN custom_safety_checklist = 1 THEN 1 END) as completed_safety_checks
        FROM `tabTask` t
        JOIN `tabProject` p ON t.project = p.name
        WHERE p.status IN ('Open', 'Working')
        AND p.custom_fiber_type != ''
    """, as_dict=True)[0]
    
    if safety_stats.total_tasks_with_safety_check > 0:
        summary['safety_compliance_rate'] = (safety_stats.completed_safety_checks / safety_stats.total_tasks_with_safety_check) * 100
    else:
        summary['safety_compliance_rate'] = 100
    
    return summary


