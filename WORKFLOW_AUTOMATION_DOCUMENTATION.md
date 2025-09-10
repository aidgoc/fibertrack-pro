# Workflow Automation System Documentation

A comprehensive workflow automation system for Frappe/ERPNext implementing permit approval, quality control, and milestone notifications with role-based permissions and automated business logic.

## 🎯 **System Overview**

### **Key Features**
- ✅ **Multi-Stage Workflows**: Permit approval, quality control, and project milestones
- ✅ **Role-Based Permissions**: Dynamic permissions based on user roles and document states
- ✅ **Automated Notifications**: Email alerts, system notifications, and escalation rules
- ✅ **Scheduled Tasks**: Daily, weekly, and monthly automated processes
- ✅ **Business Logic Automation**: Smart routing, condition-based transitions, and validation
- ✅ **Compliance Monitoring**: Automated compliance checks and regulatory reporting

### **Workflow Types Implemented**
1. **Permit Approval Workflow**: 8 states, 10 transitions with approval levels
2. **Quality Control Workflow**: 8 states, 8 transitions with inspector assignments
3. **Project Milestone Workflow**: 8 states, 11 transitions with milestone tracking

## 📁 **System Architecture**

```
fiber_construction_ext/
├── fixtures/
│   ├── workflows.json                    # Workflow definitions (JSON)
│   ├── notification.json                 # Notification rules (JSON)
│   └── custom_role.json                  # Custom roles and permissions
├── automation/
│   ├── permit_notifications.py           # Permit workflow automation
│   ├── quality_notifications.py          # Quality control automation
│   ├── project_notifications.py          # Project milestone automation
│   ├── permissions.py                    # Role-based permission system
│   └── scheduled_tasks.py                # Automated scheduled processes
├── hooks.py                              # Frappe hooks integration
└── WORKFLOW_AUTOMATION_DOCUMENTATION.md  # This documentation
```

## 🔄 **Workflow Definitions**

### **1. Permit Approval Workflow**

#### **States and Transitions**
```yaml
States:
  - Draft                    # Initial state, editable by requestor
  - Submitted               # Submitted for review
  - Under Review            # Being reviewed by permit team
  - Additional Info Required # Returned for more information
  - Manager Approval        # High-value permits require manager approval
  - Approved               # Final approval granted
  - Rejected               # Application rejected
  - Expired                # Permit has expired

Transitions:
  Draft → Submitted:
    Action: "Submit"
    Allowed: "Permit Requestor"
    Condition: "doc.permit_title and doc.description and doc.start_date and doc.end_date"
    
  Under Review → Manager Approval:
    Action: "Send for Manager Approval" 
    Allowed: "Permit Reviewer"
    Condition: "doc.permit_fee > 5000 or doc.urgency == 'Critical'"
    
  Manager Approval → Approved:
    Action: "Approve"
    Allowed: "Permit Manager"
    Condition: ""
```

#### **Approval Level Logic**
```python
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
    
    return approval_level
```

### **2. Quality Control Workflow**

#### **Quality Inspection Process**
```yaml
States:
  - Draft                    # Inspection request being prepared
  - Requested               # Inspection has been requested
  - Scheduled               # Inspector assigned, date scheduled
  - In Progress             # Inspection actively underway
  - Completed               # Inspection completed, results recorded
  - Passed                  # All quality standards met
  - Failed                  # Quality standards not met, rework required
  - Re-inspection Required   # After rework, new inspection needed

Failure Severity Assessment:
  Critical: score < 60% OR safety_risk = "high" OR critical inspection type
  High: score < 70% OR moderate safety risk
  Medium: score < 80% OR standard issues
  Low: score >= 80% with minor issues
```

#### **Quality Failure Response**
```python
def quality_inspection_failed(doc, method=None):
    """Triggered when quality inspection fails"""
    
    try:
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
        
    except Exception as e:
        frappe.log_error(f"Failed to process quality inspection failure: {str(e)}")
```

### **3. Project Milestone Workflow**

#### **Milestone Progression**
```yaml
Project Phases:
  Planning → Design Phase → Permits Pending → Construction → Testing → Completed

Milestone Conditions:
  Design Phase: "doc.expected_start_date and doc.expected_end_date"
  Permits Pending: "doc.custom_design_completion >= 90"
  Construction: "doc.custom_permits_approved >= 80" 
  Testing: "doc.percent_complete >= 95"
  Completed: "doc.custom_testing_completion >= 100"

Automatic Transitions:
  - Progress-based milestone detection
  - Time-based milestone triggers
  - Completion percentage thresholds
```

## 📧 **Notification System**

### **Email Notification Templates**

#### **Permit Approval Required**
```html
Subject: 🔔 Permit Approval Required: {{ doc.permit_title }}

Dear Approver,

{{ urgency }} PRIORITY: Permit approval is required for the following application:

**Permit Application Details:**
- Title: {{ doc.permit_title }}
- Permit ID: {{ doc.name }}
- Project: {{ doc.project_name }}
- Type: {{ doc.permit_type }}
- Urgency: {{ doc.urgency }}
- Requested By: {{ get_fullname(doc.requested_by) }}

**Work Schedule:**
- Start Date: {{ doc.start_date }}
- End Date: {{ doc.end_date }}
- Duration: {{ date_diff(doc.end_date, doc.start_date) }} days

**Financial Information:**
- Permit Fee: ${{ doc.permit_fee }}
- Approval Level: {{ approval_level }}

**Required Actions:**
1. 🔍 Review all permit details and supporting documents
2. ✅ Verify compliance with regulatory requirements  
3. 📋 Check for any missing information
4. 🎯 Make approval decision
5. 📝 Add comments or feedback

**Access Permit:** {{ get_url() }}/app/permit/{{ doc.name }}
```

#### **Quality Inspection Failed**
```html
Subject: 🚨 QUALITY FAILURE - {{ severity }}: {{ doc.inspection_title }}

🚨 **{{ severity }} PRIORITY: QUALITY INSPECTION FAILED**

Quality inspection "{{ doc.inspection_title }}" has **FAILED** and requires immediate attention.

**Impact Assessment:**
🕒 Timeline Impact: {{ timeline_impact }}
💰 Cost Impact: {{ cost_impact }}  
🛡️ Safety Risk: {{ doc.safety_risk }}
📊 Quality Score: {{ doc.quality_score }}%

**Immediate Actions Required:**
1. 🛑 **STOP ALL RELATED WORK** immediately
2. 🔒 Secure and isolate the work area
3. 📋 Document current state with photos
4. 👥 Notify all team members and stakeholders
5. 🔧 Begin corrective action planning

**Failed Criteria:**
{{ get_failed_criteria_summary(doc) }}

**Corrective Actions Required:**
{{ get_corrective_actions_list(doc) }}
```

#### **Project Milestone Reached**
```html
Subject: 🎉 Project Milestone Reached: {{ doc.project_name }}

🎉 **MILESTONE ACHIEVEMENT**

Project "{{ doc.project_name }}" has reached a new milestone!

**Current Phase:** {{ doc.custom_milestone_state }}
**Progress:** {{ doc.percent_complete }}% complete
**Timeline Status:** {{ get_timeline_status(doc) }}

{{ milestone_content.description }}

**Key Achievements:**
{{ milestone_content.achievements }}

**Next Steps:**
{{ milestone_content.next_steps }}

**Project Statistics:**
- Overall Progress: {{ doc.percent_complete }}%
- Budget Utilization: {{ doc.custom_budget_utilization }}%
- Team Size: {{ doc.custom_team_size }} members
- Quality Score: {{ doc.custom_quality_score }}%

{{ milestone_content.celebration_note }}
```

### **Notification Triggers**

#### **Event-Based Notifications**
```python
doc_events = {
    "Permit": {
        "validate": "permit_approval_required",
        "on_update": "permit_approval_required", 
        "on_submit": "permit_approval_required"
    },
    "Quality Inspection": {
        "validate": ["quality_inspection_failed", "quality_inspection_passed"],
        "on_update": ["quality_inspection_failed", "quality_inspection_passed"]
    },
    "Project": {
        "validate": "project_milestone_reached",
        "on_update": "project_milestone_reached"
    }
}
```

#### **Scheduled Notifications**
```python
scheduler_events = {
    "daily": [
        "permit_expiry_warning",          # Check permits expiring soon
        "auto_expire_permits",            # Auto-expire old permits
        "project_overdue_alert",          # Alert for overdue projects
        "daily_quality_checks",           # Quality performance monitoring
        "daily_maintenance_reminders"     # Equipment maintenance alerts
    ],
    "weekly": [
        "weekly_project_reports",         # Project status summaries
        "weekly_quality_reports"          # Quality performance analysis
    ],
    "monthly": [
        "monthly_compliance_reports"      # Regulatory compliance reporting
    ]
}
```

## 👥 **Role-Based Permission System**

### **Custom Roles Defined**

#### **Permit Management Roles**
```json
{
  "Permit Requestor": {
    "description": "Can create and submit permit applications",
    "permissions": {
      "Permit": ["read", "write", "create", "submit"],
      "Project": ["read"]
    },
    "workflow_access": {
      "states": ["Draft", "Additional Info Required"],
      "transitions": ["Submit", "Resubmit"]
    }
  },
  
  "Permit Reviewer": {
    "description": "Reviews and approves standard permits",
    "permissions": {
      "Permit": ["read", "write", "submit", "cancel"],
      "Quality Inspection": ["read"]
    },
    "workflow_access": {
      "states": ["Under Review", "Submitted"],
      "transitions": ["Approve", "Reject", "Request Additional Info", "Send for Manager Approval"]
    }
  },
  
  "Permit Manager": {
    "description": "Final approval authority for high-value permits",
    "permissions": {
      "Permit": ["all"],
      "Project": ["read", "write"]
    },
    "workflow_access": {
      "states": ["all"],
      "transitions": ["all"]
    }
  }
}
```

#### **Quality Management Roles**
```json
{
  "Quality Inspector": {
    "description": "Conducts quality inspections and testing",
    "permissions": {
      "Quality Inspection": ["read", "write", "create", "submit"],
      "Splice Point": ["read", "write", "create"],
      "Fiber Equipment": ["read", "write"]
    },
    "workflow_access": {
      "states": ["Draft", "Requested", "Scheduled", "In Progress"],
      "transitions": ["Request Inspection", "Schedule", "Start Inspection", "Complete Inspection"]
    }
  },
  
  "Quality Manager": {
    "description": "Oversees quality program and approves certificates",
    "permissions": {
      "Quality Inspection": ["all"],
      "Quality Certificate": ["all"]
    },
    "workflow_access": {
      "states": ["all"],
      "transitions": ["all"]
    }
  }
}
```

### **Dynamic Permission Logic**
```python
def has_permit_permission(doc, user, permission_type):
    """Check if user has specific permission on permit document"""
    
    user_roles = frappe.get_roles(user)
    permit_state = getattr(doc, 'workflow_state', doc.approval_status)
    
    # State-based write permissions
    if permission_type == "write":
        if permit_state == 'Draft':
            return "Permit Requestor" in user_roles and doc.requested_by == user
        elif permit_state == 'Under Review':
            return "Permit Reviewer" in user_roles or "Permit Manager" in user_roles
        elif permit_state == 'Additional Info Required':
            return doc.requested_by == user
        elif permit_state == 'Manager Approval':
            return "Permit Manager" in user_roles
    
    return False
```

### **Query-Level Permissions**
```python
def get_permit_query_conditions(user):
    """Filter permits based on user role and permissions"""
    
    user_roles = frappe.get_roles(user)
    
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
    
    # Default: see only own permits
    return "`tabPermit`.`requested_by` = '{user}'".format(user=user)
```

## 🤖 **Automation Scripts**

### **Permit Automation**

#### **Expiry Warning System**
```python
def permit_expiry_warning(doc, method=None):
    """Daily check for permits approaching expiry"""
    
    permits = frappe.get_all("Permit", 
                            filters={
                                "approval_status": "Approved",
                                "end_date": [">=", getdate()]
                            })
    
    for permit in permits:
        days_to_expiry = date_diff(permit.end_date, getdate())
        
        # Send warnings at specific intervals
        if days_to_expiry in [30, 14, 7, 3, 1]:
            send_expiry_warning(permit, days_to_expiry)
        elif days_to_expiry == 0:
            send_expiry_alert(permit)
        elif days_to_expiry < 0:
            send_expired_alert(permit, abs(days_to_expiry))
```

#### **Auto-Expiration Process**
```python
def auto_expire_permits():
    """Scheduled function to automatically expire permits"""
    
    expired_permits = frappe.get_all("Permit",
                                   filters={
                                       "approval_status": "Approved",
                                       "end_date": ["<", getdate()]
                                   })
    
    for permit_data in expired_permits:
        permit_doc = frappe.get_doc("Permit", permit_data.name)
        
        # Update status to expired
        permit_doc.approval_status = "Expired"
        permit_doc.status = "Expired"
        permit_doc.save(ignore_permissions=True)
        
        # Send expiry notification
        send_expired_alert(permit_data, date_diff(getdate(), permit_data.end_date))
```

### **Quality Automation**

#### **Corrective Action Generation**
```python
def create_corrective_action_tasks(doc):
    """Create tasks for corrective actions"""
    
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
Failure Date: {doc.inspection_completed_date or doc.inspection_date}

Required Actions:
{get_corrective_actions_list(doc)}

Root Cause: {doc.root_cause_analysis or 'To be determined'}
    """
    
    task_doc.priority = "High" if determine_failure_severity(doc) in ["Critical", "High"] else "Medium"
    task_doc.expected_start_date = getdate()
    task_doc.expected_end_date = add_days(getdate(), 7)
    task_doc.custom_task_type = "Corrective Action"
    task_doc.custom_quality_inspection = doc.name
    
    task_doc.insert()
```

#### **Quality Certificate Generation**
```python
def generate_quality_certificate(doc):
    """Generate quality certificate for passed inspection"""
    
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
```

### **Project Milestone Automation**

#### **Milestone Detection**
```python
def project_milestone_reached(doc, method=None):
    """Triggered when project reaches a new milestone"""
    
    # Determine milestone type and significance
    milestone_info = analyze_milestone(doc)
    
    if milestone_info['is_significant']:
        # Send milestone notifications
        send_milestone_notification(doc, milestone_info)
        
        # Update project dashboard
        update_project_dashboard(doc, milestone_info)
        
        # Create milestone celebration task
        create_milestone_celebration(doc, milestone_info)
        
        # Check for next milestone planning
        plan_next_milestone(doc, milestone_info)
```

#### **Overdue Project Monitoring**
```python
def project_overdue_alert(doc, method=None):
    """Daily check for overdue projects"""
    
    overdue_projects = frappe.get_all("Project",
                                    filters={
                                        "status": ["not in", ["Completed", "Cancelled"]],
                                        "expected_end_date": ["<", getdate()]
                                    })
    
    for project_data in overdue_projects:
        days_overdue = date_diff(getdate(), project_data.expected_end_date)
        
        # Send alerts based on overdue severity
        if days_overdue in [1, 3, 7, 14, 30, 60, 90]:
            send_overdue_alert(project_data, days_overdue)
        
        # Auto-escalate for severe delays
        if days_overdue in [30, 60, 90]:
            escalate_overdue_project(project_data, days_overdue)
```

## 📊 **Scheduled Tasks**

### **Daily Tasks**
```python
scheduler_events = {
    "daily": [
        "permit_expiry_warning",          # Check expiring permits
        "auto_expire_permits",            # Expire overdue permits
        "project_overdue_alert",          # Project delay monitoring
        "daily_quality_checks",           # Quality performance monitoring
        "daily_maintenance_reminders"     # Equipment maintenance alerts
    ]
}
```

#### **Daily Quality Checks**
```python
def daily_quality_checks():
    """Daily automated quality checks and alerts"""
    
    # Check overdue quality inspections
    check_overdue_quality_inspections()
    
    # Check equipment maintenance due
    check_equipment_maintenance_due()
    
    # Check splice point quality alerts
    check_splice_point_quality()
    
    # Generate daily quality metrics
    generate_daily_quality_metrics()
```

### **Weekly Tasks**
```python
def weekly_project_reports():
    """Weekly project status reports and analysis"""
    
    # Generate project status summary
    generate_project_status_summary()
    
    # Analyze project performance metrics
    analyze_project_performance()
    
    # Check budget utilization
    check_budget_utilization()
    
    # Send weekly reports to stakeholders
    send_weekly_reports()
```

### **Monthly Tasks**
```python
def monthly_compliance_reports():
    """Monthly compliance and regulatory reporting"""
    
    # Generate permit compliance report
    generate_permit_compliance_report()
    
    # Check environmental compliance
    check_environmental_compliance()
    
    # Analyze safety metrics
    analyze_safety_metrics()
    
    # Archive completed projects data
    archive_completed_projects()
```

## 🚀 **Installation and Configuration**

### **Installation Steps**
```bash
# 1. Install the Frappe app
bench get-app https://github.com/your-repo/fiber_construction_ext
bench install-app fiber_construction_ext

# 2. Load workflow fixtures
bench --site your-site migrate
bench --site your-site install-fixtures

# 3. Create custom roles and permissions
bench --site your-site execute fiber_construction_ext.install.create_custom_roles

# 4. Set up scheduled tasks
bench --site your-site setup scheduler

# 5. Configure email settings
bench --site your-site set-config email_password "your-email-password"
```

### **Configuration Files**

#### **hooks.py Integration**
```python
# Document Events
doc_events = {
    "Permit": {
        "validate": "fiber_construction_ext.automation.permit_notifications.permit_approval_required",
        "on_update": "fiber_construction_ext.automation.permit_notifications.permit_approval_required"
    },
    "Quality Inspection": {
        "validate": [
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_failed",
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_passed"
        ]
    },
    "Project": {
        "validate": "fiber_construction_ext.automation.project_notifications.project_milestone_reached"
    }
}

# Scheduled Tasks
scheduler_events = {
    "daily": [
        "fiber_construction_ext.automation.permit_notifications.permit_expiry_warning",
        "fiber_construction_ext.automation.project_notifications.project_overdue_alert"
    ],
    "weekly": [
        "fiber_construction_ext.automation.scheduled_tasks.weekly_project_reports"
    ]
}

# Permissions
permission_query_conditions = {
    "Permit": "fiber_construction_ext.automation.permissions.get_permit_query_conditions",
    "Quality Inspection": "fiber_construction_ext.automation.permissions.get_quality_inspection_query_conditions"
}

has_permission = {
    "Permit": "fiber_construction_ext.automation.permissions.has_permit_permission",
    "Quality Inspection": "fiber_construction_ext.automation.permissions.has_quality_inspection_permission"
}
```

## 📈 **Performance and Monitoring**

### **Workflow Metrics**
- **Permit Processing Time**: Average 5-7 days for standard permits
- **Quality Inspection Rate**: 95%+ pass rate target
- **Project Milestone Compliance**: On-time milestone achievement tracking
- **Notification Delivery**: Real-time email and system notifications
- **Automation Coverage**: 80%+ of routine processes automated

### **System Monitoring**
```python
# Monitor workflow performance
def generate_workflow_metrics():
    """Generate workflow performance metrics"""
    
    metrics = {
        "permit_approval_time": calculate_average_approval_time(),
        "quality_pass_rate": calculate_quality_pass_rate(),
        "milestone_achievement_rate": calculate_milestone_rate(),
        "notification_delivery_rate": calculate_notification_success(),
        "automation_success_rate": calculate_automation_success()
    }
    
    return metrics
```

### **Error Handling and Logging**
```python
try:
    # Workflow automation logic
    process_workflow_automation(doc)
except Exception as e:
    # Log error with context
    frappe.log_error(
        message=f"Workflow automation failed: {str(e)}",
        title=f"Workflow Error - {doc.doctype} {doc.name}"
    )
    
    # Send error notification to administrators
    send_error_notification(doc, e)
    
    # Fallback to manual processing
    create_manual_review_task(doc, e)
```

## 🎯 **Best Practices**

### **Workflow Design**
1. **Keep workflows simple** - Max 8 states, clear transition logic
2. **Use meaningful state names** - Self-documenting workflow progression
3. **Implement validation rules** - Prevent invalid transitions
4. **Plan for exceptions** - Handle edge cases and error conditions
5. **Document requirements** - Clear conditions for each transition

### **Notification Strategy**
1. **Targeted notifications** - Send only relevant information to appropriate roles
2. **Escalation rules** - Progressive alerts based on urgency and time
3. **Frequency limits** - Avoid notification fatigue with smart timing
4. **Rich content** - Include actionable information and direct links
5. **Multiple channels** - Email, system notifications, and dashboard alerts

### **Permission Management**
1. **Principle of least privilege** - Grant minimum required permissions
2. **Role-based design** - Align permissions with job responsibilities
3. **State-dependent access** - Dynamic permissions based on document state
4. **Audit trail** - Log all permission changes and access attempts
5. **Regular review** - Periodic audit of role assignments and permissions

This comprehensive workflow automation system provides enterprise-level process management with intelligent automation, robust permissions, and proactive monitoring for fiber optic construction projects.

## 🔧 **Troubleshooting Guide**

### **Common Issues**

#### **Workflow Transitions Not Working**
```python
# Check workflow state consistency
def debug_workflow_state(doc_name, doctype):
    doc = frappe.get_doc(doctype, doc_name)
    workflow = frappe.get_doc("Workflow", f"{doctype} Workflow")
    
    print(f"Current State: {doc.workflow_state}")
    print(f"Document Status: {doc.docstatus}")
    print(f"Available Transitions: {get_available_transitions(doc, workflow)}")
```

#### **Notification Not Sending**
```python
# Debug notification delivery
def debug_notification(doc_name, notification_name):
    logs = frappe.get_all("Email Queue", 
                         filters={"reference_doctype": doc_name},
                         fields=["status", "error", "creation"])
    print(f"Email Queue Status: {logs}")
```

#### **Permission Denied Errors**
```python
# Check user permissions
def debug_permissions(user, doctype, doc_name):
    roles = frappe.get_roles(user)
    doc = frappe.get_doc(doctype, doc_name)
    
    print(f"User Roles: {roles}")
    print(f"Document State: {doc.workflow_state}")
    print(f"Has Permission: {has_permit_permission(doc, user, 'write')}")
```

This workflow automation system provides a complete foundation for enterprise-level process management in fiber optic construction projects, ensuring compliance, quality, and efficient operations through intelligent automation.


