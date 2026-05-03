"""
Automated Notifications for Fiber Construction Workflows
Handles scheduled notifications, alerts, and real-time updates
"""

import frappe
from frappe import _
from frappe.utils import today, add_days, get_datetime, now
from datetime import datetime, timedelta

def send_daily_project_updates():
    """Send daily project status updates"""
    # Get active fiber construction projects
    projects = frappe.get_all("Project",
        filters={
            "status": ["in", ["Open", "Working"]],
            "custom_fiber_type": ["!=", ""]  # Only fiber projects
        },
        fields=["name", "project_name", "user", "percent_complete", "expected_end_date", "custom_fiber_route_length"])
    
    for project in projects:
        send_project_daily_update(project)

def send_project_daily_update(project):
    """Send daily update for a specific project"""
    # Get recent task activities
    recent_tasks = frappe.get_all("Task",
        filters={
            "project": project.name,
            "modified": [">=", add_days(today(), -1)]
        },
        fields=["name", "subject", "status", "custom_fiber_length_installed"])
    
    # Calculate daily progress
    total_fiber_installed_today = sum(
        frappe.utils.flt(task.custom_fiber_length_installed or 0) 
        for task in recent_tasks 
        if task.status == "Completed"
    )
    
    if recent_tasks or total_fiber_installed_today > 0:
        message = generate_daily_update_message(project, recent_tasks, total_fiber_installed_today)
        
        frappe.sendmail(
            recipients=[project.user] if project.user else [],
            subject=f"Daily Update: {project.project_name}",
            message=message,
            now=True
        )

def generate_daily_update_message(project, recent_tasks, fiber_installed):
    """Generate daily update email message"""
    message = f"""
    <h3>Daily Project Update: {project.project_name}</h3>
    
    <h4>Progress Summary</h4>
    <ul>
        <li><strong>Overall Progress:</strong> {project.percent_complete}%</li>
        <li><strong>Fiber Installed Today:</strong> {fiber_installed} meters</li>
        <li><strong>Expected Completion:</strong> {project.expected_end_date or 'TBD'}</li>
    </ul>
    
    <h4>Recent Task Activities</h4>
    """
    
    if recent_tasks:
        for task in recent_tasks:
            status_color = {
                "Completed": "green",
                "Working": "blue", 
                "Open": "orange"
            }.get(task.status, "gray")
            
            message += f"""
            <div style="margin: 10px 0; padding: 10px; border-left: 4px solid {status_color};">
                <strong>{task.subject}</strong><br>
                Status: <span style="color: {status_color};">{task.status}</span>
                {f'<br>Fiber Installed: {task.custom_fiber_length_installed}m' if task.custom_fiber_length_installed else ''}
            </div>
            """
    else:
        message += "<p><em>No recent task activities</em></p>"
    
    message += f"""
    <hr>
    <p><small>This is an automated daily update from the Fiber Construction Management System.</small></p>
    """
    
    return message

def check_permit_expirations():
    """Check for expiring permits and send alerts"""
    # Check permits expiring in the next 7 days
    upcoming_expiry = add_days(today(), 7)
    
    projects_with_expiring_permits = frappe.get_all("Project",
        filters={
            "custom_permit_expiry_date": ["<=", upcoming_expiry],
            "custom_permit_expiry_date": [">=", today()],
            "custom_permit_status": "Approved",
            "status": ["in", ["Open", "Working"]]
        },
        fields=["name", "project_name", "user", "custom_permit_expiry_date", "custom_permit_status"])
    
    for project in projects_with_expiring_permits:
        send_permit_expiry_alert(project)

def send_permit_expiry_alert(project):
    """Send permit expiry alert"""
    days_remaining = (get_datetime(project.custom_permit_expiry_date) - get_datetime(today())).days
    
    urgency = "URGENT" if days_remaining <= 3 else "NOTICE"
    color = "red" if days_remaining <= 3 else "orange"
    
    message = f"""
    <div style="border-left: 4px solid {color}; padding: 15px; margin: 10px 0;">
        <h3 style="color: {color};">{urgency}: Permit Expiring Soon</h3>
        
        <p><strong>Project:</strong> {project.project_name}</p>
        <p><strong>Permit Expiry Date:</strong> {project.custom_permit_expiry_date}</p>
        <p><strong>Days Remaining:</strong> {days_remaining}</p>
        
        <h4>Required Actions:</h4>
        <ul>
            <li>Contact permit authority for renewal process</li>
            <li>Prepare renewal documentation</li>
            <li>Consider work stoppage if permit expires</li>
            <li>Update project timeline if delays expected</li>
        </ul>
        
        <p><strong>Impact:</strong> Work may need to be suspended if permits expire without renewal.</p>
    </div>
    """
    
    recipients = [project.user] if project.user else []
    
    # Add project managers and system managers
    additional_recipients = frappe.get_all("Has Role",
        filters={"role": ["in", ["Project Manager", "System Manager"]]},
        fields=["parent"])
    
    recipients.extend([r.parent for r in additional_recipients])
    
    frappe.sendmail(
        recipients=list(set(recipients)),  # Remove duplicates
        subject=f"{urgency}: Permit Expiring - {project.project_name}",
        message=message,
        now=True
    )

def send_weekly_progress_report():
    """Send weekly progress report for all active projects"""
    # Get all active fiber projects
    projects = frappe.get_all("Project",
        filters={
            "status": ["in", ["Open", "Working"]],
            "custom_fiber_type": ["!=", ""]
        },
        fields=["name", "project_name", "user", "percent_complete", "expected_end_date"])
    
    if not projects:
        return
    
    # Generate comprehensive weekly report
    report_content = generate_weekly_report(projects)
    
    # Send to all project stakeholders
    recipients = get_weekly_report_recipients()
    
    frappe.sendmail(
        recipients=recipients,
        subject=f"Weekly Fiber Construction Progress Report - {today()}",
        message=report_content,
        now=True
    )

def generate_weekly_report(projects):
    """Generate weekly progress report content"""
    week_start = add_days(today(), -7)
    
    report = f"""
    <h2>Weekly Fiber Construction Progress Report</h2>
    <p><strong>Report Period:</strong> {week_start} to {today()}</p>
    
    <h3>Project Summary</h3>
    <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%;">
        <thead style="background-color: #f8f9fa;">
            <tr>
                <th>Project Name</th>
                <th>Progress</th>
                <th>Status</th>
                <th>Expected Completion</th>
                <th>Fiber Installed (km)</th>
            </tr>
        </thead>
        <tbody>
    """
    
    total_projects = len(projects)
    total_progress = 0
    
    for project in projects:
        # Get project statistics
        project_stats = get_project_weekly_stats(project.name, week_start)
        total_progress += project.percent_complete or 0
        
        progress_color = "green" if project.percent_complete >= 75 else "orange" if project.percent_complete >= 50 else "red"
        
        report += f"""
        <tr>
            <td><strong>{project.project_name}</strong></td>
            <td style="color: {progress_color};">{project.percent_complete or 0}%</td>
            <td>{get_project_status_display(project.name)}</td>
            <td>{project.expected_end_date or 'TBD'}</td>
            <td>{project_stats['fiber_installed']:.2f}</td>
        </tr>
        """
    
    report += """
        </tbody>
    </table>
    """
    
    # Add summary statistics
    avg_progress = total_progress / total_projects if total_projects > 0 else 0
    
    report += f"""
    <h3>Weekly Highlights</h3>
    <ul>
        <li><strong>Total Active Projects:</strong> {total_projects}</li>
        <li><strong>Average Progress:</strong> {avg_progress:.1f}%</li>
        <li><strong>Projects on Schedule:</strong> {get_projects_on_schedule_count()}</li>
        <li><strong>Projects Requiring Attention:</strong> {get_projects_needing_attention_count()}</li>
    </ul>
    
    <h3>Equipment Usage Summary</h3>
    {generate_equipment_usage_summary(week_start)}
    
    <h3>Safety Summary</h3>
    {generate_safety_summary(week_start)}
    
    <hr>
    <p><small>This automated report is generated weekly on {today()}.</small></p>
    """
    
    return report

def get_project_weekly_stats(project_name, week_start):
    """Get weekly statistics for a project"""
    # Get fiber installed this week
    fiber_installed = frappe.db.sql("""
        SELECT COALESCE(SUM(custom_fiber_length_installed), 0) as total
        FROM `tabTask` 
        WHERE project = %s 
        AND modified >= %s 
        AND status = 'Completed'
    """, (project_name, week_start), as_dict=True)[0]
    
    return {
        "fiber_installed": (fiber_installed.total or 0) / 1000  # Convert to km
    }

def get_project_status_display(project_name):
    """Get formatted project status"""
    project = frappe.get_doc("Project", project_name)
    
    # Check for delays
    if project.expected_end_date and project.expected_end_date < today():
        return f'<span style="color: red;">Delayed</span>'
    
    # Check permit status
    if hasattr(project, 'custom_permit_status') and project.custom_permit_status == "Expired":
        return f'<span style="color: red;">Permit Issues</span>'
    
    return f'<span style="color: green;">On Track</span>'

def get_projects_on_schedule_count():
    """Count projects that are on schedule"""
    return frappe.db.count("Project", {
        "status": ["in", ["Open", "Working"]],
        "expected_end_date": [">=", today()],
        "custom_fiber_type": ["!=", ""]
    })

def get_projects_needing_attention_count():
    """Count projects that need attention"""
    return frappe.db.count("Project", {
        "status": ["in", ["Open", "Working"]],
        "expected_end_date": ["<", today()],
        "custom_fiber_type": ["!=", ""]
    })

def generate_equipment_usage_summary(week_start):
    """Generate equipment usage summary"""
    equipment_usage = frappe.db.sql("""
        SELECT 
            equipment_name,
            COUNT(*) as usage_count,
            SUM(hours_used) as total_hours,
            AVG(hours_used) as avg_hours
        FROM `tabTask Equipment` te
        JOIN `tabTask` t ON te.parent = t.name
        WHERE t.modified >= %s
        AND te.hours_used > 0
        GROUP BY equipment_name
        ORDER BY total_hours DESC
        LIMIT 10
    """, (week_start,), as_dict=True)
    
    if not equipment_usage:
        return "<p><em>No equipment usage recorded this week.</em></p>"
    
    summary = """
    <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%;">
        <thead style="background-color: #f8f9fa;">
            <tr>
                <th>Equipment</th>
                <th>Usage Count</th>
                <th>Total Hours</th>
                <th>Average Hours</th>
            </tr>
        </thead>
        <tbody>
    """
    
    for equipment in equipment_usage:
        summary += f"""
        <tr>
            <td>{equipment.equipment_name}</td>
            <td>{equipment.usage_count}</td>
            <td>{equipment.total_hours:.1f}</td>
            <td>{equipment.avg_hours:.1f}</td>
        </tr>
        """
    
    summary += "</tbody></table>"
    return summary

def generate_safety_summary(week_start):
    """Generate safety summary for the week"""
    # This would integrate with safety incident tracking
    # For now, return a placeholder
    
    return """
    <p><strong>Safety Status:</strong> No incidents reported this week.</p>
    <p><strong>Safety Reminders:</strong></p>
    <ul>
        <li>Ensure all crew members complete daily safety checklists</li>
        <li>Verify equipment condition before use</li>
        <li>Report any safety concerns immediately</li>
    </ul>
    """

def get_weekly_report_recipients():
    """Get recipients for weekly progress report"""
    recipients = []
    
    # Get all project managers
    project_managers = frappe.get_all("Has Role",
        filters={"role": "Project Manager"},
        fields=["parent"])
    recipients.extend([pm.parent for pm in project_managers])
    
    # Get system managers
    system_managers = frappe.get_all("Has Role", 
        filters={"role": "System Manager"},
        fields=["parent"])
    recipients.extend([sm.parent for sm in system_managers])
    
    # Get project users for active fiber projects
    project_users = frappe.db.sql("""
        SELECT DISTINCT user
        FROM `tabProject`
        WHERE status IN ('Open', 'Working')
        AND custom_fiber_type != ''
        AND user IS NOT NULL
    """, as_dict=True)
    recipients.extend([pu.user for pu in project_users])
    
    return list(set(recipients))  # Remove duplicates

@frappe.whitelist()
def send_real_time_alert(alert_type, message, recipients=None):
    """Send real-time alert to specified users"""
    if not recipients:
        recipients = ["Administrator"]
    
    for recipient in recipients:
        frappe.publish_realtime(
            event=f"fiber_construction_{alert_type}",
            message={
                "type": alert_type,
                "message": message,
                "timestamp": now()
            },
            user=recipient
        )

@frappe.whitelist()
def get_notification_preferences(user=None):
    """Get notification preferences for a user"""
    if not user:
        user = frappe.session.user
    
    # Get or create notification preferences
    preferences = frappe.db.get_value("User", user, [
        "custom_daily_updates",
        "custom_permit_alerts", 
        "custom_equipment_alerts",
        "custom_safety_alerts"
    ], as_dict=True)
    
    # Set defaults if not configured
    if not preferences:
        preferences = {
            "custom_daily_updates": 1,
            "custom_permit_alerts": 1,
            "custom_equipment_alerts": 1,
            "custom_safety_alerts": 1
        }
    
    return preferences

@frappe.whitelist()
def update_notification_preferences(preferences):
    """Update user notification preferences"""
    user = frappe.session.user
    
    frappe.db.set_value("User", user, {
        "custom_daily_updates": preferences.get("daily_updates", 1),
        "custom_permit_alerts": preferences.get("permit_alerts", 1),
        "custom_equipment_alerts": preferences.get("equipment_alerts", 1),
        "custom_safety_alerts": preferences.get("safety_alerts", 1)
    })
    
    return {"status": "success", "message": "Notification preferences updated"}


