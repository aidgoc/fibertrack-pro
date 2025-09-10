# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt
from geopy.distance import geodesic

class FiberRoute(Document):
    def validate(self):
        """Validate route data and calculate distances"""
        self.validate_coordinates()
        self.calculate_total_distance()
        self.validate_waypoint_sequence()
    
    def validate_coordinates(self):
        """Validate coordinate ranges"""
        if self.start_point_lat:
            if not (-90 <= flt(self.start_point_lat) <= 90):
                frappe.throw("Start point latitude must be between -90 and 90 degrees")
        
        if self.start_point_lng:
            if not (-180 <= flt(self.start_point_lng) <= 180):
                frappe.throw("Start point longitude must be between -180 and 180 degrees")
        
        if self.end_point_lat:
            if not (-90 <= flt(self.end_point_lat) <= 90):
                frappe.throw("End point latitude must be between -90 and 90 degrees")
        
        if self.end_point_lng:
            if not (-180 <= flt(self.end_point_lng) <= 180):
                frappe.throw("End point longitude must be between -180 and 180 degrees")
    
    def calculate_total_distance(self):
        """Calculate total route distance from waypoints or start/end points"""
        if self.waypoints and len(self.waypoints) > 1:
            # Calculate from waypoints
            total_distance = 0
            sorted_waypoints = sorted(self.waypoints, key=lambda x: x.sequence_number or 0)
            
            for i in range(1, len(sorted_waypoints)):
                if (sorted_waypoints[i-1].latitude and sorted_waypoints[i-1].longitude and
                    sorted_waypoints[i].latitude and sorted_waypoints[i].longitude):
                    
                    point1 = (flt(sorted_waypoints[i-1].latitude), flt(sorted_waypoints[i-1].longitude))
                    point2 = (flt(sorted_waypoints[i].latitude), flt(sorted_waypoints[i].longitude))
                    
                    distance = geodesic(point1, point2).kilometers
                    total_distance += distance
            
            self.total_distance = total_distance
            
        elif (self.start_point_lat and self.start_point_lng and 
              self.end_point_lat and self.end_point_lng):
            # Calculate from start/end points
            start_point = (flt(self.start_point_lat), flt(self.start_point_lng))
            end_point = (flt(self.end_point_lat), flt(self.end_point_lng))
            
            distance = geodesic(start_point, end_point).kilometers
            self.total_distance = distance
    
    def validate_waypoint_sequence(self):
        """Ensure waypoint sequence numbers are unique and sequential"""
        if self.waypoints:
            sequence_numbers = []
            for waypoint in self.waypoints:
                if waypoint.sequence_number:
                    if waypoint.sequence_number in sequence_numbers:
                        frappe.throw(f"Duplicate sequence number {waypoint.sequence_number} found in waypoints")
                    sequence_numbers.append(waypoint.sequence_number)
                else:
                    frappe.throw(f"Waypoint {waypoint.waypoint_name} is missing sequence number")
    
    def on_update(self):
        """Update project route status when route is updated"""
        if self.project:
            self.update_project_route_status()
    
    def update_project_route_status(self):
        """Update related project with route completion status"""
        try:
            project_doc = frappe.get_doc("Project", self.project)
            
            # Get all routes for this project
            routes = frappe.get_all("Fiber Route", 
                                  filters={"project": self.project, "docstatus": ["!=", 2]},
                                  fields=["status", "total_distance"])
            
            if routes:
                completed_routes = len([r for r in routes if r.status == "Completed"])
                total_routes = len(routes)
                total_distance = sum([flt(r.total_distance) for r in routes if r.total_distance])
                
                # Update project custom fields
                project_doc.custom_total_routes = total_routes
                project_doc.custom_completed_routes = completed_routes
                project_doc.custom_route_completion_percentage = (completed_routes / total_routes) * 100 if total_routes > 0 else 0
                project_doc.custom_total_route_distance = total_distance
                
                # Update overall project status based on route completion
                if completed_routes == total_routes and total_routes > 0:
                    if project_doc.custom_route_status != "Completed":
                        project_doc.custom_route_status = "Completed"
                elif completed_routes > 0:
                    if project_doc.custom_route_status != "In Progress":
                        project_doc.custom_route_status = "In Progress"
                else:
                    if project_doc.custom_route_status != "Planned":
                        project_doc.custom_route_status = "Planned"
                
                project_doc.save(ignore_permissions=True)
                
        except Exception as e:
            frappe.log_error(f"Failed to update project route status: {str(e)}")
    
    def get_route_geojson(self):
        """Generate GeoJSON representation of the route"""
        if not self.waypoints:
            return None
        
        sorted_waypoints = sorted(self.waypoints, key=lambda x: x.sequence_number or 0)
        
        # Create LineString geometry from waypoints
        coordinates = []
        for waypoint in sorted_waypoints:
            if waypoint.latitude and waypoint.longitude:
                coord = [flt(waypoint.longitude), flt(waypoint.latitude)]
                if waypoint.elevation:
                    coord.append(flt(waypoint.elevation))
                coordinates.append(coord)
        
        if len(coordinates) < 2:
            return None
        
        geojson = {
            "type": "Feature",
            "properties": {
                "name": self.route_name,
                "route_type": self.route_type,
                "status": self.status,
                "total_distance": self.total_distance,
                "installation_method": self.installation_method,
                "cable_type": self.cable_type
            },
            "geometry": {
                "type": "LineString",
                "coordinates": coordinates
            }
        }
        
        return geojson
    
    def get_waypoints_geojson(self):
        """Generate GeoJSON representation of waypoints"""
        if not self.waypoints:
            return None
        
        features = []
        
        for waypoint in self.waypoints:
            if waypoint.latitude and waypoint.longitude:
                feature = {
                    "type": "Feature",
                    "properties": {
                        "name": waypoint.waypoint_name,
                        "type": waypoint.waypoint_type,
                        "sequence": waypoint.sequence_number,
                        "elevation": waypoint.elevation,
                        "equipment_type": waypoint.equipment_type,
                        "notes": waypoint.notes
                    },
                    "geometry": {
                        "type": "Point",
                        "coordinates": [flt(waypoint.longitude), flt(waypoint.latitude)]
                    }
                }
                features.append(feature)
        
        if not features:
            return None
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
    
    def export_to_kml(self):
        """Export route to KML format"""
        kml_template = """<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{route_name}</name>
    <description>Fiber Route: {route_name}</description>
    
    <Style id="routeStyle">
      <LineStyle>
        <color>ff0000ff</color>
        <width>4</width>
      </LineStyle>
    </Style>
    
    <Style id="waypointStyle">
      <IconStyle>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/paddle/blu-circle.png</href>
        </Icon>
      </IconStyle>
    </Style>
    
    {waypoint_placemarks}
    
    <Placemark>
      <name>{route_name} Path</name>
      <description>Route Type: {route_type}, Status: {status}</description>
      <styleUrl>#routeStyle</styleUrl>
      <LineString>
        <coordinates>{coordinates}</coordinates>
      </LineString>
    </Placemark>
  </Document>
</kml>"""
        
        waypoint_placemarks = ""
        coordinates = []
        
        if self.waypoints:
            sorted_waypoints = sorted(self.waypoints, key=lambda x: x.sequence_number or 0)
            
            for waypoint in sorted_waypoints:
                if waypoint.latitude and waypoint.longitude:
                    # Add waypoint placemark
                    waypoint_placemarks += f"""
    <Placemark>
      <name>{waypoint.waypoint_name}</name>
      <description>Type: {waypoint.waypoint_type}, Sequence: {waypoint.sequence_number}</description>
      <styleUrl>#waypointStyle</styleUrl>
      <Point>
        <coordinates>{waypoint.longitude},{waypoint.latitude},{waypoint.elevation or 0}</coordinates>
      </Point>
    </Placemark>"""
                    
                    # Add to route coordinates
                    coordinates.append(f"{waypoint.longitude},{waypoint.latitude},{waypoint.elevation or 0}")
        
        return kml_template.format(
            route_name=self.route_name,
            route_type=self.route_type or "Unknown",
            status=self.status or "Unknown",
            waypoint_placemarks=waypoint_placemarks,
            coordinates=" ".join(coordinates)
        )


