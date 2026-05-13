"""
Installation script for Fiber Management App
"""

import frappe
from frappe.utils import today, add_days
import json
import os

def after_install():
    """Execute after app installation"""
    print("Setting up Fiber Management App...")
    
    # Create custom roles
    create_custom_roles()
    
    # Create sample data
    create_sample_data()
    
    # Set up custom fields if needed
    setup_custom_fields()
    
    print("Fiber Management App setup completed!")

def create_custom_roles():
    """Create custom roles for fiber management"""
    roles = [
        {
            "role_name": "Fiber Technician",
            "description": "Field technician for fiber optic installations"
        },
        {
            "role_name": "Splice Technician", 
            "description": "Specialized technician for fiber splicing"
        },
        {
            "role_name": "Survey Engineer",
            "description": "Engineer responsible for site surveys"
        },
        {
            "role_name": "Installation Supervisor",
            "description": "Supervisor for installation crews"
        },
        {
            "role_name": "Permit Coordinator",
            "description": "Manages permits and regulatory compliance"
        }
    ]
    
    for role_data in roles:
        if not frappe.db.exists("Role", role_data["role_name"]):
            role = frappe.get_doc({
                "doctype": "Role",
                "role_name": role_data["role_name"],
                "description": role_data["description"]
            })
            role.insert(ignore_permissions=True)
            print(f"Created role: {role_data['role_name']}")

def create_sample_data():
    """Create sample data for demonstration"""
    try:
        # Create sample project
        if not frappe.db.exists("Project", {"project_name": "Metro Fiber Network Phase 1"}):
            project = frappe.get_doc({
                "doctype": "Project",
                "naming_series": "PROJ-.YYYY.-",
                "project_name": "Metro Fiber Network Phase 1",
                "project_type": "Fiber Installation",
                "status": "In Progress",
                "priority": "High",
                "start_date": today(),
                "expected_end_date": add_days(today(), 90),
                "project_description": "Installation of fiber optic network covering downtown metro area",
                "total_fiber_length": 25.5,
                "fiber_type": "Single Mode",
                "cable_specifications": "48 Fiber Single Mode OS2",
                "budget": 250000,
                "currency": "USD",
                "billing_method": "Milestone Based",
                "project_address": "Downtown Metro Area",
                "city": "Metro City",
                "state": "State",
                "postal_code": "12345",
                "latitude": 40.7128,
                "longitude": -74.0060
            })
            project.insert(ignore_permissions=True)
            print(f"Created sample project: {project.name}")
            
            # Create sample crew member
            if not frappe.db.exists("Crew Member", {"full_name": "John Smith"}):
                crew_member = frappe.get_doc({
                    "doctype": "Crew Member",
                    "naming_series": "CREW-.YYYY.-",
                    "employee_id": "EMP001",
                    "full_name": "John Smith",
                    "crew_role": "Fiber Technician",
                    "status": "Active",
                    "employment_type": "Full-time",
                    "hire_date": today(),
                    "email": "john.smith@company.com",
                    "phone_number": "+1-555-0123",
                    "primary_skills": "Fiber splicing, OTDR testing, Cable installation",
                    "availability_status": "Available",
                    "hourly_rate": 45
                })
                crew_member.insert(ignore_permissions=True)
                print(f"Created sample crew member: {crew_member.name}")
            
            # Create sample fiber route
            route = frappe.get_doc({
                "doctype": "Fiber Route",
                "naming_series": "ROUTE-.YYYY.-",
                "route_name": "Main Street Backbone",
                "project": project.name,
                "route_type": "Backbone",
                "status": "Under Construction",
                "priority": "High",
                "installation_method": "Trenching",
                "route_description": "Main fiber backbone along Main Street",
                "start_location": "Central Office Building",
                "start_latitude": 40.7128,
                "start_longitude": -74.0060,
                "end_location": "Distribution Hub A",
                "end_latitude": 40.7140,
                "end_longitude": -74.0050,
                "total_length": 2.5,
                "cable_type": "Single Mode",
                "fiber_count": 48,
                "depth_requirements": 1.2,
                "conduit_type": "HDPE",
                "conduit_size": "100",
                "estimated_cost": 50000,
                "currency": "USD",
                "planned_start_date": today(),
                "planned_end_date": add_days(today(), 30)
            })
            route.insert(ignore_permissions=True)
            print(f"Created sample fiber route: {route.name}")
            
        print("Sample data creation completed!")
        
    except Exception as e:
        print(f"Error creating sample data: {str(e)}")

def setup_custom_fields():
    """Set up any custom fields needed"""
    # Add any custom field setups here if needed
    pass

def create_example_json_schemas():
    """Create example JSON schemas for API integration"""
    schemas_dir = os.path.join(frappe.get_app_path("fiber_management"), "examples")
    
    if not os.path.exists(schemas_dir):
        os.makedirs(schemas_dir)
    
    # Project schema example
    project_schema = {
        "type": "object",
        "properties": {
            "project_name": {"type": "string", "required": True},
            "project_type": {"type": "string", "enum": ["Fiber Installation", "Fiber Maintenance", "Fiber Upgrade", "Network Expansion", "Repair Work", "Survey", "Other"]},
            "status": {"type": "string", "enum": ["Planning", "In Progress", "On Hold", "Completed", "Cancelled", "Pending Approval"]},
            "priority": {"type": "string", "enum": ["Low", "Medium", "High", "Critical"]},
            "start_date": {"type": "string", "format": "date"},
            "expected_end_date": {"type": "string", "format": "date"},
            "location": {
                "type": "object",
                "properties": {
                    "address": {"type": "string"},
                    "city": {"type": "string"},
                    "state": {"type": "string"},
                    "postal_code": {"type": "string"},
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"}
                }
            },
            "technical_specs": {
                "type": "object",
                "properties": {
                    "total_fiber_length": {"type": "number"},
                    "fiber_type": {"type": "string"},
                    "cable_specifications": {"type": "string"}
                }
            },
            "financial": {
                "type": "object", 
                "properties": {
                    "budget": {"type": "number"},
                    "currency": {"type": "string"},
                    "billing_method": {"type": "string"}
                }
            }
        }
    }
    
    with open(os.path.join(schemas_dir, "project_schema.json"), "w") as f:
        json.dump(project_schema, f, indent=2)
    
    print("Example JSON schemas created!")


