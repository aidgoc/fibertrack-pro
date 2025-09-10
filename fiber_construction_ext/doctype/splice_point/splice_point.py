# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

class SplicePoint(Document):
    def validate(self):
        """Validate splice point data"""
        self.validate_coordinates()
        self.validate_splice_loss()
        self.validate_fiber_count()
    
    def validate_coordinates(self):
        """Validate coordinate ranges"""
        if self.latitude:
            if not (-90 <= flt(self.latitude) <= 90):
                frappe.throw("Latitude must be between -90 and 90 degrees")
        
        if self.longitude:
            if not (-180 <= flt(self.longitude) <= 180):
                frappe.throw("Longitude must be between -180 and 180 degrees")
    
    def validate_splice_loss(self):
        """Validate splice loss values"""
        if self.splice_loss and flt(self.splice_loss) < 0:
            frappe.throw("Splice loss cannot be negative")
        
        # Check for reasonable splice loss values (typically < 1.0 dB)
        if self.splice_loss and flt(self.splice_loss) > 1.0:
            frappe.msgprint("Warning: Splice loss is unusually high (> 1.0 dB)", alert=True)
    
    def validate_fiber_count(self):
        """Validate fiber count"""
        if self.fiber_count and flt(self.fiber_count) <= 0:
            frappe.throw("Fiber count must be positive")
    
    def get_coordinates(self):
        """Get coordinates as tuple"""
        return (flt(self.latitude), flt(self.longitude))
    
    def get_coordinates_with_elevation(self):
        """Get coordinates with elevation as tuple"""
        return (flt(self.latitude), flt(self.longitude), flt(self.elevation or 0))
    
    def calculate_distance_to(self, other_splice):
        """Calculate distance to another splice point using geodesic calculation"""
        from geopy.distance import geodesic
        
        point1 = self.get_coordinates()
        point2 = other_splice.get_coordinates()
        
        return geodesic(point1, point2).kilometers
    
    def get_geojson_point(self):
        """Get GeoJSON representation of splice point"""
        return {
            "type": "Feature",
            "properties": {
                "name": self.splice_name,
                "type": self.splice_type,
                "status": self.status,
                "project": self.project,
                "route": self.route,
                "fiber_count": self.fiber_count,
                "splice_loss": self.splice_loss,
                "splice_method": self.splice_method,
                "enclosure_type": self.enclosure_type,
                "installation_date": str(self.installation_date) if self.installation_date else None,
                "tested_date": str(self.tested_date) if self.tested_date else None,
                "installer": self.installer,
                "tester": self.tester
            },
            "geometry": {
                "type": "Point",
                "coordinates": [flt(self.longitude), flt(self.latitude)]
            }
        }
    
    def get_quality_status(self):
        """Get quality status based on splice loss and test results"""
        if not self.splice_loss:
            return "Not Tested"
        
        loss = flt(self.splice_loss)
        
        if loss <= 0.1:
            return "Excellent"
        elif loss <= 0.3:
            return "Good"
        elif loss <= 0.5:
            return "Acceptable"
        elif loss <= 1.0:
            return "Poor"
        else:
            return "Failed"
    
    def needs_retesting(self):
        """Check if splice point needs retesting"""
        # Needs retesting if loss is too high or status indicates failure
        if self.status in ["Failed", "Rework Required"]:
            return True
        
        if self.splice_loss and flt(self.splice_loss) > 0.5:
            return True
        
        return False
    
    def create_test_task(self):
        """Create testing task for this splice point"""
        if self.project and self.needs_retesting():
            task_doc = frappe.new_doc("Task")
            task_doc.subject = f"Test Splice: {self.splice_name}"
            task_doc.project = self.project
            task_doc.description = f"Test and verify splice point: {self.splice_name}"
            task_doc.custom_splice_point_id = self.name
            task_doc.custom_task_type = "Testing"
            task_doc.priority = "High" if self.status == "Failed" else "Medium"
            
            # Add location if available
            if self.latitude and self.longitude:
                task_doc.custom_task_latitude = self.latitude
                task_doc.custom_task_longitude = self.longitude
            
            task_doc.insert()
            
            return task_doc.name
        
        return None
    
    def get_splice_documentation(self):
        """Generate documentation for the splice point"""
        doc = {
            "splice_info": {
                "name": self.splice_name,
                "type": self.splice_type,
                "method": self.splice_method,
                "fiber_count": self.fiber_count,
                "enclosure_type": self.enclosure_type
            },
            "location": {
                "latitude": self.latitude,
                "longitude": self.longitude,
                "elevation": self.elevation,
                "installation_depth": self.installation_depth
            },
            "performance": {
                "splice_loss": self.splice_loss,
                "quality_status": self.get_quality_status(),
                "tested_date": self.tested_date,
                "tester": self.tester
            },
            "cables": {
                "incoming": self.incoming_cable,
                "outgoing": self.outgoing_cable
            },
            "installation": {
                "date": self.installation_date,
                "installer": self.installer,
                "equipment_used": self.equipment_used
            },
            "test_results": self.test_results,
            "notes": self.notes
        }
        
        return doc


