"""
Permit Notification Automation
Handles automated notifications for permit workflow
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, date_diff, add_days, get_fullname
from datetime import datetime, timedelta

def permit_approval_required(doc, method=None):
    """
    Triggered when permit requires approval
    Sends notifications to appropriate approvers based on permit type and value
    """
    
    try:
        # Skip if already processed
        if hasattr(doc, '_permit_notification_sent'):
            return
        
        # Determine approval level based on permit criteria
        approval_level = determine_approval_level(doc)
        
        # Get appropriate approvers
        approvers = get_approvers_for_permit(doc, approval_level)
        
        if not approvers:
            frappe.log_error(f"No approvers found for permit {doc.name}")
            return
        
        # Create notification record
        notification_doc = frappe.new_doc("Notification Log")
        notification_doc.subject = f"Permit Approval Required: {doc.permit_title}"
        notification_doc.email_content = get_permit_approval_email_content(doc, approval_level)
        notification_doc.document_type = "Permit"
        notification_doc.document_name = doc.name
        notification_doc.from_user = frappe.session.user
        
        # Send to each approver
        for approver in approvers:
            notification_doc.for_user = approver['email']
            notification_doc.insert(ignore_permissions=True)
            
            # Send email notification
            frappe.sendmail(
                recipients=[approver['email']],
                subject=f"🔔 Permit Approval Required: {doc.permit_title}",
                message=get_permit_approval_email_content(doc, approval_level),
                delayed=False
            )
        
        # Mark as processed
        doc._permit_notification_sent = True
        
        # Log the notification
        frappe.logger().info(f"Permit approval notifications sent for {doc.name} to {len(approvers)} approvers")
        
    except Exception as e:
        frappe.log_error(f"Failed to send permit approval notification: {str(e)}")

def permit_expiry_warning(doc, method=None):
    """
    Daily check for permits approaching expiry
    Sends warning notifications at 30, 14, 7, 3, and 1 days before expiry
    """
    
    try:
        # Get all active permits
        permits = frappe.get_all("Permit", 
                                filters={
                                    "approval_status": "Approved",
                                    "end_date": [">=", getdate()]
                                },
                                fields=["name", "permit_title", "end_date", "requested_by", "project_manager"])
        
        today = getdate()
        
        for permit in permits:
            days_to_expiry = date_diff(permit.end_date, today)
            
            # Send warnings at specific intervals
            if days_to_expiry in [30, 14, 7, 3, 1]:
                send_expiry_warning(permit, days_to_expiry)
            elif days_to_expiry == 0:
                send_expiry_alert(permit)
            elif days_to_expiry < 0:
                send_expired_alert(permit, abs(days_to_expiry))
        
    except Exception as e:
        frappe.log_error(f"Failed to check permit expiry warnings: {str(e)}")

def send_expiry_warning(permit_data, days_to_expiry):
    """Send permit expiry warning notification"""
    
    try:
        permit_doc = frappe.get_doc("Permit", permit_data.name)
        
        # Determine urgency level
        if days_to_expiry <= 3:
            urgency = "CRITICAL"
            urgency_icon = "🚨"
        elif days_to_expiry <= 7:
            urgency = "HIGH"
            urgency_icon = "⚠️"
        else:
            urgency = "MEDIUM"
            urgency_icon = "📅"
        
        subject = f"{urgency_icon} Permit Expiry Warning: {permit_doc.permit_title} ({days_to_expiry} days)"
        
        message = f"""
Dear {get_fullname(permit_doc.requested_by)},

{urgency_icon} **{urgency} PRIORITY: Permit Expiry Warning**

Your permit "{permit_doc.permit_title}" (#{permit_doc.name}) will expire in **{days_to_expiry} days**.

**Permit Details:**
- Project: {permit_doc.project_name or 'N/A'}
- Type: {permit_doc.permit_type}
- Expiry Date: {frappe.utils.formatdate(permit_doc.end_date)}
- Current Status: {permit_doc.approval_status}

**Required Actions:**
{"🚨 **IMMEDIATE ACTION REQUIRED**" if days_to_expiry <= 3 else "📋 Please plan for permit renewal or extension"}

1. **Assess Work Status**: Determine if work will be completed before expiry
2. **Apply for Extension**: If needed, submit extension request immediately
3. **Contact Regulatory Team**: For guidance on renewal process
4. **Plan Work Stoppage**: Ensure all work stops if permit expires

**Important Reminders:**
- Work must cease immediately if permit expires
- Fines and penalties may apply for non-compliance
- Extension requests require 5-10 business days for processing

**View Permit:** {frappe.utils.get_url()}/app/permit/{permit_doc.name}

Best regards,
Compliance Monitoring System
        """
        
        # Send to multiple recipients
        recipients = [permit_doc.requested_by]
        if permit_doc.project_manager:
            recipients.append(permit_doc.project_manager)
        
        # Add compliance team for critical warnings
        if days_to_expiry <= 7:
            compliance_users = frappe.get_all("Has Role", 
                                            filters={"role": "Permit Manager"},
                                            fields=["parent"])
            recipients.extend([user.parent for user in compliance_users])
        
        frappe.sendmail(
            recipients=list(set(recipients)),  # Remove duplicates
            subject=subject,
            message=message,
            delayed=False
        )
        
        # Create system notification
        for user in recipients:
            create_system_notification(user, subject, message, permit_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Failed to send expiry warning for permit {permit_data.name}: {str(e)}")

def send_expiry_alert(permit_data):
    """Send alert for permit expiring today"""
    
    try:
        permit_doc = frappe.get_doc("Permit", permit_data.name)
        
        subject = f"🚨 URGENT: Permit Expires TODAY - {permit_doc.permit_title}"
        
        message = f"""
🚨 **CRITICAL ALERT: PERMIT EXPIRES TODAY**

Permit "{permit_doc.permit_title}" (#{permit_doc.name}) **EXPIRES TODAY**.

**IMMEDIATE ACTIONS REQUIRED:**
1. 🛑 **STOP ALL WORK** related to this permit immediately
2. 🔒 Secure the work site
3. 📞 Contact regulatory affairs team immediately
4. 📋 Submit emergency extension request if work is incomplete
5. 📝 Document current work status

**Permit Details:**
- Project: {permit_doc.project_name or 'N/A'}
- Type: {permit_doc.permit_type}
- Expiry Date: {frappe.utils.formatdate(permit_doc.end_date)} (TODAY)

**Emergency Contacts:**
- Regulatory Affairs: permits@company.com
- Emergency Line: (555) 123-4567

**Legal Notice:**
Continuing work without valid permits may result in:
- Legal penalties and fines
- Project shutdown orders
- Criminal charges for violations

**View Permit:** {frappe.utils.get_url()}/app/permit/{permit_doc.name}

This is an automated critical alert.

Compliance Monitoring System
        """
        
        # Send to all stakeholders
        recipients = [permit_doc.requested_by]
        if permit_doc.project_manager:
            recipients.append(permit_doc.project_manager)
        
        # Add all permit managers and system managers
        permit_managers = frappe.get_all("Has Role", 
                                       filters={"role": ["in", ["Permit Manager", "System Manager"]]},
                                       fields=["parent"])
        recipients.extend([user.parent for user in permit_managers])
        
        frappe.sendmail(
            recipients=list(set(recipients)),
            subject=subject,
            message=message,
            delayed=False
        )
        
        # Create high-priority system notifications
        for user in recipients:
            create_system_notification(user, subject, message, permit_doc.name, priority="High")
        
    except Exception as e:
        frappe.log_error(f"Failed to send expiry alert for permit {permit_data.name}: {str(e)}")

def determine_approval_level(permit_doc):
    """Determine approval level based on permit criteria"""
    
    approval_level = "standard"
    
    # High-value permits require manager approval
    if permit_doc.permit_fee and permit_doc.permit_fee > 5000:
        approval_level = "manager"
    
    # Critical permits require manager approval
    if permit_doc.urgency == "Critical":
        approval_level = "manager"
    
    # Environmental permits require special approval
    if permit_doc.permit_type in ["Environmental", "Environmental Impact", "Wetlands"]:
        approval_level = "environmental"
    
    # Major construction permits require manager approval
    if permit_doc.permit_type in ["Major Construction", "Highway Access", "Utility Crossing"]:
        approval_level = "manager"
    
    return approval_level

def get_approvers_for_permit(permit_doc, approval_level):
    """Get list of approvers based on permit and approval level"""
    
    approvers = []
    
    try:
        if approval_level == "standard":
            # Standard permits: Permit reviewers
            reviewers = frappe.get_all("Has Role", 
                                     filters={"role": "Permit Reviewer"},
                                     fields=["parent"])
            for reviewer in reviewers:
                user_doc = frappe.get_doc("User", reviewer.parent)
                if user_doc.enabled:
                    approvers.append({
                        "email": user_doc.name,
                        "full_name": user_doc.full_name,
                        "role": "Permit Reviewer"
                    })
        
        elif approval_level == "manager":
            # Manager approval required
            managers = frappe.get_all("Has Role", 
                                    filters={"role": "Permit Manager"},
                                    fields=["parent"])
            for manager in managers:
                user_doc = frappe.get_doc("User", manager.parent)
                if user_doc.enabled:
                    approvers.append({
                        "email": user_doc.name,
                        "full_name": user_doc.full_name,
                        "role": "Permit Manager"
                    })
        
        elif approval_level == "environmental":
            # Environmental specialists
            specialists = frappe.get_all("Has Role", 
                                       filters={"role": "Environmental Specialist"},
                                       fields=["parent"])
            for specialist in specialists:
                user_doc = frappe.get_doc("User", specialist.parent)
                if user_doc.enabled:
                    approvers.append({
                        "email": user_doc.name,
                        "full_name": user_doc.full_name,
                        "role": "Environmental Specialist"
                    })
        
        # Always include project manager if specified
        if permit_doc.project_manager:
            pm_doc = frappe.get_doc("User", permit_doc.project_manager)
            if pm_doc.enabled:
                approvers.append({
                    "email": pm_doc.name,
                    "full_name": pm_doc.full_name,
                    "role": "Project Manager"
                })
        
    except Exception as e:
        frappe.log_error(f"Failed to get approvers for permit {permit_doc.name}: {str(e)}")
    
    return approvers

def get_permit_approval_email_content(permit_doc, approval_level):
    """Generate email content for permit approval request"""
    
    urgency_indicators = {
        "Critical": "🚨 CRITICAL",
        "High": "⚠️ HIGH",
        "Normal": "📋 NORMAL",
        "Low": "📝 LOW"
    }
    
    urgency = urgency_indicators.get(permit_doc.urgency, "📋 NORMAL")
    
    content = f"""
Dear Approver,

{urgency} PRIORITY: Permit approval is required for the following application:

**Permit Application Details:**
- **Title:** {permit_doc.permit_title}
- **Permit ID:** {permit_doc.name}
- **Project:** {permit_doc.project_name or 'N/A'}
- **Type:** {permit_doc.permit_type}
- **Urgency:** {permit_doc.urgency}
- **Requested By:** {get_fullname(permit_doc.requested_by)}
- **Request Date:** {frappe.utils.formatdate(permit_doc.creation)}

**Work Schedule:**
- **Start Date:** {frappe.utils.formatdate(permit_doc.start_date)}
- **End Date:** {frappe.utils.formatdate(permit_doc.end_date)}
- **Duration:** {date_diff(permit_doc.end_date, permit_doc.start_date)} days

**Financial Information:**
- **Permit Fee:** ${permit_doc.permit_fee:,.2f if permit_doc.permit_fee else 0}
- **Approval Level:** {approval_level.title()}

**Project Description:**
{permit_doc.description or 'No description provided'}

**Location Details:**
{permit_doc.location_details or 'No location details provided'}

**Special Requirements:**
{permit_doc.application_details or 'No special requirements'}

**Required Actions:**
1. 🔍 Review all permit details and supporting documents
2. ✅ Verify compliance with regulatory requirements
3. 📋 Check for any missing information or documentation
4. 🎯 Make approval decision (Approve/Reject/Request Additional Info)
5. 📝 Add comments or feedback as needed

**Important Notes:**
{"🚨 This is a CRITICAL priority permit requiring immediate attention." if permit_doc.urgency == 'Critical' else ""}
{"💰 This permit requires manager approval due to high fee amount." if permit_doc.permit_fee and permit_doc.permit_fee > 5000 else ""}

**Review Deadline:** 
{frappe.utils.formatdate(add_days(getdate(), 5 if permit_doc.urgency == 'Critical' else 10))}

**Access Permit:**
{frappe.utils.get_url()}/app/permit/{permit_doc.name}

Please review and take appropriate action at your earliest convenience.

Best regards,
Permit Management System
    """
    
    return content

def create_system_notification(user, subject, message, reference_doc, priority="Medium"):
    """Create system notification for user"""
    
    try:
        notification = frappe.new_doc("Notification Log")
        notification.for_user = user
        notification.subject = subject
        notification.email_content = message
        notification.document_type = "Permit"
        notification.document_name = reference_doc
        notification.read = 0
        notification.insert(ignore_permissions=True)
        
    except Exception as e:
        frappe.log_error(f"Failed to create system notification: {str(e)}")

def auto_expire_permits():
    """
    Scheduled function to automatically expire permits
    Runs daily to check and update expired permits
    """
    
    try:
        # Find permits that should be expired
        expired_permits = frappe.get_all("Permit",
                                       filters={
                                           "approval_status": "Approved",
                                           "end_date": ["<", getdate()]
                                       },
                                       fields=["name", "permit_title", "end_date"])
        
        for permit_data in expired_permits:
            permit_doc = frappe.get_doc("Permit", permit_data.name)
            
            # Update status to expired
            permit_doc.approval_status = "Expired"
            permit_doc.status = "Expired"
            permit_doc.save(ignore_permissions=True)
            
            # Send expiry notification
            send_expired_alert(permit_data, date_diff(getdate(), permit_data.end_date))
        
        if expired_permits:
            frappe.logger().info(f"Auto-expired {len(expired_permits)} permits")
        
    except Exception as e:
        frappe.log_error(f"Failed to auto-expire permits: {str(e)}")

def send_expired_alert(permit_data, days_expired):
    """Send alert for expired permit"""
    
    try:
        permit_doc = frappe.get_doc("Permit", permit_data.name)
        
        subject = f"🚨 PERMIT EXPIRED: {permit_doc.permit_title} ({days_expired} days ago)"
        
        message = f"""
🚨 **CRITICAL ALERT: PERMIT HAS EXPIRED**

Permit "{permit_doc.permit_title}" (#{permit_doc.name}) expired **{days_expired} days ago**.

**COMPLIANCE VIOLATION ALERT:**
This permit expired on {frappe.utils.formatdate(permit_doc.end_date)}

**REQUIRED IMMEDIATE ACTIONS:**
1. 🛑 **CEASE ALL WORK** immediately if not already stopped
2. 🔒 Secure and barricade work area
3. 📞 Contact legal and compliance teams
4. 📋 Document all work completed under expired permit
5. 🔄 Apply for new permit or emergency authorization

**Legal Implications:**
- Continuing work without valid permits is illegal
- Fines and penalties are being assessed
- Criminal charges may apply for violations
- Project may face shutdown orders

**Emergency Response:**
- Legal Team: legal@company.com
- Compliance: compliance@company.com
- Emergency: (555) 911-HELP

**View Permit:** {frappe.utils.get_url()}/app/permit/{permit_doc.name}

This is an automated compliance alert.

Compliance Monitoring System
        """
        
        # Send to all relevant parties
        recipients = [permit_doc.requested_by]
        if permit_doc.project_manager:
            recipients.append(permit_doc.project_manager)
        
        # Add compliance and legal teams
        compliance_roles = ["Permit Manager", "System Manager", "Legal Team"]
        for role in compliance_roles:
            role_users = frappe.get_all("Has Role", 
                                      filters={"role": role},
                                      fields=["parent"])
            recipients.extend([user.parent for user in role_users])
        
        frappe.sendmail(
            recipients=list(set(recipients)),
            subject=subject,
            message=message,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Failed to send expired alert for permit {permit_data.name}: {str(e)}")


