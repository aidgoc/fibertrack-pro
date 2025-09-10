"""
Quality Control Notification Automation
Handles automated notifications for quality inspection workflow
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, date_diff, add_days, get_fullname, flt
from datetime import datetime, timedelta

def quality_inspection_failed(doc, method=None):
    """
    Triggered when quality inspection fails
    Sends immediate alerts and creates corrective action tasks
    """
    
    try:
        # Skip if already processed
        if hasattr(doc, '_quality_fail_notification_sent'):
            return
        
        # Determine failure severity
        severity = determine_failure_severity(doc)
        
        # Create immediate notifications
        send_quality_failure_alert(doc, severity)
        
        # Create corrective action tasks
        create_corrective_action_tasks(doc)
        
        # Update project status if critical
        update_project_status_on_failure(doc, severity)
        
        # Schedule follow-up notifications
        schedule_follow_up_notifications(doc)
        
        # Mark as processed
        doc._quality_fail_notification_sent = True
        
    except Exception as e:
        frappe.log_error(f"Failed to process quality inspection failure: {str(e)}")

def quality_inspection_passed(doc, method=None):
    """
    Triggered when quality inspection passes
    Sends success notifications and updates project progress
    """
    
    try:
        # Skip if already processed
        if hasattr(doc, '_quality_pass_notification_sent'):
            return
        
        # Send success notifications
        send_quality_success_notification(doc)
        
        # Update project progress
        update_project_progress_on_pass(doc)
        
        # Check for milestone completion
        check_milestone_completion(doc)
        
        # Generate quality certificate
        generate_quality_certificate(doc)
        
        # Mark as processed
        doc._quality_pass_notification_sent = True
        
    except Exception as e:
        frappe.log_error(f"Failed to process quality inspection success: {str(e)}")

def send_quality_failure_alert(doc, severity):
    """Send immediate quality failure alert"""
    
    try:
        severity_config = {
            "Critical": {
                "icon": "🚨",
                "color": "#dc2626",
                "urgency": "CRITICAL",
                "escalation": True
            },
            "High": {
                "icon": "⚠️",
                "color": "#ea580c",
                "urgency": "HIGH",
                "escalation": True
            },
            "Medium": {
                "icon": "⚠️",
                "color": "#d97706",
                "urgency": "MEDIUM",
                "escalation": False
            },
            "Low": {
                "icon": "📋",
                "color": "#059669",
                "urgency": "LOW",
                "escalation": False
            }
        }
        
        config = severity_config.get(severity, severity_config["Medium"])
        
        subject = f"{config['icon']} QUALITY FAILURE - {config['urgency']}: {doc.inspection_title}"
        
        # Calculate impact metrics
        timeline_impact = calculate_timeline_impact(doc)
        cost_impact = calculate_cost_impact(doc)
        
        message = f"""
{config['icon']} **{config['urgency']} PRIORITY: QUALITY INSPECTION FAILED**

Quality inspection "{doc.inspection_title}" (#{doc.name}) has **FAILED** and requires immediate attention.

**Inspection Details:**
- **Project:** {doc.project_name or 'N/A'}
- **Type:** {doc.inspection_type}
- **Inspector:** {get_fullname(doc.inspector) if doc.inspector else 'N/A'}
- **Inspection Date:** {frappe.utils.formatdate(doc.inspection_date)}
- **Failure Severity:** {severity}

**Failed Criteria:**
{get_failed_criteria_summary(doc)}

**Impact Assessment:**
🕒 **Timeline Impact:** {timeline_impact}
💰 **Cost Impact:** {cost_impact}
🛡️ **Safety Risk:** {doc.safety_risk or 'Under Assessment'}
📊 **Quality Score:** {doc.quality_score or 'N/A'}%

**Immediate Actions Required:**
1. 🛑 **STOP ALL RELATED WORK** immediately
2. 🔒 Secure and isolate the work area
3. 📋 Document current state with photos
4. 👥 Notify all team members and stakeholders
5. 🔧 Begin corrective action planning

**Root Cause Analysis:**
{doc.root_cause_analysis or 'Root cause analysis pending'}

**Corrective Actions Required:**
{get_corrective_actions_list(doc)}

{"🚨 **ESCALATION TRIGGERED**: Senior management has been notified due to severity level." if config['escalation'] else ""}

**Quality Standards Not Met:**
{doc.compliance_standards or 'Standards under review'}

**Next Steps:**
1. 📞 Immediate team meeting required within 2 hours
2. 📝 Corrective action plan due within 24 hours
3. 🔍 Re-inspection scheduled after corrections
4. 📊 Impact assessment and recovery timeline

**Contact Information:**
- Quality Manager: quality@company.com
- Emergency Quality Line: (555) QA-HELP
- Project Manager: {get_fullname(doc.project_manager) if hasattr(doc, 'project_manager') else 'N/A'}

**View Inspection:** {frappe.utils.get_url()}/app/quality-inspection/{doc.name}

**⚠️ COMPLIANCE NOTE:** Work must remain stopped until all issues are resolved and re-inspection passes.

Quality Assurance Alert System
        """
        
        # Determine recipients based on severity
        recipients = get_quality_failure_recipients(doc, severity)
        
        # Send email notifications
        frappe.sendmail(
            recipients=recipients,
            subject=subject,
            message=message,
            delayed=False
        )
        
        # Create system notifications
        for recipient in recipients:
            create_quality_system_notification(recipient, subject, message, doc.name, "High")
        
        # Send SMS for critical failures
        if severity == "Critical":
            send_critical_sms_alerts(doc, recipients)
        
    except Exception as e:
        frappe.log_error(f"Failed to send quality failure alert: {str(e)}")

def send_quality_success_notification(doc):
    """Send quality inspection success notification"""
    
    try:
        subject = f"✅ QUALITY PASSED: {doc.inspection_title}"
        
        message = f"""
✅ **QUALITY CONFIRMATION: INSPECTION PASSED**

Excellent news! Quality inspection "{doc.inspection_title}" (#{doc.name}) has **PASSED** all requirements.

**Inspection Details:**
- **Project:** {doc.project_name or 'N/A'}
- **Type:** {doc.inspection_type}
- **Inspector:** {get_fullname(doc.inspector) if doc.inspector else 'N/A'}
- **Inspection Date:** {frappe.utils.formatdate(doc.inspection_date)}
- **Completion Date:** {frappe.utils.formatdate(doc.inspection_completed_date) if doc.inspection_completed_date else 'N/A'}

**Quality Results:**
📊 **Quality Score:** {doc.quality_score or 'N/A'}%
⭐ **Performance:** {get_quality_rating(doc.quality_score)}
✅ **Standards Met:** All required compliance standards
🎯 **Outcome:** {doc.overall_result or 'Pass'}

**Standards Compliance:**
{doc.compliance_standards or 'All applicable standards met'}

**Inspector Comments:**
{doc.inspector_comments or 'No additional comments'}

**Project Impact:**
✅ Work can proceed to next phase
📈 Project milestone achieved
🚀 No delays or corrective actions required
💯 Quality objectives met

**Next Steps:**
1. 📄 Quality certificate will be generated automatically
2. 📊 Update project progress and milestones
3. 🎯 Proceed with next planned activities
4. 📋 Schedule next quality checkpoint (if applicable)

**Recommendations for Future:**
{doc.recommendations or 'Continue current quality practices'}

**Team Recognition:**
🎉 Congratulations to the entire project team for maintaining excellent quality standards!

**Quality Metrics:**
- First-time pass rate: Contributing to overall project success
- Zero defects: Meeting industry best practices
- Timeline: On schedule with quality objectives

**View Inspection:** {frappe.utils.get_url()}/app/quality-inspection/{doc.name}

**📋 Quality Certificate:** Will be available in the document attachments within 24 hours.

Congratulations on this quality achievement!

Quality Assurance Team
        """
        
        # Get recipients for success notification
        recipients = get_quality_success_recipients(doc)
        
        # Send notifications
        frappe.sendmail(
            recipients=recipients,
            subject=subject,
            message=message,
            delayed=False
        )
        
        # Create positive system notifications
        for recipient in recipients:
            create_quality_system_notification(recipient, subject, message, doc.name, "Medium")
        
    except Exception as e:
        frappe.log_error(f"Failed to send quality success notification: {str(e)}")

def determine_failure_severity(doc):
    """Determine the severity of quality inspection failure"""
    
    severity = "Medium"  # Default
    
    try:
        # Check quality score if available
        if doc.quality_score:
            score = flt(doc.quality_score)
            if score < 60:
                severity = "Critical"
            elif score < 70:
                severity = "High"
            elif score < 80:
                severity = "Medium"
            else:
                severity = "Low"
        
        # Check for safety implications
        if doc.safety_risk and doc.safety_risk.lower() in ["high", "critical", "severe"]:
            severity = "Critical"
        
        # Check for compliance violations
        if doc.compliance_violations and "critical" in doc.compliance_violations.lower():
            severity = "Critical"
        
        # Check inspection type criticality
        critical_inspections = [
            "Safety Inspection",
            "Structural Integrity",
            "Electrical Safety",
            "Fire Safety",
            "Environmental Compliance"
        ]
        
        if doc.inspection_type in critical_inspections:
            if severity in ["Medium", "Low"]:
                severity = "High"
        
        # Check for rework extent
        if doc.rework_required and "complete" in doc.rework_required.lower():
            severity = "High"
        
    except Exception as e:
        frappe.log_error(f"Failed to determine failure severity: {str(e)}")
        severity = "Medium"  # Safe default
    
    return severity

def get_failed_criteria_summary(doc):
    """Generate summary of failed criteria"""
    
    try:
        if doc.failed_criteria:
            return doc.failed_criteria
        
        # Generate from inspection results if available
        failed_items = []
        
        if hasattr(doc, 'inspection_checklist'):
            for item in doc.inspection_checklist:
                if item.result == "Fail":
                    failed_items.append(f"❌ {item.criteria}: {item.comments or 'Failed'}")
        
        if failed_items:
            return "\n".join(failed_items)
        
        return "Detailed failure criteria pending documentation"
        
    except Exception as e:
        return "Failed criteria details unavailable"

def get_corrective_actions_list(doc):
    """Generate list of required corrective actions"""
    
    try:
        if doc.corrective_actions:
            return doc.corrective_actions
        
        # Generate default actions based on failure type
        actions = [
            "🔧 Immediate repair/rework of failed components",
            "📋 Root cause analysis and documentation",
            "👥 Team retraining if process-related",
            "🔍 Enhanced quality control measures",
            "📊 Updated procedures and work instructions",
            "🎯 Re-inspection after all corrections"
        ]
        
        return "\n".join(actions)
        
    except Exception as e:
        return "Corrective actions to be determined by quality team"

def calculate_timeline_impact(doc):
    """Calculate estimated timeline impact of quality failure"""
    
    try:
        # Default estimates based on severity and type
        base_delays = {
            "Critical": 7,   # days
            "High": 3,
            "Medium": 1,
            "Low": 0.5
        }
        
        severity = determine_failure_severity(doc)
        base_delay = base_delays.get(severity, 1)
        
        # Adjust based on inspection type
        type_multipliers = {
            "Structural Integrity": 2.0,
            "Safety Inspection": 1.5,
            "Electrical Safety": 1.5,
            "Quality Assurance": 1.0,
            "Performance Testing": 0.8
        }
        
        multiplier = type_multipliers.get(doc.inspection_type, 1.0)
        estimated_delay = base_delay * multiplier
        
        if estimated_delay >= 7:
            return f"{int(estimated_delay)} days (Major Impact)"
        elif estimated_delay >= 3:
            return f"{int(estimated_delay)} days (Moderate Impact)"
        elif estimated_delay >= 1:
            return f"{int(estimated_delay)} day(s) (Minor Impact)"
        else:
            return "< 1 day (Minimal Impact)"
        
    except Exception as e:
        return "Impact assessment pending"

def calculate_cost_impact(doc):
    """Calculate estimated cost impact of quality failure"""
    
    try:
        # Base cost estimates
        base_costs = {
            "Critical": 50000,   # USD
            "High": 20000,
            "Medium": 5000,
            "Low": 1000
        }
        
        severity = determine_failure_severity(doc)
        estimated_cost = base_costs.get(severity, 5000)
        
        # Format cost display
        if estimated_cost >= 50000:
            return f"${estimated_cost:,} (Major Impact)"
        elif estimated_cost >= 10000:
            return f"${estimated_cost:,} (Moderate Impact)"
        else:
            return f"${estimated_cost:,} (Minor Impact)"
        
    except Exception as e:
        return "Cost impact assessment pending"

def get_quality_rating(score):
    """Get quality rating based on score"""
    
    try:
        if not score:
            return "Not Rated"
        
        score = flt(score)
        
        if score >= 95:
            return "Excellent ⭐⭐⭐⭐⭐"
        elif score >= 90:
            return "Very Good ⭐⭐⭐⭐"
        elif score >= 80:
            return "Good ⭐⭐⭐"
        elif score >= 70:
            return "Acceptable ⭐⭐"
        else:
            return "Below Standard ⭐"
        
    except Exception:
        return "Rating Unavailable"

def get_quality_failure_recipients(doc, severity):
    """Get list of recipients for quality failure notifications"""
    
    recipients = []
    
    try:
        # Always include requester and inspector
        if doc.requested_by:
            recipients.append(doc.requested_by)
        if doc.inspector:
            recipients.append(doc.inspector)
        
        # Add project manager if available
        if hasattr(doc, 'project_manager') and doc.project_manager:
            recipients.append(doc.project_manager)
        
        # Add quality team
        quality_roles = ["Quality Manager", "Quality Inspector"]
        for role in quality_roles:
            role_users = frappe.get_all("Has Role", 
                                      filters={"role": role},
                                      fields=["parent"])
            recipients.extend([user.parent for user in role_users])
        
        # Add management for high severity failures
        if severity in ["Critical", "High"]:
            management_roles = ["Fiber Manager", "System Manager"]
            for role in management_roles:
                role_users = frappe.get_all("Has Role", 
                                          filters={"role": role},
                                          fields=["parent"])
                recipients.extend([user.parent for user in role_users])
        
        # Remove duplicates and filter active users
        recipients = list(set(recipients))
        active_recipients = []
        
        for recipient in recipients:
            try:
                user_doc = frappe.get_doc("User", recipient)
                if user_doc.enabled:
                    active_recipients.append(recipient)
            except:
                continue
        
        return active_recipients
        
    except Exception as e:
        frappe.log_error(f"Failed to get quality failure recipients: {str(e)}")
        return []

def get_quality_success_recipients(doc):
    """Get list of recipients for quality success notifications"""
    
    recipients = []
    
    try:
        # Include key stakeholders
        if doc.requested_by:
            recipients.append(doc.requested_by)
        if doc.inspector:
            recipients.append(doc.inspector)
        
        # Add project team
        if hasattr(doc, 'project_manager') and doc.project_manager:
            recipients.append(doc.project_manager)
        
        # Add quality manager for success tracking
        quality_managers = frappe.get_all("Has Role", 
                                        filters={"role": "Quality Manager"},
                                        fields=["parent"])
        recipients.extend([user.parent for user in quality_managers])
        
        # Add fiber managers for project oversight
        fiber_managers = frappe.get_all("Has Role", 
                                      filters={"role": "Fiber Manager"},
                                      fields=["parent"])
        recipients.extend([user.parent for user in fiber_managers])
        
        return list(set(recipients))
        
    except Exception as e:
        frappe.log_error(f"Failed to get quality success recipients: {str(e)}")
        return []

def create_corrective_action_tasks(doc):
    """Create tasks for corrective actions"""
    
    try:
        if not doc.project:
            return
        
        # Create main corrective action task
        task_doc = frappe.new_doc("Task")
        task_doc.subject = f"Corrective Actions: {doc.inspection_title}"
        task_doc.project = doc.project
        task_doc.description = f"""
Quality inspection failed and requires corrective actions.

Failed Inspection: {doc.inspection_title} (#{doc.name})
Inspection Type: {doc.inspection_type}
Failure Date: {frappe.utils.formatdate(doc.inspection_completed_date or doc.inspection_date)}

Required Actions:
{get_corrective_actions_list(doc)}

Root Cause: {doc.root_cause_analysis or 'To be determined'}
        """
        
        task_doc.priority = "High" if determine_failure_severity(doc) in ["Critical", "High"] else "Medium"
        task_doc.expected_start_date = getdate()
        task_doc.expected_end_date = add_days(getdate(), 7)  # 1 week to complete
        task_doc.custom_task_type = "Corrective Action"
        task_doc.custom_quality_inspection = doc.name
        
        # Assign to quality inspector and project manager
        if doc.inspector:
            task_doc.assigned_to = doc.inspector
        
        task_doc.insert()
        
        # Assign to additional team members
        if hasattr(doc, 'project_manager') and doc.project_manager:
            task_doc.add_assigned_user(doc.project_manager)
        
        return task_doc.name
        
    except Exception as e:
        frappe.log_error(f"Failed to create corrective action tasks: {str(e)}")
        return None

def create_quality_system_notification(user, subject, message, reference_doc, priority="Medium"):
    """Create system notification for quality events"""
    
    try:
        notification = frappe.new_doc("Notification Log")
        notification.for_user = user
        notification.subject = subject
        notification.email_content = message
        notification.document_type = "Quality Inspection"
        notification.document_name = reference_doc
        notification.read = 0
        notification.insert(ignore_permissions=True)
        
    except Exception as e:
        frappe.log_error(f"Failed to create quality system notification: {str(e)}")

def update_project_status_on_failure(doc, severity):
    """Update project status when critical quality failure occurs"""
    
    try:
        if severity != "Critical" or not doc.project:
            return
        
        project_doc = frappe.get_doc("Project", doc.project)
        
        # Add quality hold status
        if not hasattr(project_doc, 'custom_quality_hold'):
            project_doc.custom_quality_hold = 1
            project_doc.custom_quality_hold_reason = f"Critical quality failure: {doc.inspection_title}"
            project_doc.custom_quality_hold_date = getdate()
            project_doc.save(ignore_permissions=True)
        
    except Exception as e:
        frappe.log_error(f"Failed to update project status on quality failure: {str(e)}")

def update_project_progress_on_pass(doc):
    """Update project progress when quality inspection passes"""
    
    try:
        if not doc.project:
            return
        
        project_doc = frappe.get_doc("Project", doc.project)
        
        # Remove quality hold if it exists
        if hasattr(project_doc, 'custom_quality_hold') and project_doc.custom_quality_hold:
            project_doc.custom_quality_hold = 0
            project_doc.custom_quality_hold_reason = ""
            project_doc.save(ignore_permissions=True)
        
        # Update quality metrics
        if hasattr(project_doc, 'custom_quality_inspections_passed'):
            project_doc.custom_quality_inspections_passed = (project_doc.custom_quality_inspections_passed or 0) + 1
            project_doc.save(ignore_permissions=True)
        
    except Exception as e:
        frappe.log_error(f"Failed to update project progress on quality pass: {str(e)}")

def generate_quality_certificate(doc):
    """Generate quality certificate for passed inspection"""
    
    try:
        if doc.inspection_status != "Passed":
            return
        
        # Create quality certificate document
        certificate_doc = frappe.new_doc("Quality Certificate")
        certificate_doc.certificate_title = f"Quality Certificate - {doc.inspection_title}"
        certificate_doc.quality_inspection = doc.name
        certificate_doc.project = doc.project
        certificate_doc.inspection_type = doc.inspection_type
        certificate_doc.inspector = doc.inspector
        certificate_doc.issue_date = getdate()
        certificate_doc.quality_score = doc.quality_score
        certificate_doc.compliance_standards = doc.compliance_standards
        certificate_doc.certificate_status = "Issued"
        
        certificate_doc.insert()
        
        return certificate_doc.name
        
    except Exception as e:
        frappe.log_error(f"Failed to generate quality certificate: {str(e)}")
        return None


