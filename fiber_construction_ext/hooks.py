from . import __version__ as app_version
from frappe import _

app_name = "fiber_construction_ext"
app_title = "Fiber Construction Ext"
app_publisher = "Your Company"
app_description = "Fiber Optic Construction Management Extension"
app_email = "admin@yourcompany.com"
app_license = "MIT"
app_version = "1.0.0"
frappe_version = "16.0.0"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/fiber_construction_ext/css/fiber_construction_ext.css"
# app_include_js = "/assets/fiber_construction_ext/js/fiber_construction_ext.js"

# include js, css files in header of web template
# web_include_css = "/assets/fiber_construction_ext/css/fiber_construction_ext.css"
# web_include_js = "/assets/fiber_construction_ext/js/fiber_construction_ext.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "fiber_construction_ext/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "Project": "public/js/project_extension.js",
    "Task": "public/js/task_extension.js",
    "Permit": "public/js/permit.js",
    "Quality Inspection": "public/js/quality_inspection.js"
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "fiber_construction_ext.utils.jinja_methods",
# 	"filters": "fiber_construction_ext.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "fiber_construction_ext.install.before_install"
after_install = "fiber_construction_ext.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "fiber_construction_ext.uninstall.before_uninstall"
# after_uninstall = "fiber_construction_ext.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "fiber_construction_ext.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
    "Permit": "fiber_construction_ext.automation.permissions.get_permit_query_conditions",
    "Quality Inspection": "fiber_construction_ext.automation.permissions.get_quality_inspection_query_conditions",
    "Fiber Route": "fiber_construction_ext.automation.permissions.get_fiber_route_query_conditions"
}

has_permission = {
    "Permit": "fiber_construction_ext.automation.permissions.has_permit_permission",
    "Quality Inspection": "fiber_construction_ext.automation.permissions.has_quality_inspection_permission"
}

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
    "Permit": {
        "validate": "fiber_construction_ext.automation.permit_notifications.permit_approval_required",
        "on_update": "fiber_construction_ext.automation.permit_notifications.permit_approval_required",
        "on_submit": "fiber_construction_ext.automation.permit_notifications.permit_approval_required",
        "on_cancel": "fiber_construction_ext.automation.permit_notifications.permit_approval_required"
    },
    "Quality Inspection": {
        "validate": [
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_failed",
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_passed"
        ],
        "on_update": [
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_failed",
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_passed"
        ],
        "on_submit": [
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_failed",
            "fiber_construction_ext.automation.quality_notifications.quality_inspection_passed"
        ]
    },
    "Project": {
        "validate": "fiber_construction_ext.automation.project_notifications.project_milestone_reached",
        "on_update": "fiber_construction_ext.automation.project_notifications.project_milestone_reached"
    },
    "Task": {
        "on_update": "fiber_construction_ext.automation.task_automation.task_progress_update"
    }
}

# Scheduled Tasks
# ---------------

scheduler_events = {
    # "all": [
    # 	"fiber_construction_ext.tasks.all"
    # ],
    "daily": [
        "fiber_construction_ext.automation.permit_notifications.permit_expiry_warning",
        "fiber_construction_ext.automation.permit_notifications.auto_expire_permits",
        "fiber_construction_ext.automation.project_notifications.project_overdue_alert",
        "fiber_construction_ext.automation.scheduled_tasks.daily_quality_checks",
        "fiber_construction_ext.automation.scheduled_tasks.daily_maintenance_reminders"
    ],
    "hourly": [
        "fiber_construction_ext.automation.scheduled_tasks.hourly_status_sync"
    ],
    "weekly": [
        "fiber_construction_ext.automation.scheduled_tasks.weekly_project_reports",
        "fiber_construction_ext.automation.scheduled_tasks.weekly_quality_reports"
    ],
    "monthly": [
        "fiber_construction_ext.automation.scheduled_tasks.monthly_compliance_reports"
    ]
    # "cron": {
    # 	"0 10 * * *": [
    # 		"fiber_construction_ext.tasks.daily_task"
    # 	]
    # }
}

# Testing
# -------

# before_tests = "fiber_construction_ext.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "fiber_construction_ext.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "fiber_construction_ext.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["fiber_construction_ext.utils.before_request"]
# after_request = ["fiber_construction_ext.utils.after_request"]

# Job Events
# ----------
# before_job = ["fiber_construction_ext.utils.before_job"]
# after_job = ["fiber_construction_ext.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"partial": 1,
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"fiber_construction_ext.auth.validate"
# ]

# Automatically update python controller files with type annotations for Frappe
# It is enabled by default in the latest version of Frappe
# Type checking is also done in the CI workflows
# For backwards compatibility, you can disable type annotation updates
type_annotations = True

# Enable new v16 features
enable_api_v2 = True
enable_realtime_events = True
enable_background_jobs = True

# Deprecated features disabled
doc_events_old_format = False
legacy_permissions = False

# Website Route Rules
# --------------------

website_route_rules = [
    {"from_route": "/fiber_mapping/<path:app_path>", "to_route": "fiber_mapping"},
    {"from_route": "/forms/<path:app_path>", "to_route": "forms"},
    {"from_route": "/field/<path:app_path>", "to_route": "field"}
]

# Workflow Automation
# -------------------

workflow_state_methods = {
    "Permit": {
        "Submitted": "fiber_construction_ext.automation.workflow_handlers.permit_submitted",
        "Under Review": "fiber_construction_ext.automation.workflow_handlers.permit_under_review",
        "Approved": "fiber_construction_ext.automation.workflow_handlers.permit_approved",
        "Rejected": "fiber_construction_ext.automation.workflow_handlers.permit_rejected"
    },
    "Quality Inspection": {
        "Scheduled": "fiber_construction_ext.automation.workflow_handlers.quality_inspection_scheduled",
        "In Progress": "fiber_construction_ext.automation.workflow_handlers.quality_inspection_in_progress",
        "Completed": "fiber_construction_ext.automation.workflow_handlers.quality_inspection_completed",
        "Passed": "fiber_construction_ext.automation.workflow_handlers.quality_inspection_passed",
        "Failed": "fiber_construction_ext.automation.workflow_handlers.quality_inspection_failed"
    },
    "Project": {
        "Design Phase": "fiber_construction_ext.automation.workflow_handlers.project_design_phase",
        "Permits Pending": "fiber_construction_ext.automation.workflow_handlers.project_permits_pending",
        "Construction": "fiber_construction_ext.automation.workflow_handlers.project_construction",
        "Testing": "fiber_construction_ext.automation.workflow_handlers.project_testing",
        "Completed": "fiber_construction_ext.automation.workflow_handlers.project_completed"
    }
}

# Email Notification Templates
# ----------------------------

standard_email_templates = [
    "Permit Approval Required",
    "Permit Approved",
    "Permit Rejected", 
    "Permit Expiry Warning",
    "Quality Inspection Failed",
    "Quality Inspection Passed",
    "Project Milestone Reached",
    "Project Overdue Alert"
]

# Custom Fields
# -------------

custom_fields = {
    "Project": [
        {
            "fieldname": "custom_milestone_state",
            "label": "Milestone State",
            "fieldtype": "Select",
            "options": "\nPlanning\nDesign Phase\nPermits Pending\nConstruction\nTesting\nCompleted\nOn Hold\nCancelled",
            "insert_after": "status",
            "read_only": 1
        },
        {
            "fieldname": "custom_fiber_type",
            "label": "Fiber Type",
            "fieldtype": "Select", 
            "options": "\nSingle Mode\nMulti Mode\nHybrid",
            "insert_after": "project_type"
        },
        {
            "fieldname": "custom_installation_method",
            "label": "Installation Method",
            "fieldtype": "Select",
            "options": "\nUnderground\nAerial\nDirect Burial\nMicrotrenching\nConduit",
            "insert_after": "custom_fiber_type"
        },
        {
            "fieldname": "custom_start_latitude",
            "label": "Start Latitude",
            "fieldtype": "Float",
            "precision": "8",
            "insert_after": "custom_installation_method"
        },
        {
            "fieldname": "custom_start_longitude", 
            "label": "Start Longitude",
            "fieldtype": "Float",
            "precision": "8",
            "insert_after": "custom_start_latitude"
        },
        {
            "fieldname": "custom_end_latitude",
            "label": "End Latitude", 
            "fieldtype": "Float",
            "precision": "8",
            "insert_after": "custom_start_longitude"
        },
        {
            "fieldname": "custom_end_longitude",
            "label": "End Longitude",
            "fieldtype": "Float", 
            "precision": "8",
            "insert_after": "custom_end_latitude"
        },
        {
            "fieldname": "custom_route_distance",
            "label": "Route Distance (km)",
            "fieldtype": "Float",
            "precision": "3",
            "insert_after": "custom_end_longitude",
            "read_only": 1
        },
        {
            "fieldname": "custom_route_status",
            "label": "Route Status",
            "fieldtype": "Select",
            "options": "\nPlanned\nSurveyed\nIn Progress\nCompleted",
            "insert_after": "custom_route_distance"
        }
    ],
    "Task": [
        {
            "fieldname": "custom_task_type",
            "label": "Task Type",
            "fieldtype": "Select",
            "options": "\nConstruction\nInstallation\nTesting\nMaintenance\nInspection\nDocumentation",
            "insert_after": "subject"
        },
        {
            "fieldname": "custom_task_latitude",
            "label": "Task Latitude",
            "fieldtype": "Float",
            "precision": "8",
            "insert_after": "custom_task_type"
        },
        {
            "fieldname": "custom_task_longitude",
            "label": "Task Longitude", 
            "fieldtype": "Float",
            "precision": "8",
            "insert_after": "custom_task_latitude"
        },
        {
            "fieldname": "custom_equipment_id",
            "label": "Related Equipment",
            "fieldtype": "Link",
            "options": "Fiber Equipment",
            "insert_after": "custom_task_longitude"
        },
        {
            "fieldname": "custom_splice_point_id",
            "label": "Related Splice Point",
            "fieldtype": "Link",
            "options": "Splice Point", 
            "insert_after": "custom_equipment_id"
        }
    ]
}