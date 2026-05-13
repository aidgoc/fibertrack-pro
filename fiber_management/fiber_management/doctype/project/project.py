# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Project(Document):
	def before_save(self):
		"""Update GPS coordinates display field"""
		if self.latitude and self.longitude:
			self.gps_coordinates = f"{self.latitude}, {self.longitude}"
		
		# Set system fields
		if self.is_new():
			self.created_by = frappe.session.user
			self.created_date = frappe.utils.now()
		self.modified_by = frappe.session.user
		self.modified_date = frappe.utils.now()
	
	def validate(self):
		"""Validate project data"""
		if self.expected_end_date and self.start_date:
			if self.expected_end_date < self.start_date:
				frappe.throw("Expected end date cannot be before start date")
		
		if self.actual_end_date and self.start_date:
			if self.actual_end_date < self.start_date:
				frappe.throw("Actual end date cannot be before start date")
		
		if self.completion_percentage:
			if self.completion_percentage < 0 or self.completion_percentage > 100:
				frappe.throw("Completion percentage must be between 0 and 100")
	
	def on_update(self):
		"""Update related documents when project is updated"""
		# Update task statuses if project is completed or cancelled
		if self.status in ["Completed", "Cancelled"]:
			tasks = frappe.get_all("Task", 
				filters={"project": self.name, "status": ["not in", ["Completed", "Cancelled"]]},
				fields=["name"])
			
			for task in tasks:
				task_doc = frappe.get_doc("Task", task.name)
				if self.status == "Completed":
					task_doc.status = "Completed"
				elif self.status == "Cancelled":
					task_doc.status = "Cancelled"
				task_doc.save(ignore_permissions=True)
	
	def get_dashboard_data(self):
		"""Return dashboard data for project"""
		return {
			'fieldname': 'project',
			'transactions': [
				{
					'label': 'Project Management',
					'items': ['Task', 'Daily Report', 'Permit']
				},
				{
					'label': 'Infrastructure',
					'items': ['Fiber Route']
				},
				{
					'label': 'Team',
					'items': ['Crew Member']
				}
			]
		}


