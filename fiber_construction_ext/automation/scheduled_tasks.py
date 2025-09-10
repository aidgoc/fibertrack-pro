"""
Scheduled Tasks for Workflow Automation
Handles daily, weekly, and monthly automated processes
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, date_diff, add_days, get_fullname, flt
from datetime import datetime, timedelta

def daily_quality_checks():
    """
    Daily automated quality checks and alerts
    """
    
    try:
        frappe.logger().info("Starting daily quality checks")
        
        # Check overdue quality inspections
        check_overdue_quality_inspections()
        
        # Check equipment maintenance due
        check_equipment_maintenance_due()
        
        # Check splice point quality alerts
        check_splice_point_quality()
        
        # Generate daily quality metrics
        generate_daily_quality_metrics()
        
        frappe.logger().info("Daily quality checks completed")
        
    except Exception as e:
        frappe.log_error(f"Daily quality checks failed: {str(e)}")

def daily_maintenance_reminders():
    """
    Daily check for maintenance reminders and alerts
    """
    
    try:
        frappe.logger().info("Starting daily maintenance reminders")
        
        # Check equipment maintenance schedules
        check_equipment_maintenance_schedules()
        
        # Check route maintenance requirements
        check_route_maintenance_requirements()
        
        # Check permit renewals
        check_permit_renewals()
        
        # Generate maintenance work orders
        generate_maintenance_work_orders()
        
        frappe.logger().info("Daily maintenance reminders completed")
        
    except Exception as e:
        frappe.log_error(f"Daily maintenance reminders failed: {str(e)}")

def hourly_status_sync():
    """
    Hourly synchronization of project and task statuses
    """
    
    try:
        frappe.logger().info("Starting hourly status sync")
        
        # Sync project progress from tasks
        sync_project_progress()
        
        # Update route completion status
        update_route_completion_status()
        
        # Check workflow state consistency
        check_workflow_state_consistency()
        
        # Update real-time dashboards
        update_dashboard_metrics()
        
        frappe.logger().info("Hourly status sync completed")
        
    except Exception as e:
        frappe.log_error(f"Hourly status sync failed: {str(e)}")

def weekly_project_reports():
    """
    Weekly project status reports and analysis
    """
    
    try:
        frappe.logger().info("Starting weekly project reports")
        
        # Generate project status summary
        generate_project_status_summary()
        
        # Analyze project performance metrics
        analyze_project_performance()
        
        # Check budget utilization
        check_budget_utilization()
        
        # Generate risk assessments
        generate_risk_assessments()
        
        # Send weekly reports to stakeholders
        send_weekly_reports()
        
        frappe.logger().info("Weekly project reports completed")
        
    except Exception as e:
        frappe.log_error(f"Weekly project reports failed: {str(e)}")

def weekly_quality_reports():
    """
    Weekly quality analysis and reporting
    """
    
    try:
        frappe.logger().info("Starting weekly quality reports")
        
        # Analyze quality inspection trends
        analyze_quality_trends()
        
        # Calculate quality metrics
        calculate_weekly_quality_metrics()
        
        # Check compliance status
        check_compliance_status()
        
        # Generate quality improvement recommendations
        generate_quality_recommendations()
        
        # Send quality reports to management
        send_quality_reports()
        
        frappe.logger().info("Weekly quality reports completed")
        
    except Exception as e:
        frappe.log_error(f"Weekly quality reports failed: {str(e)}")

def monthly_compliance_reports():
    """
    Monthly compliance and regulatory reporting
    """
    
    try:
        frappe.logger().info("Starting monthly compliance reports")
        
        # Generate permit compliance report
        generate_permit_compliance_report()
        
        # Check environmental compliance
        check_environmental_compliance()
        
        # Analyze safety metrics
        analyze_safety_metrics()
        
        # Generate regulatory submission reports
        generate_regulatory_reports()
        
        # Archive completed projects data
        archive_completed_projects()
        
        frappe.logger().info("Monthly compliance reports completed")
        
    except Exception as e:
        frappe.log_error(f"Monthly compliance reports failed: {str(e)}")

def check_overdue_quality_inspections():
    """Check for overdue quality inspections"""
    
    try:
        overdue_inspections = frappe.get_all("Quality Inspection",
                                           filters={
                                               "inspection_status": ["in", ["Requested", "Scheduled"]],
                                               "inspection_date": ["<", getdate()]
                                           },
                                           fields=["name", "inspection_title", "project", 
                                                  "inspector", "inspection_date"])
        
        for inspection in overdue_inspections:
            days_overdue = date_diff(getdate(), inspection.inspection_date)
            
            # Send overdue alerts
            send_overdue_inspection_alert(inspection, days_overdue)
            
            # Auto-reschedule if severely overdue
            if days_overdue >= 7:
                auto_reschedule_inspection(inspection)
        
        if overdue_inspections:
            frappe.logger().info(f"Processed {len(overdue_inspections)} overdue quality inspections")
            
    except Exception as e:
        frappe.log_error(f"Failed to check overdue quality inspections: {str(e)}")

def check_equipment_maintenance_due():
    """Check for equipment requiring maintenance"""
    
    try:
        equipment_due = frappe.get_all("Fiber Equipment",
                                     filters={
                                         "status": "Active",
                                         "next_maintenance_date": ["<=", add_days(getdate(), 7)]
                                     },
                                     fields=["name", "equipment_name", "project", 
                                            "next_maintenance_date", "maintenance_schedule"])
        
        for equipment in equipment_due:
            # Create maintenance task
            create_equipment_maintenance_task(equipment)
            
            # Send maintenance reminders
            send_maintenance_reminder(equipment)
        
        if equipment_due:
            frappe.logger().info(f"Processed {len(equipment_due)} equipment maintenance items")
            
    except Exception as e:
        frappe.log_error(f"Failed to check equipment maintenance: {str(e)}")

def sync_project_progress():
    """Synchronize project progress from task completion"""
    
    try:
        projects = frappe.get_all("Project",
                                filters={"status": ["not in", ["Completed", "Cancelled"]]},
                                fields=["name", "percent_complete"])
        
        for project in projects:
            # Calculate progress from tasks
            task_progress = frappe.db.sql("""
                SELECT 
                    COUNT(*) as total_tasks,
                    SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed_tasks
                FROM `tabTask`
                WHERE project = %s
                AND status != 'Cancelled'
            """, (project.name,), as_dict=True)[0]
            
            if task_progress.total_tasks > 0:
                calculated_progress = (task_progress.completed_tasks / task_progress.total_tasks) * 100
                
                # Update project progress if significantly different
                if abs(calculated_progress - (project.percent_complete or 0)) >= 5:
                    frappe.db.set_value("Project", project.name, 
                                      "percent_complete", calculated_progress)
        
    except Exception as e:
        frappe.log_error(f"Failed to sync project progress: {str(e)}")

def generate_daily_quality_metrics():
    """Generate daily quality performance metrics"""
    
    try:
        today = getdate()
        
        # Get today's quality inspections
        inspections_today = frappe.get_all("Quality Inspection",
                                         filters={
                                             "inspection_completed_date": today
                                         },
                                         fields=["name", "inspection_status", "quality_score"])
        
        if not inspections_today:
            return
        
        # Calculate metrics
        total_inspections = len(inspections_today)
        passed_inspections = len([i for i in inspections_today if i.inspection_status == "Passed"])
        failed_inspections = len([i for i in inspections_today if i.inspection_status == "Failed"])
        pass_rate = (passed_inspections / total_inspections) * 100 if total_inspections > 0 else 0
        
        # Calculate average quality score
        quality_scores = [i.quality_score for i in inspections_today if i.quality_score]
        avg_quality_score = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # Create daily metrics record
        metrics_doc = frappe.new_doc("Daily Quality Metrics")
        metrics_doc.date = today
        metrics_doc.total_inspections = total_inspections
        metrics_doc.passed_inspections = passed_inspections
        metrics_doc.failed_inspections = failed_inspections
        metrics_doc.pass_rate = pass_rate
        metrics_doc.average_quality_score = avg_quality_score
        metrics_doc.insert(ignore_if_duplicate=True)
        
        # Send alerts for poor performance
        if pass_rate < 80:
            send_quality_performance_alert(metrics_doc)
        
    except Exception as e:
        frappe.log_error(f"Failed to generate daily quality metrics: {str(e)}")

def send_overdue_inspection_alert(inspection, days_overdue):
    """Send alert for overdue quality inspection"""
    
    try:
        subject = f"🚨 Quality Inspection Overdue: {inspection.inspection_title} ({days_overdue} days)"
        
        message = f"""
🚨 **QUALITY INSPECTION OVERDUE ALERT**

Quality inspection "{inspection.inspection_title}" (#{inspection.name}) is **{days_overdue} days overdue**.

**Details:**
- Scheduled Date: {frappe.utils.formatdate(inspection.inspection_date)}
- Days Overdue: {days_overdue}
- Project: {inspection.project or 'N/A'}
- Inspector: {get_fullname(inspection.inspector) if inspection.inspector else 'Not Assigned'}

**Required Actions:**
1. 📞 Contact inspector immediately
2. 📅 Reschedule inspection urgently
3. 🔍 Investigate delay reasons
4. 📋 Update project timeline

**Impact:**
- Project delays possible
- Quality compliance at risk
- Client satisfaction threatened

Please take immediate action to resolve this delay.

Quality Monitoring System
        """
        
        recipients = [inspection.inspector] if inspection.inspector else []
        if inspection.project:
            project_manager = frappe.db.get_value("Project", inspection.project, "project_manager")
            if project_manager:
                recipients.append(project_manager)
        
        # Add quality managers
        quality_managers = frappe.get_all("Has Role", 
                                        filters={"role": "Quality Manager"},
                                        pluck="parent")
        recipients.extend(quality_managers)
        
        if recipients:
            frappe.sendmail(
                recipients=list(set(recipients)),
                subject=subject,
                message=message,
                delayed=False
            )
        
    except Exception as e:
        frappe.log_error(f"Failed to send overdue inspection alert: {str(e)}")

def create_equipment_maintenance_task(equipment):
    """Create maintenance task for equipment"""
    
    try:
        # Check if task already exists
        existing_task = frappe.get_all("Task",
                                     filters={
                                         "custom_equipment_id": equipment.name,
                                         "custom_task_type": "Maintenance",
                                         "status": ["not in", ["Completed", "Cancelled"]]
                                     })
        
        if existing_task:
            return  # Task already exists
        
        # Create new maintenance task
        task_doc = frappe.new_doc("Task")
        task_doc.subject = f"Maintenance: {equipment.equipment_name}"
        task_doc.project = equipment.project
        task_doc.description = f"""
Scheduled maintenance for {equipment.equipment_name}

Equipment Details:
- Type: {equipment.get('equipment_type', 'N/A')}
- Schedule: {equipment.maintenance_schedule}
- Due Date: {frappe.utils.formatdate(equipment.next_maintenance_date)}

Maintenance Tasks:
1. Visual inspection of equipment condition
2. Performance testing and verification
3. Cleaning and calibration as needed
4. Documentation of findings
5. Update maintenance records
        """
        
        task_doc.priority = "Medium"
        task_doc.expected_start_date = getdate()
        task_doc.expected_end_date = add_days(getdate(), 3)
        task_doc.custom_task_type = "Maintenance"
        task_doc.custom_equipment_id = equipment.name
        
        task_doc.insert()
        
        frappe.logger().info(f"Created maintenance task for equipment {equipment.name}")
        
    except Exception as e:
        frappe.log_error(f"Failed to create maintenance task for equipment {equipment.name}: {str(e)}")

def send_weekly_reports():
    """Send weekly project status reports to stakeholders"""
    
    try:
        # Get report date range
        end_date = getdate()
        start_date = add_days(end_date, -7)
        
        # Generate project summary
        project_summary = frappe.db.sql("""
            SELECT 
                status,
                COUNT(*) as count,
                AVG(percent_complete) as avg_progress
            FROM `tabProject`
            WHERE status != 'Cancelled'
            GROUP BY status
        """, as_dict=True)
        
        # Generate task completion summary
        task_summary = frappe.db.sql("""
            SELECT 
                COUNT(*) as total_tasks,
                SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed_tasks,
                SUM(CASE WHEN expected_end_date < %s AND status != 'Completed' THEN 1 ELSE 0 END) as overdue_tasks
            FROM `tabTask`
            WHERE creation BETWEEN %s AND %s
        """, (end_date, start_date, end_date), as_dict=True)[0]
        
        # Create weekly report
        subject = f"📊 Weekly Project Status Report - {frappe.utils.formatdate(end_date)}"
        
        message = f"""
📊 **WEEKLY PROJECT STATUS REPORT**
Week Ending: {frappe.utils.formatdate(end_date)}

**PROJECT OVERVIEW:**
{format_project_summary(project_summary)}

**TASK COMPLETION:**
- Total Tasks: {task_summary.total_tasks}
- Completed: {task_summary.completed_tasks}
- Overdue: {task_summary.overdue_tasks}
- Completion Rate: {(task_summary.completed_tasks/task_summary.total_tasks*100) if task_summary.total_tasks > 0 else 0:.1f}%

**KEY METRICS:**
- Projects On Track: {len([p for p in project_summary if p.status in ['Open', 'Working']])}
- Projects Completed This Week: {len([p for p in project_summary if p.status == 'Completed'])}
- Average Project Progress: {sum([p.avg_progress for p in project_summary])/len(project_summary) if project_summary else 0:.1f}%

**UPCOMING WEEK PRIORITIES:**
1. 🎯 Focus on overdue tasks resolution
2. 📊 Monitor project progress closely
3. 🔍 Quality inspections for completed work
4. 📋 Permit applications for new phases

This is an automated weekly report.

Project Management Office
        """
        
        # Send to management and project managers
        recipients = []
        management_roles = ["System Manager", "Fiber Manager", "Project Manager"]
        for role in management_roles:
            role_users = frappe.get_all("Has Role", 
                                      filters={"role": role},
                                      pluck="parent")
            recipients.extend(role_users)
        
        if recipients:
            frappe.sendmail(
                recipients=list(set(recipients)),
                subject=subject,
                message=message,
                delayed=False
            )
        
    except Exception as e:
        frappe.log_error(f"Failed to send weekly reports: {str(e)}")

def format_project_summary(project_summary):
    """Format project summary for reports"""
    
    try:
        summary_text = ""
        status_icons = {
            "Open": "🆕",
            "Working": "🚧", 
            "Completed": "✅",
            "On Hold": "⏸️",
            "Cancelled": "❌"
        }
        
        for project in project_summary:
            icon = status_icons.get(project.status, "📋")
            summary_text += f"{icon} {project.status}: {project.count} projects (Avg: {project.avg_progress:.1f}%)\n"
        
        return summary_text if summary_text else "No projects found"
        
    except Exception as e:
        frappe.log_error(f"Failed to format project summary: {str(e)}")
        return "Project summary unavailable"

# Additional helper functions would continue here for other scheduled tasks...


