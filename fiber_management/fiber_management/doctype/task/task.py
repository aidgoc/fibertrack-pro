# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now, today

class Task(Document):
	def before_save(self):
		"""Set system fields and auto-assign dates"""
		# Set system fields
		if self.is_new():
			self.created_by = frappe.session.user
			self.created_date = now()
		self.modified_by = frappe.session.user
		self.modified_date = now()
		
		# Auto-set assignment date if assigned_to is set
		if self.assigned_to and not self.assigned_date:
			self.assigned_date = now()
			self.assigned_by = frappe.session.user
		
		# Auto-set actual end date when task is completed
		if self.status == "Completed" and not self.actual_end_date:
			self.actual_end_date = today()
			self.completion_percentage = 100
	
	def validate(self):
		"""Validate task data"""
		# Date validations
		if self.expected_end_date and self.start_date:
			if self.expected_end_date < self.start_date:
				frappe.throw("Expected end date cannot be before start date")
		
		if self.actual_end_date and self.start_date:
			if self.actual_end_date < self.start_date:
				frappe.throw("Actual end date cannot be before start date")
		
		# Completion percentage validation
		if self.completion_percentage:
			if self.completion_percentage < 0 or self.completion_percentage > 100:
				frappe.throw("Completion percentage must be between 0 and 100")
		
		# Status-specific validations
		if self.status == "Completed":
			if not self.completion_notes:
				frappe.throw("Completion notes are required when marking task as completed")
		
		# Parent task validation
		if self.parent_task:
			if self.parent_task == self.name:
				frappe.throw("Task cannot be its own parent")
			
			# Check for circular references
			self._check_circular_reference()
	
	def _check_circular_reference(self):
		"""Check for circular references in parent-child task relationships"""
		visited = set()
		current = self.parent_task
		
		while current:
			if current in visited:
				frappe.throw("Circular reference detected in task hierarchy")
			visited.add(current)
			
			parent_doc = frappe.get_doc("Task", current)
			current = parent_doc.parent_task
	
	def on_update(self):
		"""Handle task updates"""
		# Update project completion percentage
		self._update_project_progress()
		
		# Send notifications for status changes
		if self.has_value_changed("status"):
			self._send_status_notification()
	
	def _update_project_progress(self):
		"""Update project completion percentage based on task progress"""
		if self.project:
			project_tasks = frappe.get_all("Task", 
				filters={"project": self.project},
				fields=["completion_percentage"])
			
			if project_tasks:
				total_completion = sum(task.completion_percentage or 0 for task in project_tasks)
				avg_completion = total_completion / len(project_tasks)
				
				project_doc = frappe.get_doc("Project", self.project)
				project_doc.completion_percentage = avg_completion
				project_doc.save(ignore_permissions=True)
	
	def _send_status_notification(self):
		"""Send notification when task status changes"""
		if self.assigned_to and self.assigned_to != frappe.session.user:
			# Create notification for assigned user
			frappe.publish_realtime(
				event="task_status_updated",
				message={
					"task": self.name,
					"task_name": self.task_name,
					"status": self.status,
					"project": self.project
				},
				user=self.assigned_to
			)
	
	def get_permission_query_conditions(user):
		"""Return permission query conditions for user"""
		if not user:
			user = frappe.session.user
		
		# System Manager can see all tasks
		if "System Manager" in frappe.get_roles(user):
			return ""
		
		# Project Manager can see tasks in their projects
		if "Project Manager" in frappe.get_roles(user):
			projects = frappe.get_all("Project", 
				filters={"project_manager": user},
				pluck="name")
			if projects:
				return f"`tabTask`.project in ({', '.join(['%s'] * len(projects))})" % tuple(projects)
		
		# Users can see tasks assigned to them
		return f"`tabTask`.assigned_to = '{user}'"
	
	def has_permission(doc, user):
		"""Check if user has permission for this task"""
		if not user:
			user = frappe.session.user
		
		# System Manager has all permissions
		if "System Manager" in frappe.get_roles(user):
			return True
		
		# Check if user is assigned to the task
		if doc.assigned_to == user:
			return True
		
		# Check if user is project manager for the project
		if doc.project:
			project = frappe.get_doc("Project", doc.project)
			if project.project_manager == user:
				return True
		
		return False


