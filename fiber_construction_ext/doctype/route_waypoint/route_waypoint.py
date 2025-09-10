# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

class RouteWaypoint(Document):
    def validate(self):
        """Validate waypoint data"""
        self.validate_coordinates()
        self.validate_sequence_number()
    
    def validate_coordinates(self):
        """Validate coordinate ranges"""
        if self.latitude:
            if not (-90 <= flt(self.latitude) <= 90):
                frappe.throw("Latitude must be between -90 and 90 degrees")
        
        if self.longitude:
            if not (-180 <= flt(self.longitude) <= 180):
                frappe.throw("Longitude must be between -180 and 180 degrees")
    
    def validate_sequence_number(self):
        """Validate sequence number is positive"""
        if self.sequence_number and flt(self.sequence_number) <= 0:
            frappe.throw("Sequence number must be positive")
    
    def get_coordinates(self):
        """Get coordinates as tuple"""
        return (flt(self.latitude), flt(self.longitude))
    
    def get_coordinates_with_elevation(self):
        """Get coordinates with elevation as tuple"""
        return (flt(self.latitude), flt(self.longitude), flt(self.elevation or 0))
    
    def calculate_distance_to(self, other_waypoint):
        """Calculate distance to another waypoint using geodesic calculation"""
        from geopy.distance import geodesic
        
        point1 = self.get_coordinates()
        point2 = other_waypoint.get_coordinates()
        
        return geodesic(point1, point2).kilometers
    
    def get_geojson_point(self):
        """Get GeoJSON representation of waypoint"""
        return {
            "type": "Feature",
            "properties": {
                "name": self.waypoint_name,
                "type": self.waypoint_type,
                "sequence": self.sequence_number,
                "elevation": self.elevation,
                "equipment_type": self.equipment_type,
                "depth": self.depth,
                "soil_type": self.soil_type,
                "notes": self.notes
            },
            "geometry": {
                "type": "Point",
                "coordinates": [flt(self.longitude), flt(self.latitude)]
            }
        }


