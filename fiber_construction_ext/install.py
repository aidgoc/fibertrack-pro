"""
Installation script for Fiber Construction Extension
Adds custom fields to ERPNext Project and Task DocTypes
"""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

def after_install():
    """Execute after app installation"""
    print("Installing Fiber Construction Extension...")
    
    # Add custom fields to Project
    add_project_custom_fields()
    
    # Add custom fields to Task  
    add_task_custom_fields()
    
    # Create equipment tracking DocType
    create_equipment_tracking()
    
    # Set up notification templates
    create_notification_templates()
    
    print("Fiber Construction Extension installed successfully!")

def add_project_custom_fields():
    """Add fiber construction fields to Project DocType"""
    
    project_fields = {
        "Project": [
            # Fiber Construction Section
            {
                "fieldname": "fiber_construction_section",
                "label": "Fiber Construction Details",
                "fieldtype": "Section Break",
                "insert_after": "project_type",
                "collapsible": 1
            },
            
            # Technical Specifications
            {
                "fieldname": "fiber_route_length",
                "label": "Total Route Length (km)",
                "fieldtype": "Float",
                "precision": 3,
                "insert_after": "fiber_construction_section"
            },
            {
                "fieldname": "fiber_type",
                "label": "Fiber Type",
                "fieldtype": "Select",
                "options": "Single Mode\nMulti Mode\nHybrid\nArmored\nAerial\nUnderground",
                "insert_after": "fiber_route_length"
            },
            {
                "fieldname": "cable_specifications",
                "label": "Cable Specifications",
                "fieldtype": "Small Text",
                "insert_after": "fiber_type"
            },
            {
                "fieldname": "installation_method",
                "label": "Installation Method",
                "fieldtype": "Select",
                "options": "Trenching\nDirectional Drilling\nAerial\nDuct Installation\nMicrotrenching\nBoring",
                "insert_after": "cable_specifications"
            },
            {
                "fieldname": "burial_depth",
                "label": "Required Burial Depth (m)",
                "fieldtype": "Float",
                "precision": 2,
                "insert_after": "installation_method"
            },
            {
                "fieldname": "conduit_specifications",
                "label": "Conduit Specifications",
                "fieldtype": "Small Text",
                "insert_after": "burial_depth"
            },
            
            # Geographic Coordinates Section
            {
                "fieldname": "geographic_coordinates_section",
                "label": "Geographic Coordinates",
                "fieldtype": "Section Break",
                "insert_after": "conduit_specifications",
                "collapsible": 1
            },
            {
                "fieldname": "start_latitude",
                "label": "Start Point Latitude",
                "fieldtype": "Float",
                "precision": 8,
                "insert_after": "geographic_coordinates_section"
            },
            {
                "fieldname": "start_longitude", 
                "label": "Start Point Longitude",
                "fieldtype": "Float",
                "precision": 8,
                "insert_after": "start_latitude"
            },
            {
                "fieldname": "column_break_coordinates",
                "fieldtype": "Column Break",
                "insert_after": "start_longitude"
            },
            {
                "fieldname": "end_latitude",
                "label": "End Point Latitude", 
                "fieldtype": "Float",
                "precision": 8,
                "insert_after": "column_break_coordinates"
            },
            {
                "fieldname": "end_longitude",
                "label": "End Point Longitude",
                "fieldtype": "Float", 
                "precision": 8,
                "insert_after": "end_latitude"
            },
            
            # Route Maps and Documentation
            {
                "fieldname": "route_maps_section",
                "label": "Route Maps & Documentation",
                "fieldtype": "Section Break",
                "insert_after": "end_longitude",
                "collapsible": 1
            },
            {
                "fieldname": "route_map_file",
                "label": "Route Map File",
                "fieldtype": "Attach",
                "insert_after": "route_maps_section"
            },
            {
                "fieldname": "route_map_link",
                "label": "Route Map Link (Google Maps/GIS)",
                "fieldtype": "Data",
                "insert_after": "route_map_file"
            },
            {
                "fieldname": "column_break_maps",
                "fieldtype": "Column Break", 
                "insert_after": "route_map_link"
            },
            {
                "fieldname": "as_built_drawings",
                "label": "As-Built Drawings",
                "fieldtype": "Attach",
                "insert_after": "column_break_maps"
            },
            {
                "fieldname": "survey_reports",
                "label": "Survey Reports",
                "fieldtype": "Attach",
                "insert_after": "as_built_drawings"
            },
            
            # Permits and Approvals
            {
                "fieldname": "permits_section",
                "label": "Permits & Regulatory Approvals",
                "fieldtype": "Section Break",
                "insert_after": "survey_reports",
                "collapsible": 1
            },
            {
                "fieldname": "environmental_permits",
                "label": "Environmental Permits Required",
                "fieldtype": "Check",
                "insert_after": "permits_section"
            },
            {
                "fieldname": "excavation_permits",
                "label": "Excavation Permits Required",
                "fieldtype": "Check",
                "insert_after": "environmental_permits"
            },
            {
                "fieldname": "utility_clearances",
                "label": "Utility Clearances Required",
                "fieldtype": "Check",
                "insert_after": "excavation_permits"
            },
            {
                "fieldname": "column_break_permits",
                "fieldtype": "Column Break",
                "insert_after": "utility_clearances"
            },
            {
                "fieldname": "permit_status",
                "label": "Overall Permit Status",
                "fieldtype": "Select",
                "options": "Not Required\nPending Application\nUnder Review\nApproved\nExpired\nRejected",
                "insert_after": "column_break_permits"
            },
            {
                "fieldname": "permit_expiry_date",
                "label": "Permit Expiry Date",
                "fieldtype": "Date",
                "insert_after": "permit_status"
            },
            
            # Equipment and Resources
            {
                "fieldname": "equipment_section",
                "label": "Equipment & Resources",
                "fieldtype": "Section Break",
                "insert_after": "permit_expiry_date",
                "collapsible": 1
            },
            {
                "fieldname": "fiber_equipment",
                "label": "Required Equipment",
                "fieldtype": "Table",
                "options": "Fiber Equipment Item",
                "insert_after": "equipment_section"
            }
        ]
    }
    
    create_custom_fields(project_fields, update=True)
    print("Added custom fields to Project DocType")

def add_task_custom_fields():
    """Add fiber construction fields to Task DocType"""
    
    task_fields = {
        "Task": [
            # Fiber Task Details Section
            {
                "fieldname": "fiber_task_section",
                "label": "Fiber Construction Task Details", 
                "fieldtype": "Section Break",
                "insert_after": "status",
                "collapsible": 1
            },
            
            # Location and GPS
            {
                "fieldname": "task_latitude",
                "label": "Task Location Latitude",
                "fieldtype": "Float",
                "precision": 8,
                "insert_after": "fiber_task_section"
            },
            {
                "fieldname": "task_longitude",
                "label": "Task Location Longitude", 
                "fieldtype": "Float",
                "precision": 8,
                "insert_after": "task_latitude"
            },
            {
                "fieldname": "column_break_task_location",
                "fieldtype": "Column Break",
                "insert_after": "task_longitude"
            },
            {
                "fieldname": "location_description",
                "label": "Location Description",
                "fieldtype": "Small Text",
                "insert_after": "column_break_task_location"
            },
            
            # Technical Details
            {
                "fieldname": "technical_details_section",
                "label": "Technical Details",
                "fieldtype": "Section Break",
                "insert_after": "location_description"
            },
            {
                "fieldname": "fiber_length_installed",
                "label": "Fiber Length Installed (m)",
                "fieldtype": "Float",
                "precision": 2,
                "insert_after": "technical_details_section"
            },
            {
                "fieldname": "splice_count",
                "label": "Number of Splices",
                "fieldtype": "Int",
                "insert_after": "fiber_length_installed"
            },
            {
                "fieldname": "testing_results",
                "label": "Testing Results (dB loss)",
                "fieldtype": "Data",
                "insert_after": "splice_count"
            },
            {
                "fieldname": "column_break_technical",
                "fieldtype": "Column Break",
                "insert_after": "testing_results"
            },
            {
                "fieldname": "equipment_required",
                "label": "Equipment Required",
                "fieldtype": "Table",
                "options": "Task Equipment",
                "insert_after": "column_break_technical"
            },
            
            # Work Conditions
            {
                "fieldname": "work_conditions_section",
                "label": "Work Conditions",
                "fieldtype": "Section Break", 
                "insert_after": "equipment_required"
            },
            {
                "fieldname": "weather_conditions",
                "label": "Weather Conditions",
                "fieldtype": "Select",
                "options": "Clear\nPartly Cloudy\nCloudy\nRain\nHeavy Rain\nSnow\nWind\nStorm",
                "insert_after": "work_conditions_section"
            },
            {
                "fieldname": "crew_size",
                "label": "Crew Size",
                "fieldtype": "Int",
                "insert_after": "weather_conditions"
            },
            {
                "fieldname": "column_break_conditions",
                "fieldtype": "Column Break",
                "insert_after": "crew_size"
            },
            {
                "fieldname": "safety_checklist",
                "label": "Safety Checklist Completed",
                "fieldtype": "Check",
                "insert_after": "column_break_conditions"
            },
            {
                "fieldname": "safety_notes",
                "label": "Safety Notes",
                "fieldtype": "Small Text",
                "insert_after": "safety_checklist"
            },
            
            # Documentation
            {
                "fieldname": "documentation_section",
                "label": "Documentation",
                "fieldtype": "Section Break",
                "insert_after": "safety_notes"
            },
            {
                "fieldname": "installation_photos",
                "label": "Installation Photos",
                "fieldtype": "Table",
                "options": "Task Photo",
                "insert_after": "documentation_section"
            }
        ]
    }
    
    create_custom_fields(task_fields, update=True)
    print("Added custom fields to Task DocType")

def create_equipment_tracking():
    """Create child table DocTypes for equipment tracking"""
    
    # Fiber Equipment Item child table
    if not frappe.db.exists("DocType", "Fiber Equipment Item"):
        equipment_item = frappe.get_doc({
            "doctype": "DocType",
            "name": "Fiber Equipment Item",
            "module": "Projects",
            "istable": 1,
            "fields": [
                {"fieldname": "equipment_name", "fieldtype": "Data", "label": "Equipment Name", "reqd": 1, "in_list_view": 1},
                {"fieldname": "equipment_type", "fieldtype": "Select", "label": "Equipment Type", 
                 "options": "Fusion Splicer\nOTDR\nPower Meter\nCleaver\nStripper\nExcavator\nTrencher\nBoring Machine\nOther",
                 "in_list_view": 1},
                {"fieldname": "quantity", "fieldtype": "Int", "label": "Quantity Required", "default": 1, "in_list_view": 1},
                {"fieldname": "allocated", "fieldtype": "Check", "label": "Allocated", "in_list_view": 1},
                {"fieldname": "equipment_id", "fieldtype": "Data", "label": "Equipment ID/Serial"},
                {"fieldname": "notes", "fieldtype": "Small Text", "label": "Notes"}
            ]
        })
        equipment_item.insert(ignore_permissions=True)
    
    # Task Equipment child table
    if not frappe.db.exists("DocType", "Task Equipment"):
        task_equipment = frappe.get_doc({
            "doctype": "DocType", 
            "name": "Task Equipment",
            "module": "Projects",
            "istable": 1,
            "fields": [
                {"fieldname": "equipment_name", "fieldtype": "Data", "label": "Equipment Name", "reqd": 1, "in_list_view": 1},
                {"fieldname": "equipment_id", "fieldtype": "Data", "label": "Equipment ID", "in_list_view": 1},
                {"fieldname": "start_time", "fieldtype": "Datetime", "label": "Start Time", "in_list_view": 1},
                {"fieldname": "end_time", "fieldtype": "Datetime", "label": "End Time", "in_list_view": 1},
                {"fieldname": "hours_used", "fieldtype": "Float", "label": "Hours Used", "precision": 2},
                {"fieldname": "condition_before", "fieldtype": "Select", "label": "Condition Before", 
                 "options": "Excellent\nGood\nFair\nPoor"},
                {"fieldname": "condition_after", "fieldtype": "Select", "label": "Condition After",
                 "options": "Excellent\nGood\nFair\nPoor\nDamaged"},
                {"fieldname": "maintenance_required", "fieldtype": "Check", "label": "Maintenance Required"},
                {"fieldname": "notes", "fieldtype": "Small Text", "label": "Usage Notes"}
            ]
        })
        task_equipment.insert(ignore_permissions=True)
    
    # Task Photo child table
    if not frappe.db.exists("DocType", "Task Photo"):
        task_photo = frappe.get_doc({
            "doctype": "DocType",
            "name": "Task Photo", 
            "module": "Projects",
            "istable": 1,
            "fields": [
                {"fieldname": "photo_title", "fieldtype": "Data", "label": "Photo Title", "reqd": 1, "in_list_view": 1},
                {"fieldname": "photo_file", "fieldtype": "Attach Image", "label": "Photo File", "reqd": 1, "in_list_view": 1},
                {"fieldname": "photo_description", "fieldtype": "Small Text", "label": "Description"},
                {"fieldname": "photo_timestamp", "fieldtype": "Datetime", "label": "Timestamp", "default": "now"},
                {"fieldname": "photo_latitude", "fieldtype": "Float", "label": "Latitude", "precision": 8},
                {"fieldname": "photo_longitude", "fieldtype": "Float", "label": "Longitude", "precision": 8},
                {"fieldname": "photo_category", "fieldtype": "Select", "label": "Category",
                 "options": "Before Work\nDuring Work\nAfter Work\nProblem\nProgress\nQuality Check\nSafety"}
            ]
        })
        task_photo.insert(ignore_permissions=True)
    
    print("Created equipment tracking DocTypes")

def create_notification_templates():
    """Create notification templates for fiber construction workflows"""
    
    # Project milestone notification
    if not frappe.db.exists("Notification", "Fiber Project Milestone"):
        milestone_notification = frappe.get_doc({
            "doctype": "Notification",
            "name": "Fiber Project Milestone",
            "subject": "Fiber Project Milestone Reached - {project_name}",
            "document_type": "Project",
            "event": "Value Change",
            "value_changed": "percent_complete",
            "condition": "doc.percent_complete >= 25 and doc.percent_complete % 25 == 0",
            "message": """
            <p>Project <strong>{project_name}</strong> has reached {percent_complete}% completion.</p>
            <p><strong>Fiber Route Details:</strong></p>
            <ul>
                <li>Total Route Length: {fiber_route_length} km</li>
                <li>Fiber Type: {fiber_type}</li>
                <li>Installation Method: {installation_method}</li>
            </ul>
            <p>Expected completion: {expected_end_date}</p>
            """,
            "recipients": [
                {"receiver_by_document_field": "user"},
                {"receiver_by_role": "Project Manager"}
            ]
        })
        milestone_notification.insert(ignore_permissions=True)
    
    # Permit expiry notification
    if not frappe.db.exists("Notification", "Permit Expiry Warning"):
        permit_notification = frappe.get_doc({
            "doctype": "Notification",
            "name": "Permit Expiry Warning", 
            "subject": "Permit Expiring Soon - {project_name}",
            "document_type": "Project",
            "event": "Days Before",
            "days_in_advance": 7,
            "date_changed": "permit_expiry_date",
            "condition": "doc.permit_expiry_date and doc.permit_status == 'Approved'",
            "message": """
            <p><strong>URGENT:</strong> Permits for project <strong>{project_name}</strong> will expire on {permit_expiry_date}.</p>
            <p>Please initiate renewal process immediately to avoid project delays.</p>
            <p>Route Length: {fiber_route_length} km</p>
            """,
            "recipients": [
                {"receiver_by_role": "Project Manager"},
                {"receiver_by_role": "System Manager"}
            ]
        })
        permit_notification.insert(ignore_permissions=True)
    
    print("Created notification templates")

def before_uninstall():
    """Clean up before app uninstall"""
    # Remove custom fields
    custom_fields = frappe.get_all("Custom Field", 
        filters={"dt": ["in", ["Project", "Task"]]},
        fields=["name"])
    
    for field in custom_fields:
        frappe.delete_doc("Custom Field", field.name, ignore_permissions=True)
    
    print("Cleaned up custom fields")


