"""
Forms API endpoints for Change Requests, Permits, and Quality Inspections
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, flt, cint, get_fullname
import json

@frappe.whitelist(allow_guest=False)
def submit_change_request(**kwargs):
    """
    Submit a change request form
    
    Args:
        Form data from frontend
    
    Returns:
        dict: Response with created change request ID
    """
    
    if not frappe.has_permission("Change Request", "write"):
        frappe.throw(_("Not permitted to create change requests"), frappe.PermissionError)
    
    try:
        # Create new change request document
        change_request = frappe.new_doc("Change Request")
        
        # Basic information
        change_request.request_title = kwargs.get('request_title')
        change_request.project = kwargs.get('project')
        change_request.project_name = kwargs.get('project_name')
        change_request.change_type = kwargs.get('change_type', 'Scope Change')
        change_request.requested_by = kwargs.get('requested_by', frappe.session.user)
        
        # Change details
        change_request.description = kwargs.get('description')
        change_request.justification = kwargs.get('justification')
        change_request.impact_assessment = kwargs.get('impact_assessment', '')
        
        # Financial and timeline impact
        change_request.cost_estimate = flt(kwargs.get('cost_estimate', 0))
        change_request.timeline_impact = kwargs.get('timeline_impact', '')
        change_request.priority = kwargs.get('priority', 'Medium')
        
        # Dates
        change_request.request_date = getdate(now())
        if kwargs.get('requested_completion_date'):
            change_request.requested_completion_date = getdate(kwargs.get('requested_completion_date'))
        
        # Status and approval
        change_request.status = 'Draft'
        change_request.approval_status = 'Pending Review'
        change_request.approval_required = cint(kwargs.get('approval_required', 1))
        
        # Save the document
        change_request.insert()
        
        # Add attachments if provided
        attachments = kwargs.get('attachments', [])
        for attachment in attachments:
            if attachment.get('file_name'):
                # Link existing file to the change request
                file_doc = frappe.get_doc("File", attachment['file_name'])
                file_doc.attached_to_doctype = "Change Request"
                file_doc.attached_to_name = change_request.name
                file_doc.save()
        
        # Submit the document
        change_request.status = 'Submitted'
        change_request.save()
        frappe.db.commit()
        
        # Send notification to project manager
        notify_stakeholders(change_request, 'change_request_submitted')
        
        return {
            "status": "success",
            "message": "Change request submitted successfully",
            "change_request_id": change_request.name,
            "change_request_name": change_request.request_title
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to submit change request: {str(e)}")
        frappe.throw(_("Failed to submit change request: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def submit_permit_application(**kwargs):
    """
    Submit a permit application form
    
    Args:
        Form data from frontend
    
    Returns:
        dict: Response with created permit ID
    """
    
    if not frappe.has_permission("Permit", "write"):
        frappe.throw(_("Not permitted to create permit applications"), frappe.PermissionError)
    
    try:
        # Create new permit document
        permit = frappe.new_doc("Permit")
        
        # Basic information
        permit.permit_title = kwargs.get('permit_title')
        permit.project = kwargs.get('project')
        permit.project_name = kwargs.get('project_name')
        permit.permit_type = kwargs.get('permit_type', 'Construction Permit')
        permit.requested_by = kwargs.get('requested_by', frappe.session.user)
        
        # Application details
        permit.description = kwargs.get('description')
        permit.application_details = kwargs.get('application_details', '')
        permit.location_details = kwargs.get('location_details', '')
        
        # Contractor and regulatory information
        permit.contractor_details = kwargs.get('contractor_details', '')
        permit.regulatory_body = kwargs.get('regulatory_body', '')
        permit.permit_fee = flt(kwargs.get('permit_fee', 0))
        
        # Dates
        permit.application_date = getdate(now())
        if kwargs.get('start_date'):
            permit.start_date = getdate(kwargs.get('start_date'))
        if kwargs.get('end_date'):
            permit.end_date = getdate(kwargs.get('end_date'))
        
        # Status and urgency
        permit.status = 'Applied'
        permit.urgency = kwargs.get('urgency', 'Normal')
        permit.approval_status = 'Under Review'
        
        # Save the document
        permit.insert()
        
        # Add attachments if provided
        attachments = kwargs.get('attachments', [])
        for attachment in attachments:
            if attachment.get('file_name'):
                file_doc = frappe.get_doc("File", attachment['file_name'])
                file_doc.attached_to_doctype = "Permit"
                file_doc.attached_to_name = permit.name
                file_doc.save()
        
        permit.save()
        frappe.db.commit()
        
        # Send notification
        notify_stakeholders(permit, 'permit_application_submitted')
        
        return {
            "status": "success",
            "message": "Permit application submitted successfully",
            "permit_id": permit.name,
            "permit_title": permit.permit_title
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to submit permit application: {str(e)}")
        frappe.throw(_("Failed to submit permit application: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def submit_quality_inspection(**kwargs):
    """
    Submit a quality inspection form
    
    Args:
        Form data from frontend
    
    Returns:
        dict: Response with created quality inspection ID
    """
    
    if not frappe.has_permission("Quality Inspection", "write"):
        frappe.throw(_("Not permitted to create quality inspections"), frappe.PermissionError)
    
    try:
        # Create new quality inspection document
        quality_inspection = frappe.new_doc("Quality Inspection")
        
        # Basic information
        quality_inspection.inspection_title = kwargs.get('inspection_title')
        quality_inspection.project = kwargs.get('project')
        quality_inspection.project_name = kwargs.get('project_name')
        quality_inspection.inspection_type = kwargs.get('inspection_type', 'Quality Assurance')
        quality_inspection.requested_by = kwargs.get('requested_by', frappe.session.user)
        
        # Inspection details
        quality_inspection.description = kwargs.get('description')
        quality_inspection.inspection_scope = kwargs.get('inspection_scope', '')
        quality_inspection.inspection_criteria = kwargs.get('inspection_criteria', '')
        
        # Resource requirements
        quality_inspection.equipment_required = kwargs.get('equipment_required', '')
        quality_inspection.inspector_requirements = kwargs.get('inspector_requirements', '')
        quality_inspection.expected_duration = kwargs.get('expected_duration', '')
        
        # Dates
        quality_inspection.request_date = getdate(now())
        if kwargs.get('inspection_date'):
            quality_inspection.inspection_date = getdate(kwargs.get('inspection_date'))
        
        # Compliance standards
        compliance_standards = kwargs.get('compliance_standards', [])
        if isinstance(compliance_standards, list):
            quality_inspection.compliance_standards = ', '.join(compliance_standards)
        else:
            quality_inspection.compliance_standards = compliance_standards
        
        # Status
        quality_inspection.status = 'Requested'
        quality_inspection.inspection_status = 'Pending'
        
        # Save the document
        quality_inspection.insert()
        
        # Add attachments if provided
        attachments = kwargs.get('attachments', [])
        for attachment in attachments:
            if attachment.get('file_name'):
                file_doc = frappe.get_doc("File", attachment['file_name'])
                file_doc.attached_to_doctype = "Quality Inspection"
                file_doc.attached_to_name = quality_inspection.name
                file_doc.save()
        
        quality_inspection.save()
        frappe.db.commit()
        
        # Send notification
        notify_stakeholders(quality_inspection, 'quality_inspection_requested')
        
        return {
            "status": "success",
            "message": "Quality inspection request submitted successfully",
            "inspection_id": quality_inspection.name,
            "inspection_title": quality_inspection.inspection_title
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to submit quality inspection: {str(e)}")
        frappe.throw(_("Failed to submit quality inspection: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def get_user_submissions(**kwargs):
    """
    Get user's form submissions
    
    Returns:
        dict: User's submissions across all form types
    """
    
    try:
        user = frappe.session.user
        submissions = []
        
        # Get change requests
        change_requests = frappe.db.sql("""
            SELECT 
                name as id,
                'Change Request' as doctype,
                'change_request' as type,
                request_title as title,
                project,
                project_name,
                status,
                approval_status,
                priority,
                creation,
                modified
            FROM `tabChange Request`
            WHERE requested_by = %s
            ORDER BY creation DESC
        """, (user,), as_dict=True)
        
        submissions.extend(change_requests)
        
        # Get permits
        permits = frappe.db.sql("""
            SELECT 
                name as id,
                'Permit' as doctype,
                'permit' as type,
                permit_title as title,
                project,
                project_name,
                status,
                approval_status,
                urgency as priority,
                creation,
                modified
            FROM `tabPermit`
            WHERE requested_by = %s
            ORDER BY creation DESC
        """, (user,), as_dict=True)
        
        submissions.extend(permits)
        
        # Get quality inspections
        quality_inspections = frappe.db.sql("""
            SELECT 
                name as id,
                'Quality Inspection' as doctype,
                'quality_inspection' as type,
                inspection_title as title,
                project,
                project_name,
                status,
                inspection_status as approval_status,
                'Normal' as priority,
                creation,
                modified
            FROM `tabQuality Inspection`
            WHERE requested_by = %s OR inspector = %s
            ORDER BY creation DESC
        """, (user, user), as_dict=True)
        
        submissions.extend(quality_inspections)
        
        # Sort by creation date (most recent first)
        submissions.sort(key=lambda x: x['creation'], reverse=True)
        
        return {
            "status": "success",
            "data": {
                "submissions": submissions,
                "total_count": len(submissions),
                "by_type": {
                    "change_requests": len([s for s in submissions if s['type'] == 'change_request']),
                    "permits": len([s for s in submissions if s['type'] == 'permit']),
                    "quality_inspections": len([s for s in submissions if s['type'] == 'quality_inspection'])
                }
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get user submissions: {str(e)}")
        frappe.throw(_("Failed to get submissions: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def get_form_status(form_type, form_id):
    """
    Get detailed status of a specific form submission
    
    Args:
        form_type (str): Type of form (change_request, permit, quality_inspection)
        form_id (str): Form document ID
    
    Returns:
        dict: Detailed form status and history
    """
    
    try:
        doctype_map = {
            'change_request': 'Change Request',
            'permit': 'Permit',
            'quality_inspection': 'Quality Inspection'
        }
        
        doctype = doctype_map.get(form_type)
        if not doctype:
            frappe.throw(_("Invalid form type"))
        
        if not frappe.has_permission(doctype, "read", form_id):
            frappe.throw(_("Not permitted to view this form"), frappe.PermissionError)
        
        # Get the document
        doc = frappe.get_doc(doctype, form_id)
        
        # Get approval workflow history
        workflow_history = frappe.db.sql("""
            SELECT 
                state,
                user,
                creation,
                comment
            FROM `tabWorkflow Log`
            WHERE reference_doctype = %s
            AND reference_name = %s
            ORDER BY creation ASC
        """, (doctype, form_id), as_dict=True)
        
        # Get comments/notes
        comments = frappe.db.sql("""
            SELECT 
                content,
                comment_by,
                creation
            FROM `tabComment`
            WHERE reference_doctype = %s
            AND reference_name = %s
            AND comment_type = 'Comment'
            ORDER BY creation DESC
        """, (doctype, form_id), as_dict=True)
        
        # Get attached files
        attachments = frappe.db.sql("""
            SELECT 
                name,
                file_name,
                file_url,
                file_size,
                creation
            FROM `tabFile`
            WHERE attached_to_doctype = %s
            AND attached_to_name = %s
            ORDER BY creation DESC
        """, (doctype, form_id), as_dict=True)
        
        return {
            "status": "success",
            "data": {
                "form_details": doc.as_dict(),
                "workflow_history": workflow_history,
                "comments": comments,
                "attachments": attachments,
                "current_status": doc.status,
                "approval_status": getattr(doc, 'approval_status', None) or getattr(doc, 'inspection_status', None)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get form status: {str(e)}")
        frappe.throw(_("Failed to get form status: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def update_form_status(form_type, form_id, new_status, comments=""):
    """
    Update form status (for authorized users)
    
    Args:
        form_type (str): Type of form
        form_id (str): Form document ID
        new_status (str): New status value
        comments (str): Optional comments
    
    Returns:
        dict: Update confirmation
    """
    
    try:
        doctype_map = {
            'change_request': 'Change Request',
            'permit': 'Permit',
            'quality_inspection': 'Quality Inspection'
        }
        
        doctype = doctype_map.get(form_type)
        if not doctype:
            frappe.throw(_("Invalid form type"))
        
        if not frappe.has_permission(doctype, "write", form_id):
            frappe.throw(_("Not permitted to update this form"), frappe.PermissionError)
        
        # Get and update the document
        doc = frappe.get_doc(doctype, form_id)
        
        # Update status based on form type
        if form_type == 'change_request':
            doc.approval_status = new_status
            if new_status == 'Approved':
                doc.approved_by = frappe.session.user
                doc.approval_date = getdate(now())
        elif form_type == 'permit':
            doc.approval_status = new_status
            if new_status == 'Approved':
                doc.status = 'Active'
                doc.approved_by = frappe.session.user
                doc.approval_date = getdate(now())
        elif form_type == 'quality_inspection':
            doc.inspection_status = new_status
            if new_status == 'Completed':
                doc.inspector = frappe.session.user
                doc.inspection_completed_date = getdate(now())
        
        doc.save()
        
        # Add comment if provided
        if comments:
            doc.add_comment('Comment', comments)
        
        frappe.db.commit()
        
        # Send notification
        notify_stakeholders(doc, f'{form_type}_status_updated', {
            'new_status': new_status,
            'updated_by': get_fullname(frappe.session.user)
        })
        
        return {
            "status": "success",
            "message": f"Form status updated to {new_status}",
            "new_status": new_status
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to update form status: {str(e)}")
        frappe.throw(_("Failed to update form status: {0}").format(str(e)))

def notify_stakeholders(doc, event_type, additional_data=None):
    """
    Send notifications to relevant stakeholders
    
    Args:
        doc: Document object
        event_type (str): Type of event
        additional_data (dict): Additional data for notification
    """
    
    try:
        # Get project stakeholders
        project_doc = frappe.get_doc("Project", doc.project) if doc.project else None
        recipients = []
        
        if project_doc:
            # Add project manager
            if project_doc.project_manager:
                recipients.append(project_doc.project_manager)
            
            # Add project owner
            if project_doc.owner:
                recipients.append(project_doc.owner)
        
        # Add document requester
        if hasattr(doc, 'requested_by') and doc.requested_by:
            recipients.append(doc.requested_by)
        
        # Remove duplicates
        recipients = list(set(recipients))
        
        # Prepare notification content
        notification_map = {
            'change_request_submitted': {
                'subject': f'Change Request Submitted: {doc.request_title}',
                'message': f'A new change request has been submitted for project {doc.project_name}.'
            },
            'permit_application_submitted': {
                'subject': f'Permit Application Submitted: {doc.permit_title}',
                'message': f'A new permit application has been submitted for project {doc.project_name}.'
            },
            'quality_inspection_requested': {
                'subject': f'Quality Inspection Requested: {doc.inspection_title}',
                'message': f'A new quality inspection has been requested for project {doc.project_name}.'
            },
            'change_request_status_updated': {
                'subject': f'Change Request Status Updated: {doc.request_title}',
                'message': f'Status updated to {additional_data.get("new_status", "Unknown")} by {additional_data.get("updated_by", "System")}.'
            }
        }
        
        notification_content = notification_map.get(event_type, {
            'subject': f'Form Update: {doc.name}',
            'message': f'Form {doc.name} has been updated.'
        })
        
        # Send notifications
        for recipient in recipients:
            frappe.sendmail(
                recipients=[recipient],
                subject=notification_content['subject'],
                message=notification_content['message'],
                delayed=False
            )
        
    except Exception as e:
        frappe.log_error(f"Failed to send notifications: {str(e)}")
        # Don't throw error for notification failures

@frappe.whitelist(allow_guest=False)
def get_project_forms(project_id):
    """
    Get all forms related to a specific project
    
    Args:
        project_id (str): Project ID
    
    Returns:
        dict: All forms for the project
    """
    
    try:
        if not frappe.has_permission("Project", "read", project_id):
            frappe.throw(_("Not permitted to view project forms"), frappe.PermissionError)
        
        forms = {
            'change_requests': [],
            'permits': [],
            'quality_inspections': []
        }
        
        # Get change requests
        change_requests = frappe.db.sql("""
            SELECT 
                name,
                request_title,
                change_type,
                status,
                approval_status,
                priority,
                requested_by,
                creation
            FROM `tabChange Request`
            WHERE project = %s
            ORDER BY creation DESC
        """, (project_id,), as_dict=True)
        
        forms['change_requests'] = change_requests
        
        # Get permits
        permits = frappe.db.sql("""
            SELECT 
                name,
                permit_title,
                permit_type,
                status,
                approval_status,
                urgency,
                requested_by,
                creation
            FROM `tabPermit`
            WHERE project = %s
            ORDER BY creation DESC
        """, (project_id,), as_dict=True)
        
        forms['permits'] = permits
        
        # Get quality inspections
        quality_inspections = frappe.db.sql("""
            SELECT 
                name,
                inspection_title,
                inspection_type,
                status,
                inspection_status,
                requested_by,
                inspector,
                creation
            FROM `tabQuality Inspection`
            WHERE project = %s
            ORDER BY creation DESC
        """, (project_id,), as_dict=True)
        
        forms['quality_inspections'] = quality_inspections
        
        # Calculate summary statistics
        summary = {
            'total_forms': len(change_requests) + len(permits) + len(quality_inspections),
            'pending_approvals': len([f for f in change_requests if f.get('approval_status') == 'Pending Review']) +
                               len([f for f in permits if f.get('approval_status') == 'Under Review']) +
                               len([f for f in quality_inspections if f.get('status') == 'Requested']),
            'approved_count': len([f for f in change_requests if f.get('approval_status') == 'Approved']) +
                            len([f for f in permits if f.get('approval_status') == 'Approved']) +
                            len([f for f in quality_inspections if f.get('status') == 'Completed'])
        }
        
        return {
            "status": "success",
            "data": {
                "forms": forms,
                "summary": summary,
                "project_id": project_id
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get project forms: {str(e)}")
        frappe.throw(_("Failed to get project forms: {0}").format(str(e)))


