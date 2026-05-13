"""
Project Milestone Notification Automation
Handles automated notifications for project milestones and overdue alerts
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, date_diff, add_days, get_fullname, flt
from datetime import datetime, timedelta

def project_milestone_reached(doc, method=None):
    """
    Triggered when project reaches a new milestone
    Sends notifications and updates stakeholders
    """
    
    try:
        # Skip if already processed
        if hasattr(doc, '_milestone_notification_sent'):
            return
        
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
        
        # Mark as processed
        doc._milestone_notification_sent = True
        
    except Exception as e:
        frappe.log_error(f"Failed to process project milestone: {str(e)}")

def project_overdue_alert(doc, method=None):
    """
    Daily check for overdue projects
    Sends escalating alerts based on delay severity
    """
    
    try:
        # Get all active projects
        overdue_projects = frappe.get_all("Project",
                                        filters={
                                            "status": ["not in", ["Completed", "Cancelled"]],
                                            "expected_end_date": ["<", getdate()]
                                        },
                                        fields=["name", "project_name", "expected_end_date", 
                                               "project_manager", "percent_complete", "status"])
        
        for project_data in overdue_projects:
            days_overdue = date_diff(getdate(), project_data.expected_end_date)
            
            # Send alerts based on overdue severity
            if days_overdue in [1, 3, 7, 14, 30, 60, 90]:  # Escalating intervals
                send_overdue_alert(project_data, days_overdue)
            
            # Auto-escalate for severe delays
            if days_overdue in [30, 60, 90]:
                escalate_overdue_project(project_data, days_overdue)
        
    except Exception as e:
        frappe.log_error(f"Failed to check overdue projects: {str(e)}")

def send_milestone_notification(doc, milestone_info):
    """Send project milestone achievement notification"""
    
    try:
        milestone = milestone_info['milestone']
        
        # Get milestone-specific content
        milestone_content = get_milestone_content(milestone, doc)
        
        subject = f"🎉 Project Milestone Reached: {doc.project_name} - {milestone}"
        
        message = f"""
🎉 **MILESTONE ACHIEVEMENT**

Project "{doc.project_name}" (#{doc.name}) has successfully reached a significant milestone!

**Milestone Details:**
🎯 **Current Phase:** {milestone}
📊 **Progress:** {doc.percent_complete or 0}% complete
👤 **Project Manager:** {get_fullname(doc.project_manager) if doc.project_manager else 'N/A'}
📅 **Target End Date:** {frappe.utils.formatdate(doc.expected_end_date) if doc.expected_end_date else 'N/A'}
⏱️ **Timeline Status:** {get_timeline_status(doc)}

{milestone_content['description']}

**Key Achievements:**
{milestone_content['achievements']}

**Project Statistics:**
📈 **Overall Progress:** {doc.percent_complete or 0}%
💰 **Budget Utilization:** {doc.custom_budget_utilization or 'N/A'}%
👥 **Team Size:** {doc.custom_team_size or 'N/A'} members
🏆 **Quality Score:** {doc.custom_quality_score or 'N/A'}%

**Current Phase Status:**
{get_current_phase_status(doc, milestone)}

**Next Steps:**
{milestone_content['next_steps']}

**Timeline Outlook:**
{get_timeline_outlook(doc)}

**Team Recognition:**
🎊 Congratulations to the entire project team for this significant achievement!

**Stakeholder Actions:**
{milestone_content['stakeholder_actions']}

**Project Dashboard:** {frappe.utils.get_url()}/app/project/{doc.name}

**Performance Metrics:**
- On-time Delivery: {calculate_on_time_performance(doc)}
- Quality Standards: {get_quality_compliance(doc)}
- Budget Performance: {get_budget_performance(doc)}
- Team Satisfaction: {doc.custom_team_satisfaction or 'N/A'}%

{milestone_content['celebration_note']}

Keep up the excellent work!

Best regards,
Project Management Office
        """
        
        # Get milestone-specific recipients
        recipients = get_milestone_recipients(doc, milestone_info)
        
        # Send notifications
        frappe.sendmail(
            recipients=recipients,
            subject=subject,
            message=message,
            delayed=False
        )
        
        # Create system notifications
        for recipient in recipients:
            create_milestone_system_notification(recipient, subject, message, doc.name, "Medium")
        
        # Post to project timeline
        add_timeline_entry(doc, f"Milestone Reached: {milestone}", milestone_content['description'])
        
    except Exception as e:
        frappe.log_error(f"Failed to send milestone notification: {str(e)}")

def send_overdue_alert(project_data, days_overdue):
    """Send overdue project alert with escalating urgency"""
    
    try:
        project_doc = frappe.get_doc("Project", project_data.name)
        
        # Determine alert severity
        if days_overdue >= 90:
            severity = "CRITICAL"
            icon = "🚨"
            color = "#dc2626"
        elif days_overdue >= 30:
            severity = "HIGH"
            icon = "⚠️"
            color = "#ea580c"
        elif days_overdue >= 7:
            severity = "MEDIUM"
            icon = "⚠️"
            color = "#d97706"
        else:
            severity = "LOW"
            icon = "📅"
            color = "#059669"
        
        subject = f"{icon} Project Overdue Alert: {project_data.project_name} ({days_overdue} days)"
        
        message = f"""
{icon} **{severity} PRIORITY: PROJECT OVERDUE ALERT**

Project "{project_data.project_name}" (#{project_data.name}) is **{days_overdue} days overdue**.

**Project Status:**
📅 **Expected End Date:** {frappe.utils.formatdate(project_data.expected_end_date)}
📊 **Current Progress:** {project_data.percent_complete or 0}%
🔄 **Current Phase:** {project_doc.custom_milestone_state or project_data.status}
⏰ **Days Overdue:** {days_overdue}
🎯 **Project Manager:** {get_fullname(project_data.project_manager) if project_data.project_manager else 'N/A'}

**Delay Analysis:**
{get_delay_analysis(project_doc, days_overdue)}

**Impact Assessment:**
💰 **Financial Impact:** {calculate_delay_cost(project_doc, days_overdue)}
📈 **Schedule Impact:** {get_schedule_impact(project_doc, days_overdue)}
👥 **Resource Impact:** {get_resource_impact(project_doc)}
🏆 **Quality Risk:** {assess_quality_risk(project_doc, days_overdue)}

**Required Immediate Actions:**
{get_overdue_action_plan(days_overdue)}

**Root Cause Analysis:**
{get_delay_root_causes(project_doc)}

**Recovery Plan:**
{get_recovery_plan(project_doc, days_overdue)}

{"🚨 **EXECUTIVE ESCALATION**: This project has been escalated to senior management due to severe delay." if days_overdue >= 30 else ""}

**Escalation Timeline:**
{get_escalation_timeline(days_overdue)}

**Support Resources Available:**
- 📞 Project Recovery Team: recovery@company.com
- 💼 Resource Allocation: resources@company.com
- 🔧 Technical Support: support@company.com
- 📊 PMO Assistance: pmo@company.com

**Performance Improvement Plan:**
{get_performance_improvement_plan(project_doc)}

**View Project:** {frappe.utils.get_url()}/app/project/{project_data.name}

**⚠️ URGENT:** Immediate action required to address this delay and prevent further schedule slippage.

Project Monitoring System
        """
        
        # Get escalated recipients based on delay severity
        recipients = get_overdue_recipients(project_doc, days_overdue)
        
        # Send email alerts
        frappe.sendmail(
            recipients=recipients,
            subject=subject,
            message=message,
            delayed=False
        )
        
        # Create high-priority system notifications
        for recipient in recipients:
            create_milestone_system_notification(recipient, subject, message, project_data.name, "High")
        
    except Exception as e:
        frappe.log_error(f"Failed to send overdue alert for project {project_data.name}: {str(e)}")

def analyze_milestone(doc):
    """Analyze project milestone significance and type"""
    
    milestone_info = {
        'milestone': doc.custom_milestone_state or doc.status,
        'is_significant': False,
        'type': 'progress',
        'impact': 'medium'
    }
    
    try:
        current_state = doc.custom_milestone_state or doc.status
        progress = doc.percent_complete or 0
        
        # Define significant milestones
        significant_milestones = [
            'Design Phase',
            'Permits Pending', 
            'Construction',
            'Testing',
            'Completed'
        ]
        
        # Check if current state is significant
        if current_state in significant_milestones:
            milestone_info['is_significant'] = True
            milestone_info['type'] = 'milestone'
        
        # Check progress-based milestones
        progress_milestones = [25, 50, 75, 90, 100]
        if any(abs(progress - milestone) < 5 for milestone in progress_milestones):
            milestone_info['is_significant'] = True
            milestone_info['type'] = 'progress'
        
        # Determine impact level
        if current_state in ['Completed', 'Testing'] or progress >= 90:
            milestone_info['impact'] = 'high'
        elif current_state in ['Construction', 'Permits Pending'] or progress >= 50:
            milestone_info['impact'] = 'medium'
        else:
            milestone_info['impact'] = 'low'
        
    except Exception as e:
        frappe.log_error(f"Failed to analyze milestone: {str(e)}")
    
    return milestone_info

def get_milestone_content(milestone, doc):
    """Get milestone-specific content and messaging"""
    
    content_templates = {
        'Design Phase': {
            'description': """
**Design Phase Milestone Achieved! 🎨**

The project has successfully transitioned into the detailed design and engineering phase. This critical milestone marks the completion of initial planning and the beginning of technical development.
            """,
            'achievements': """
✅ Project scope and requirements finalized
✅ Initial planning phase completed successfully  
✅ Stakeholder alignment achieved
✅ Resource allocation confirmed
✅ Risk assessment completed
✅ Design team mobilized
            """,
            'next_steps': """
1. 📐 Complete detailed engineering drawings
2. 🧮 Finalize technical specifications  
3. 📋 Prepare material and equipment lists
4. 🏢 Submit permit applications
5. 👥 Conduct design review meetings
6. 📊 Update project timeline and milestones
            """,
            'stakeholder_actions': """
- **Design Team**: Begin detailed engineering work
- **Procurement**: Prepare for material sourcing
- **Permits Team**: Initiate regulatory submissions
- **Quality**: Establish design review checkpoints
            """,
            'celebration_note': "🎨 The foundation for project success has been laid with excellent planning!"
        },
        'Permits Pending': {
            'description': """
**Permits Phase Milestone Achieved! 📋**

Design work has been completed and all necessary permit applications have been submitted to regulatory authorities. The project is now in the critical permit approval phase.
            """,
            'achievements': """
✅ Design phase completed successfully
✅ All permit applications submitted
✅ Regulatory documentation prepared
✅ Environmental assessments completed
✅ Stakeholder consultations conducted
✅ Compliance requirements verified
            """,
            'next_steps': """
1. 📞 Track permit application status daily
2. 🤝 Respond promptly to regulatory queries  
3. 📅 Schedule inspections as required
4. 🚚 Prepare for construction mobilization
5. 📝 Finalize contractor agreements
6. 📊 Monitor permit approval timeline
            """,
            'stakeholder_actions': """
- **Regulatory Team**: Monitor permit progress actively
- **Legal**: Address any compliance issues
- **Construction**: Prepare mobilization plans
- **Procurement**: Finalize equipment orders
            """,
            'celebration_note': "📋 Excellent preparation work - permits are the gateway to construction!"
        },
        'Construction': {
            'description': """
**Construction Phase Milestone Achieved! 🚧**

All permits have been secured and construction activities have officially commenced. This marks the beginning of the physical implementation phase.
            """,
            'achievements': """
✅ All necessary permits obtained
✅ Construction team mobilized
✅ Site preparation completed
✅ Safety protocols implemented
✅ Material deliveries scheduled
✅ Quality control systems active
            """,
            'next_steps': """
1. 🏗️ Execute construction plan systematically
2. 📊 Monitor daily progress and quality
3. 🛡️ Maintain strict safety compliance
4. 📦 Coordinate material deliveries
5. 🔍 Conduct regular quality inspections
6. 📈 Track milestone completion
            """,
            'stakeholder_actions': """
- **Construction Team**: Execute work plans safely
- **Quality**: Perform regular inspections
- **Safety**: Monitor compliance daily
- **Logistics**: Ensure material flow
            """,
            'celebration_note': "🚧 The real work begins - let's build something amazing!"
        },
        'Testing': {
            'description': """
**Testing Phase Milestone Achieved! 🔍**

Construction work has been completed and the project has entered the critical testing and commissioning phase. All systems are being verified for performance and compliance.
            """,
            'achievements': """
✅ Construction work completed
✅ All systems installed
✅ Safety testing initiated
✅ Performance verification started
✅ Documentation updated
✅ Commissioning team activated
            """,
            'next_steps': """
1. 🔬 Complete comprehensive testing program
2. 📋 Document all test results
3. ✅ Obtain performance certifications
4. 🏆 Conduct final quality inspections
5. 📚 Prepare handover documentation
6. 🎓 Plan user training sessions
            """,
            'stakeholder_actions': """
- **Testing Team**: Execute test protocols
- **Quality**: Verify all requirements met
- **Documentation**: Prepare handover packages
- **Training**: Develop user materials
            """,
            'celebration_note': "🔍 The finish line is in sight - excellence in testing ensures long-term success!"
        },
        'Completed': {
            'description': """
**Project Completion Milestone Achieved! 🎊**

Congratulations! The project has been successfully completed, meeting all requirements and quality standards. This represents the culmination of excellent teamwork and execution.
            """,
            'achievements': """
🎉 Project delivered successfully
🎯 All objectives achieved
✅ Quality standards exceeded
📅 Timeline commitments met
💰 Budget targets achieved
👥 Team performance excellent
🏆 Client satisfaction high
            """,
            'next_steps': """
1. 🎊 Celebrate team achievements
2. 📋 Complete project closure activities
3. 📚 Document lessons learned
4. 🏆 Recognize outstanding contributions
5. 📊 Conduct post-project review
6. 🔄 Apply learnings to future projects
            """,
            'stakeholder_actions': """
- **Project Manager**: Complete closure documentation
- **Team**: Participate in lessons learned session
- **Client**: Provide feedback and testimonials
- **Management**: Recognize achievements
            """,
            'celebration_note': "🎊 CELEBRATION TIME! Outstanding project delivery - you've set a new standard for excellence! 🎊"
        }
    }
    
    return content_templates.get(milestone, {
        'description': f"Project milestone reached: {milestone}",
        'achievements': "Milestone completed successfully",
        'next_steps': "Continue with planned activities",
        'stakeholder_actions': "Monitor progress and provide support",
        'celebration_note': "Keep up the good work!"
    })

def get_timeline_status(doc):
    """Get project timeline status"""
    
    try:
        if not doc.expected_end_date:
            return "Timeline not defined"
        
        today = getdate()
        end_date = getdate(doc.expected_end_date)
        days_remaining = date_diff(end_date, today)
        
        if days_remaining < 0:
            return f"⚠️ Overdue by {abs(days_remaining)} days"
        elif days_remaining == 0:
            return "📅 Due today"
        elif days_remaining <= 7:
            return f"🏃 {days_remaining} days remaining (Critical)"
        elif days_remaining <= 30:
            return f"⏰ {days_remaining} days remaining"
        else:
            return f"📈 {days_remaining} days remaining (On track)"
        
    except Exception:
        return "Timeline status unavailable"

def get_current_phase_status(doc, milestone):
    """Get detailed current phase status"""
    
    phase_details = {
        'Design Phase': f"Design completion: {doc.custom_design_completion or 0}%",
        'Permits Pending': f"Permits approved: {doc.custom_permits_approved or 0}%", 
        'Construction': f"Construction progress: {doc.percent_complete or 0}%",
        'Testing': f"Testing completion: {doc.custom_testing_completion or 0}%",
        'Completed': "All phases completed successfully"
    }
    
    return phase_details.get(milestone, f"Current progress: {doc.percent_complete or 0}%")

def calculate_on_time_performance(doc):
    """Calculate on-time delivery performance"""
    
    try:
        if not doc.expected_end_date:
            return "N/A"
        
        today = getdate()
        end_date = getdate(doc.expected_end_date)
        
        if doc.status == "Completed":
            return "✅ Delivered on time" if today <= end_date else "⚠️ Delivered late"
        else:
            days_remaining = date_diff(end_date, today)
            if days_remaining >= 0:
                return "🎯 On track for on-time delivery"
            else:
                return f"⚠️ Behind schedule by {abs(days_remaining)} days"
        
    except Exception:
        return "Performance data unavailable"

def get_milestone_recipients(doc, milestone_info):
    """Get recipients for milestone notifications"""
    
    recipients = []
    
    try:
        # Always include project manager and owner
        if doc.project_manager:
            recipients.append(doc.project_manager)
        if doc.owner:
            recipients.append(doc.owner)
        
        # Add stakeholders based on milestone significance
        if milestone_info['impact'] == 'high':
            # High impact - include senior management
            senior_roles = ["Fiber Manager", "System Manager"]
            for role in senior_roles:
                role_users = frappe.get_all("Has Role", 
                                          filters={"role": role},
                                          fields=["parent"])
                recipients.extend([user.parent for user in role_users])
        
        # Always include project team roles
        project_roles = ["Project Manager", "Fiber Technician"]
        for role in project_roles:
            role_users = frappe.get_all("Has Role", 
                                      filters={"role": role},
                                      fields=["parent"])
            recipients.extend([user.parent for user in role_users])
        
        return list(set(recipients))
        
    except Exception as e:
        frappe.log_error(f"Failed to get milestone recipients: {str(e)}")
        return []

def get_overdue_recipients(doc, days_overdue):
    """Get recipients for overdue alerts with escalation"""
    
    recipients = []
    
    try:
        # Always include project manager
        if doc.project_manager:
            recipients.append(doc.project_manager)
        
        # Escalate based on delay severity
        if days_overdue >= 90:
            # Critical - all management levels
            escalation_roles = ["System Manager", "Fiber Manager", "Project Manager"]
        elif days_overdue >= 30:
            # High - senior management
            escalation_roles = ["Fiber Manager", "Project Manager"]
        elif days_overdue >= 7:
            # Medium - project management
            escalation_roles = ["Project Manager"]
        else:
            # Low - project team only
            escalation_roles = []
        
        for role in escalation_roles:
            role_users = frappe.get_all("Has Role", 
                                      filters={"role": role},
                                      fields=["parent"])
            recipients.extend([user.parent for user in role_users])
        
        return list(set(recipients))
        
    except Exception as e:
        frappe.log_error(f"Failed to get overdue recipients: {str(e)}")
        return []

def create_milestone_system_notification(user, subject, message, reference_doc, priority="Medium"):
    """Create system notification for milestone events"""
    
    try:
        notification = frappe.new_doc("Notification Log")
        notification.for_user = user
        notification.subject = subject
        notification.email_content = message
        notification.document_type = "Project"
        notification.document_name = reference_doc
        notification.read = 0
        notification.insert(ignore_permissions=True)
        
    except Exception as e:
        frappe.log_error(f"Failed to create milestone system notification: {str(e)}")

def add_timeline_entry(doc, title, description):
    """Add entry to project timeline"""
    
    try:
        timeline_doc = frappe.new_doc("Project Timeline")
        timeline_doc.project = doc.name
        timeline_doc.title = title
        timeline_doc.description = description
        timeline_doc.timeline_date = getdate()
        timeline_doc.created_by = frappe.session.user
        timeline_doc.insert()
        
    except Exception as e:
        frappe.log_error(f"Failed to add timeline entry: {str(e)}")

# Additional helper functions for overdue analysis would continue here...
# These would include delay analysis, cost calculations, recovery planning, etc.


