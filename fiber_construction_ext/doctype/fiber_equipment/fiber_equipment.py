# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, add_days, getdate
from datetime import datetime

class FiberEquipment(Document):
    def validate(self):
        """Validate equipment data"""
        self.validate_coordinates()
        self.calculate_next_maintenance()
    
    def validate_coordinates(self):
        """Validate coordinate ranges"""
        if self.latitude:
            if not (-90 <= flt(self.latitude) <= 90):
                frappe.throw("Latitude must be between -90 and 90 degrees")
        
        if self.longitude:
            if not (-180 <= flt(self.longitude) <= 180):
                frappe.throw("Longitude must be between -180 and 180 degrees")
    
    def calculate_next_maintenance(self):
        """Calculate next maintenance date based on schedule and last maintenance"""
        if self.maintenance_schedule and self.last_maintenance_date:
            schedule_days = {
                'Monthly': 30,
                'Quarterly': 90,
                'Bi-Annual': 180,
                'Annual': 365
            }
            
            days_to_add = schedule_days.get(self.maintenance_schedule, 365)
            self.next_maintenance_date = add_days(self.last_maintenance_date, days_to_add)
        elif self.maintenance_schedule and self.installation_date:
            # If no last maintenance, calculate from installation date
            schedule_days = {
                'Monthly': 30,
                'Quarterly': 90,
                'Bi-Annual': 180,
                'Annual': 365
            }
            
            days_to_add = schedule_days.get(self.maintenance_schedule, 365)
            self.next_maintenance_date = add_days(self.installation_date, days_to_add)
    
    def is_maintenance_due(self):
        """Check if maintenance is due"""
        if self.next_maintenance_date:
            return getdate(self.next_maintenance_date) <= getdate()
        return False
    
    def is_warranty_expired(self):
        """Check if warranty has expired"""
        if self.warranty_expiry:
            return getdate(self.warranty_expiry) <= getdate()
        return False
    
    def get_coordinates(self):
        """Get coordinates as tuple"""
        if self.latitude and self.longitude:
            return (flt(self.latitude), flt(self.longitude))
        return None
    
    def get_coordinates_with_elevation(self):
        """Get coordinates with elevation as tuple"""
        if self.latitude and self.longitude:
            return (flt(self.latitude), flt(self.longitude), flt(self.elevation or 0))
        return None
    
    def calculate_distance_to(self, other_equipment):
        """Calculate distance to another equipment using geodesic calculation"""
        from geopy.distance import geodesic
        
        coords1 = self.get_coordinates()
        coords2 = other_equipment.get_coordinates()
        
        if coords1 and coords2:
            return geodesic(coords1, coords2).kilometers
        return None
    
    def get_geojson_point(self):
        """Get GeoJSON representation of equipment"""
        if not self.latitude or not self.longitude:
            return None
        
        return {
            "type": "Feature",
            "properties": {
                "name": self.equipment_name,
                "type": self.equipment_type,
                "status": self.status,
                "project": self.project,
                "manufacturer": self.manufacturer,
                "model": self.model,
                "serial_number": self.serial_number,
                "installation_date": str(self.installation_date) if self.installation_date else None,
                "maintenance_due": self.is_maintenance_due(),
                "warranty_expired": self.is_warranty_expired(),
                "fiber_count": self.fiber_count,
                "capacity": self.capacity
            },
            "geometry": {
                "type": "Point",
                "coordinates": [flt(self.longitude), flt(self.latitude)]
            }
        }
    
    def get_maintenance_alerts(self):
        """Get maintenance-related alerts"""
        alerts = []
        
        if self.is_maintenance_due():
            alerts.append({
                "type": "maintenance_due",
                "message": f"Maintenance is due for {self.equipment_name}",
                "severity": "warning",
                "due_date": self.next_maintenance_date
            })
        
        if self.is_warranty_expired():
            alerts.append({
                "type": "warranty_expired",
                "message": f"Warranty has expired for {self.equipment_name}",
                "severity": "info",
                "expiry_date": self.warranty_expiry
            })
        
        # Check if maintenance is overdue by more than 30 days
        if self.next_maintenance_date:
            overdue_days = (getdate() - getdate(self.next_maintenance_date)).days
            if overdue_days > 30:
                alerts.append({
                    "type": "maintenance_overdue",
                    "message": f"Maintenance is {overdue_days} days overdue for {self.equipment_name}",
                    "severity": "error",
                    "overdue_days": overdue_days
                })
        
        return alerts
    
    def create_maintenance_task(self):
        """Create maintenance task for this equipment"""
        if self.project and self.is_maintenance_due():
            task_doc = frappe.new_doc("Task")
            task_doc.subject = f"Maintenance: {self.equipment_name}"
            task_doc.project = self.project
            task_doc.description = f"Scheduled maintenance for {self.equipment_type}: {self.equipment_name}"
            task_doc.expected_start_date = getdate()
            task_doc.expected_end_date = add_days(getdate(), 1)
            task_doc.custom_equipment_id = self.name
            task_doc.custom_task_type = "Maintenance"
            task_doc.priority = "Medium" if not self.is_maintenance_due() else "High"
            
            # Add location if available
            if self.latitude and self.longitude:
                task_doc.custom_task_latitude = self.latitude
                task_doc.custom_task_longitude = self.longitude
            
            task_doc.insert()
            
            return task_doc.name
        
        return None


