"""
Initial data migration for Fiber Management App v1.0
"""

import frappe

def execute():
    """Execute migration"""
    print("Running initial data migration for Fiber Management v1.0...")
    
    # Create default naming series
    create_naming_series()
    
    # Set up default permissions
    setup_default_permissions()
    
    # Create default workspaces
    create_workspaces()
    
    print("Migration completed successfully!")

def create_naming_series():
    """Create default naming series for all doctypes"""
    naming_series = [
        {"for_doctype": "Project", "prefix": "PROJ-.YYYY.-", "description": "Project naming series"},
        {"for_doctype": "Task", "prefix": "TASK-.YYYY.-", "description": "Task naming series"}, 
        {"for_doctype": "Fiber Route", "prefix": "ROUTE-.YYYY.-", "description": "Fiber Route naming series"},
        {"for_doctype": "Crew Member", "prefix": "CREW-.YYYY.-", "description": "Crew Member naming series"},
        {"for_doctype": "Permit", "prefix": "PERMIT-.YYYY.-", "description": "Permit naming series"},
        {"for_doctype": "Daily Report", "prefix": "DR-.YYYY.-.MM.-.DD.-", "description": "Daily Report naming series"}
    ]
    
    for series in naming_series:
        if not frappe.db.exists("Naming Series", {"name": series["prefix"]}):
            doc = frappe.get_doc({
                "doctype": "Naming Series",
                "name": series["prefix"],
                "prefix": series["prefix"],
                "description": series["description"]
            })
            doc.insert(ignore_permissions=True)
            print(f"Created naming series: {series['prefix']}")

def setup_default_permissions():
    """Set up default role permissions"""
    # Define role-based permissions for each doctype
    permissions_map = {
        "Project": [
            {"role": "Project Manager", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 1},
            {"role": "Fiber Technician", "permlevel": 0, "read": 1, "write": 1, "create": 0, "delete": 0},
            {"role": "Installation Supervisor", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 0}
        ],
        "Task": [
            {"role": "Project Manager", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 1},
            {"role": "Fiber Technician", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 0},
            {"role": "Installation Supervisor", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 0}
        ],
        "Crew Member": [
            {"role": "HR Manager", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 1},
            {"role": "Project Manager", "permlevel": 0, "read": 1, "write": 1, "create": 0, "delete": 0},
            {"role": "Installation Supervisor", "permlevel": 0, "read": 1, "write": 1, "create": 0, "delete": 0}
        ],
        "Permit": [
            {"role": "Permit Coordinator", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 1},
            {"role": "Project Manager", "permlevel": 0, "read": 1, "write": 1, "create": 1, "delete": 0}
        ]
    }
    
    for doctype, perms in permissions_map.items():
        for perm in perms:
            # Check if permission already exists
            existing = frappe.db.exists("Custom DocPerm", {
                "parent": doctype,
                "role": perm["role"],
                "permlevel": perm["permlevel"]
            })
            
            if not existing:
                try:
                    doc = frappe.get_doc({
                        "doctype": "Custom DocPerm",
                        "parent": doctype,
                        "parenttype": "DocType",
                        "parentfield": "permissions",
                        "role": perm["role"],
                        "permlevel": perm["permlevel"],
                        "read": perm["read"],
                        "write": perm["write"],
                        "create": perm["create"],
                        "delete": perm["delete"]
                    })
                    doc.insert(ignore_permissions=True)
                    print(f"Added permission for {perm['role']} on {doctype}")
                except Exception as e:
                    print(f"Error adding permission for {perm['role']} on {doctype}: {e}")

def create_workspaces():
    """Create custom workspaces for fiber management"""
    workspace_data = {
        "name": "Fiber Management",
        "title": "Fiber Management",
        "icon": "fiber-optic",
        "description": "Comprehensive fiber optic infrastructure management",
        "shortcuts": [
            {"label": "Projects", "link_to": "Project", "type": "DocType"},
            {"label": "Tasks", "link_to": "Task", "type": "DocType"},
            {"label": "Fiber Routes", "link_to": "Fiber Route", "type": "DocType"},
            {"label": "Crew Members", "link_to": "Crew Member", "type": "DocType"},
            {"label": "Permits", "link_to": "Permit", "type": "DocType"},
            {"label": "Daily Reports", "link_to": "Daily Report", "type": "DocType"}
        ]
    }
    
    if not frappe.db.exists("Workspace", "Fiber Management"):
        try:
            workspace = frappe.get_doc({
                "doctype": "Workspace",
                "name": workspace_data["name"],
                "title": workspace_data["title"],
                "icon": workspace_data["icon"],
                "description": workspace_data["description"],
                "public": 1
            })
            
            # Add shortcuts
            for shortcut in workspace_data["shortcuts"]:
                workspace.append("shortcuts", {
                    "label": shortcut["label"],
                    "link_to": shortcut["link_to"],
                    "type": shortcut["type"]
                })
            
            workspace.insert(ignore_permissions=True)
            print("Created Fiber Management workspace")
            
        except Exception as e:
            print(f"Error creating workspace: {e}")


