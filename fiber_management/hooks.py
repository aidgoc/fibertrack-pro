from . import __version__ as app_version

app_name = "fiber_management"
app_title = "Fiber Management"
app_publisher = "Your Company"
app_description = "Comprehensive fiber optic infrastructure management system"
app_icon = "octicon octicon-file-directory"
app_color = "grey"
app_email = "support@yourcompany.com"
app_license = "MIT"
app_version = "1.0.0"
frappe_version = "16.0.0"
required_apps = ["frappe"]

# v16 feature flags
enable_api_v2 = True
enable_realtime_events = True
enable_background_jobs = True

# Deprecated behavior disabled
doc_events_old_format = False
legacy_permissions = False

# Type annotations are enabled by default in Frappe v16
type_annotations = True

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/fiber_management/css/fiber_management.css"
# app_include_js = "/assets/fiber_management/js/fiber_management.js"

# include js, css files in header of web template
# web_include_css = "/assets/fiber_management/css/fiber_management.css"
# web_include_js = "/assets/fiber_management/js/fiber_management.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "fiber_management/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Installation
# ------------

# before_install = "fiber_management.install.before_install"
# after_install = "fiber_management.install.after_install"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "fiber_management.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
#	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"fiber_management.tasks.all"
# 	],
# 	"daily": [
# 		"fiber_management.tasks.daily"
# 	],
# 	"hourly": [
# 		"fiber_management.tasks.hourly"
# 	],
# 	"weekly": [
# 		"fiber_management.tasks.weekly"
# 	]
# 	"monthly": [
# 		"fiber_management.tasks.monthly"
# 	]
# }

# Testing
# -------

# before_tests = "fiber_management.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "fiber_management.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "fiber_management.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]


