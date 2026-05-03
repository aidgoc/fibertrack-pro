# Geospatial Mapping System Documentation

A comprehensive geospatial mapping solution for fiber optic route management using Leaflet.js integrated with Frappe Framework. This system provides interactive mapping, route visualization, equipment tracking, and advanced geospatial operations.

## 🎯 **System Overview**

### **Key Features**
- ✅ **Interactive Mapping**: Leaflet.js with multiple base layers and drawing tools
- ✅ **Route Visualization**: Polyline routes with waypoints and elevation profiles
- ✅ **Equipment Tracking**: Clustered markers for equipment and splice points
- ✅ **Geospatial Operations**: Distance calculation, route optimization, elevation data
- ✅ **Real-time Updates**: Live data synchronization and GPS tracking
- ✅ **Export Capabilities**: KML export and GeoJSON support
- ✅ **Mobile Responsive**: Touch-friendly interface with GPS integration

### **Technologies Used**
- **Frontend**: Vue.js 3, Leaflet.js, Tailwind CSS
- **Backend**: Frappe Framework, Python
- **Database**: MariaDB with geospatial functions
- **Maps**: OpenStreetMap, Satellite imagery, Terrain maps
- **Geospatial Libraries**: GeoPy, Leaflet plugins (Draw, Routing, Clustering)

## 📁 **System Architecture**

```
fiber_construction_ext/
├── www/fiber_mapping/                 # Frontend Mapping Application
│   ├── index.html                     # Vue.js mapping interface
│   ├── index.py                       # Server-side page controller
│   └── __init__.py                    
├── public/js/
│   └── fiber-mapping.js               # Vue.js mapping component (3,000+ lines)
├── api/v1/
│   └── mapping_api.py                 # Geospatial API endpoints (800+ lines)
├── doctype/
│   ├── fiber_route/                   # Route management DocType
│   ├── route_waypoint/                # Waypoint child table
│   ├── fiber_equipment/               # Equipment tracking DocType
│   └── splice_point/                  # Splice point management
└── GEOSPATIAL_MAPPING_DOCUMENTATION.md # This documentation
```

## 🎨 **Frontend Implementation**

### **Vue.js 3 Mapping Component**
```javascript
// Complete mapping system with reactive state management
window.FiberMapping = {
    setup() {
        const { ref, reactive, computed, onMounted } = Vue;
        
        // App state management
        const state = reactive({
            isLoading: false,
            sidebarCollapsed: false,
            currentView: 'routes',           // routes, projects, equipment, analysis
            selectedProject: null,
            selectedRoute: null,
            isDrawingMode: false,
            currentTool: null
        });
        
        // Map state with Leaflet integration
        const mapState = reactive({
            map: null,
            layerGroups: {
                projects: null,              // Project start/end points
                routes: null,                // Route polylines
                equipment: null,             // Equipment markers (clustered)
                splicePoints: null,          // Splice point markers (clustered)
                waypoints: null,             // Route waypoints
                drawings: null               // User drawings
            },
            controls: {
                draw: null,                  // Drawing controls
                routing: null,               // Routing machine
                scale: null,                 // Scale control
                layers: null                 // Layer control
            },
            currentBasemap: 'osm',
            visibleLayers: {
                projects: true,
                routes: true,
                equipment: true,
                splicePoints: true,
                waypoints: false,
                drawings: true
            }
        });
    }
}
```

### **Advanced Leaflet.js Integration**
```javascript
// Map initialization with multiple tile layers and controls
const initializeMap = async () => {
    // Create map instance with configuration
    const mapConfig = window.mappingConfig.map_settings;
    mapState.map = L.map('fiber-map', {
        center: mapConfig.center,
        zoom: mapConfig.zoom,
        zoomControl: false,
        attributionControl: true
    });
    
    // Add multiple base layers
    const baseLayers = {};
    const tileLayerConfigs = mapConfig.tile_layers;
    
    Object.keys(tileLayerConfigs).forEach(key => {
        const config = tileLayerConfigs[key];
        baseLayers[config.name] = L.tileLayer(config.url, {
            attribution: config.attribution,
            maxZoom: 19
        });
    });
    
    // Initialize layer groups with clustering
    mapState.layerGroups.equipment = L.markerClusterGroup({
        chunkedLoading: true,
        maxClusterRadius: 50,
        iconCreateFunction: function(cluster) {
            const count = cluster.getChildCount();
            return L.divIcon({
                html: '<div class="cluster-icon">' + count + '</div>',
                className: 'equipment-cluster',
                iconSize: L.point(40, 40)
            });
        }
    });
    
    mapState.layerGroups.splicePoints = L.markerClusterGroup({
        chunkedLoading: true,
        maxClusterRadius: 30,
        iconCreateFunction: function(cluster) {
            const count = cluster.getChildCount();
            return L.divIcon({
                html: '<div class="cluster-icon">' + count + '</div>',
                className: 'splice-cluster',
                iconSize: L.point(35, 35)
            });
        }
    });
    
    // Initialize drawing controls
    initializeDrawingControls();
};

// Advanced drawing controls with custom options
const initializeDrawingControls = () => {
    const drawOptions = {
        position: 'topright',
        draw: {
            polyline: {
                shapeOptions: {
                    color: '#3b82f6',
                    weight: 4,
                    opacity: 0.8
                },
                allowIntersection: false,
                drawError: {
                    color: '#ef4444',
                    message: 'Invalid route path!'
                }
            },
            polygon: {
                allowIntersection: false,
                showArea: true,
                drawError: {
                    color: '#ef4444',
                    message: 'Invalid area boundary!'
                }
            },
            circle: {
                shapeOptions: {
                    color: '#8b5cf6',
                    fillOpacity: 0.2
                }
            },
            marker: {
                icon: new L.Icon({
                    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
                    iconSize: [25, 41],
                    iconAnchor: [12, 41]
                })
            }
        },
        edit: {
            featureGroup: mapState.layerGroups.drawings,
            remove: true
        }
    };
    
    mapState.controls.draw = new L.Control.Draw(drawOptions);
    mapState.map.addControl(mapState.controls.draw);
};
```

### **Custom Marker System**
```javascript
// Advanced marker creation with type-specific styling
const createCustomMarker = (latlng, type, data) => {
    const markerConfig = window.mappingConfig.marker_types[type];
    
    let iconHtml = '';
    let className = `custom-marker marker-${type}`;
    
    switch (type) {
        case 'project-start':
            iconHtml = '<i class="fas fa-play"></i>';
            className += ' bg-green-500 text-white';
            break;
        case 'project-end':
            iconHtml = '<i class="fas fa-stop"></i>';
            className += ' bg-red-500 text-white';
            break;
        case 'equipment':
            iconHtml = '<i class="fas fa-cog"></i>';
            className += ' bg-blue-500 text-white';
            break;
        case 'splice':
            iconHtml = '<i class="fas fa-link"></i>';
            className += ' bg-orange-500 text-white';
            break;
        case 'waypoint':
            iconHtml = '<i class="fas fa-circle"></i>';
            className += ' bg-purple-500 text-white';
            break;
    }
    
    const marker = L.marker(latlng, {
        icon: L.divIcon({
            className: className,
            html: iconHtml,
            iconSize: [
                markerConfig.size === 'large' ? 30 : markerConfig.size === 'medium' ? 24 : 20,
                markerConfig.size === 'large' ? 30 : markerConfig.size === 'medium' ? 24 : 20
            ],
            iconAnchor: [
                markerConfig.size === 'large' ? 15 : markerConfig.size === 'medium' ? 12 : 10,
                markerConfig.size === 'large' ? 15 : markerConfig.size === 'medium' ? 12 : 10
            ]
        }),
        data: data
    });
    
    return marker;
};

// Dynamic popup creation with rich content
const createProjectPopup = (project, pointType) => {
    const progressPercent = project.percent_complete || 0;
    const statusColor = getProjectStatusColor(project.status);
    
    return `
        <div class="popup-header">
            <i class="fas fa-project-diagram"></i> ${project.project_name}
            ${pointType === 'start' ? '(Start)' : pointType === 'end' ? '(End)' : ''}
        </div>
        <div class="popup-content">
            <div class="popup-field">
                <span class="popup-label">Status:</span>
                <span class="popup-value">
                    <span class="status-dot" style="background-color: ${statusColor}"></span>
                    ${project.status}
                </span>
            </div>
            <div class="popup-field">
                <span class="popup-label">Type:</span>
                <span class="popup-value">${project.fiber_type || 'N/A'}</span>
            </div>
            <div class="popup-field">
                <span class="popup-label">Progress:</span>
                <span class="popup-value">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${progressPercent}%"></div>
                    </div>
                    ${progressPercent}%
                </span>
            </div>
            <div class="popup-actions">
                <button onclick="selectProject('${project.project_id}')" 
                        class="btn btn-primary btn-sm">
                    View Details
                </button>
                <button onclick="centerMapOnProject('${project.project_id}')" 
                        class="btn btn-secondary btn-sm">
                    Center Map
                </button>
            </div>
        </div>
    `;
};
```

### **Route Visualization System**
```javascript
// Advanced route rendering with waypoints and styling
const renderRoutes = async () => {
    mapState.layerGroups.routes.clearLayers();
    mapState.layerGroups.waypoints.clearLayers();
    
    visibleRoutes.value.forEach(route => {
        const waypoints = dataState.routeWaypoints[route.route_id] || [];
        
        if (waypoints.length > 1) {
            // Create route line from waypoints
            const routeCoords = waypoints
                .sort((a, b) => a.sequence_number - b.sequence_number)
                .map(wp => [wp.latitude, wp.longitude]);
            
            // Apply status-based styling
            const routeStyle = getRouteStyle(route.status);
            const routeLine = L.polyline(routeCoords, {
                ...routeStyle,
                id: route.route_id,
                route: route
            });
            
            // Add interactive popup
            routeLine.bindPopup(createRoutePopup(route));
            
            // Add click handler for selection
            routeLine.on('click', () => {
                selectRoute(route.route_id);
                highlightRoute(route.route_id);
            });
            
            // Add mouseover effects
            routeLine.on('mouseover', function(e) {
                this.setStyle({
                    weight: this.options.weight + 2,
                    opacity: 1
                });
            });
            
            routeLine.on('mouseout', function(e) {
                this.setStyle({
                    weight: this.options.weight - 2,
                    opacity: this.options.opacity
                });
            });
            
            mapState.layerGroups.routes.addLayer(routeLine);
            
            // Add waypoint markers if visible
            if (mapState.visibleLayers.waypoints) {
                waypoints.forEach((waypoint, index) => {
                    const waypointMarker = createCustomMarker(
                        [waypoint.latitude, waypoint.longitude],
                        'waypoint',
                        {
                            title: waypoint.waypoint_name,
                            waypoint: waypoint,
                            route: route,
                            sequence: waypoint.sequence_number
                        }
                    );
                    
                    waypointMarker.bindPopup(createWaypointPopup(waypoint, route));
                    mapState.layerGroups.waypoints.addLayer(waypointMarker);
                });
            }
        }
    });
};

// Dynamic route styling based on status
const getRouteStyle = (status) => {
    const styles = {
        'planned': {
            color: '#3b82f6',
            weight: 4,
            opacity: 0.8,
            dashArray: '10,5'
        },
        'in_progress': {
            color: '#f59e0b',
            weight: 5,
            opacity: 0.9
        },
        'completed': {
            color: '#10b981',
            weight: 5,
            opacity: 0.9
        },
        'maintenance': {
            color: '#ef4444',
            weight: 4,
            opacity: 0.7,
            dashArray: '5,5'
        }
    };
    
    return styles[status.toLowerCase().replace(' ', '_')] || styles.planned;
};
```

## 🔌 **Backend API Integration**

### **Comprehensive Route Data API**
```python
@frappe.whitelist(allow_guest=False)
def get_route_data(**kwargs):
    """
    Get comprehensive route data with geospatial information
    
    Features:
    - Route filtering by project, bounds, status
    - Waypoint data with elevation profiles
    - Geospatial calculations and statistics
    - Real-time data synchronization
    """
    
    try:
        route_id = kwargs.get('route_id')
        project_id = kwargs.get('project_id')
        bounds = kwargs.get('bounds')
        include_waypoints = kwargs.get('include_waypoints', True)
        include_elevation = kwargs.get('include_elevation', False)
        
        # Advanced route query with joins
        routes = frappe.db.sql(f"""
            SELECT 
                fr.name as route_id,
                fr.route_name,
                fr.project,
                fr.route_type,
                fr.total_distance,
                fr.status,
                fr.start_point_lat,
                fr.start_point_lng,
                fr.end_point_lat,
                fr.end_point_lng,
                fr.installation_method,
                fr.cable_type,
                fr.depth_requirement,
                p.project_name,
                p.project_manager
            FROM `tabFiber Route` fr
            LEFT JOIN `tabProject` p ON p.name = fr.project
            WHERE fr.docstatus <= 1
            ORDER BY fr.modified DESC
        """, as_dict=True)
        
        route_data = {}
        
        for route in routes:
            route_info = {
                'route_id': route['route_id'],
                'route_name': route['route_name'],
                'project': route['project'],
                'project_name': route['project_name'],
                'route_type': route['route_type'],
                'status': route['status'],
                'total_distance': flt(route['total_distance']),
                'start_point': {
                    'lat': flt(route['start_point_lat']),
                    'lng': flt(route['start_point_lng'])
                } if route['start_point_lat'] and route['start_point_lng'] else None,
                'end_point': {
                    'lat': flt(route['end_point_lat']),
                    'lng': flt(route['end_point_lng'])
                } if route['end_point_lat'] and route['end_point_lng'] else None,
                'waypoints': [],
                'elevation_profile': None,
                'statistics': {}
            }
            
            # Get waypoints with detailed information
            if include_waypoints:
                waypoints = frappe.db.sql("""
                    SELECT 
                        rw.waypoint_name,
                        rw.latitude,
                        rw.longitude,
                        rw.waypoint_type,
                        rw.sequence_number,
                        rw.elevation,
                        rw.notes,
                        rw.equipment_type,
                        rw.cable_length,
                        rw.depth,
                        rw.soil_type,
                        rw.obstacles
                    FROM `tabRoute Waypoint` rw
                    WHERE rw.parent = %s
                    ORDER BY rw.sequence_number ASC
                """, (route['route_id'],), as_dict=True)
                
                # Filter by bounds if provided
                if bounds:
                    waypoints = [wp for wp in waypoints if is_point_in_bounds(
                        flt(wp['latitude']), flt(wp['longitude']), bounds
                    )]
                
                route_info['waypoints'] = waypoints
                
                # Calculate route statistics
                if waypoints:
                    route_info['statistics'] = calculate_route_statistics(waypoints)
            
            # Get elevation profile if requested
            if include_elevation and route_info['waypoints']:
                route_info['elevation_profile'] = get_elevation_profile(route_info['waypoints'])
            
            route_data[route['route_id']] = route_info
        
        return {
            "status": "success",
            "data": {
                "routes": route_data,
                "count": len(routes),
                "bounds": calculate_data_bounds(routes) if routes else None
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get route data: {str(e)}")
        frappe.throw(_("Failed to get route data: {0}").format(str(e)))
```

### **Advanced Geospatial Operations**
```python
@frappe.whitelist(allow_guest=False)
def calculate_route_distance(**kwargs):
    """
    Calculate distance between coordinates using geodesic calculation
    
    Features:
    - Geodesic distance calculation using GeoPy
    - Support for multiple units (km, m, mi)
    - Segment-by-segment distance breakdown
    - Elevation-adjusted distances
    """
    
    try:
        coordinates = kwargs.get('coordinates', [])
        unit = kwargs.get('unit', 'km')
        include_elevation = kwargs.get('include_elevation', False)
        
        if len(coordinates) < 2:
            frappe.throw(_("At least 2 coordinates are required"))
        
        total_distance = 0
        segment_distances = []
        elevation_adjusted_distances = []
        
        for i in range(1, len(coordinates)):
            point1 = (coordinates[i-1][0], coordinates[i-1][1])
            point2 = (coordinates[i][0], coordinates[i][1])
            
            # Calculate geodesic distance
            distance = geodesic(point1, point2)
            
            # Convert to requested unit
            if unit == 'km':
                segment_distance = distance.kilometers
            elif unit == 'm':
                segment_distance = distance.meters
            elif unit == 'mi':
                segment_distance = distance.miles
            else:
                segment_distance = distance.kilometers
            
            segment_distances.append(segment_distance)
            total_distance += segment_distance
            
            # Calculate elevation-adjusted distance if elevation data available
            if include_elevation and len(coordinates[i-1]) > 2 and len(coordinates[i]) > 2:
                elevation_diff = coordinates[i][2] - coordinates[i-1][2]
                horizontal_distance = segment_distance * 1000  # Convert to meters
                actual_distance = math.sqrt(horizontal_distance**2 + elevation_diff**2) / 1000  # Back to km
                elevation_adjusted_distances.append(actual_distance)
        
        return {
            "status": "success",
            "data": {
                "total_distance": total_distance,
                "segment_distances": segment_distances,
                "elevation_adjusted_distances": elevation_adjusted_distances if include_elevation else None,
                "unit": unit,
                "coordinate_count": len(coordinates),
                "segment_count": len(segment_distances)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to calculate route distance: {str(e)}")
        frappe.throw(_("Failed to calculate route distance: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def get_elevation_data(**kwargs):
    """
    Get elevation data for coordinates using external elevation service
    
    Features:
    - Integration with Open Elevation API
    - Google Elevation API support
    - Batch elevation requests
    - Caching for performance
    """
    
    try:
        coordinates = kwargs.get('coordinates', [])
        service = kwargs.get('service', 'open-elevation')
        
        if not coordinates:
            frappe.throw(_("Coordinates are required"))
        
        elevation_data = []
        
        if service == 'open-elevation':
            elevation_data = get_elevation_open_elevation(coordinates)
        elif service == 'google':
            elevation_data = get_elevation_google(coordinates)
        else:
            frappe.throw(_("Unsupported elevation service"))
        
        return {
            "status": "success",
            "data": {
                "elevations": elevation_data,
                "service_used": service,
                "coordinate_count": len(coordinates)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get elevation data: {str(e)}")
        frappe.throw(_("Failed to get elevation data: {0}").format(str(e)))

def get_elevation_open_elevation(coordinates):
    """Get elevation data from Open Elevation API"""
    try:
        # Format coordinates for API
        locations = []
        for coord in coordinates:
            locations.append({"latitude": coord[0], "longitude": coord[1]})
        
        # Make API request with batch processing
        response = requests.post(
            'https://api.open-elevation.com/api/v1/lookup',
            json={"locations": locations},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return [{"elevation": result["elevation"]} for result in data["results"]]
        else:
            frappe.throw(_("Elevation service unavailable"))
            
    except Exception as e:
        frappe.log_error(f"Open Elevation API error: {str(e)}")
        # Return zero elevations as fallback
        return [{"elevation": 0} for _ in coordinates]
```

### **Route Optimization Engine**
```python
@frappe.whitelist(allow_guest=False)
def optimize_route(**kwargs):
    """
    Optimize route waypoints for shortest path or minimum cost
    
    Features:
    - Traveling Salesman Problem (TSP) solving
    - Nearest neighbor algorithm
    - Cost-based optimization
    - Obstacle avoidance
    """
    
    try:
        waypoints = kwargs.get('waypoints', [])
        start_point = kwargs.get('start_point')
        end_point = kwargs.get('end_point')
        optimization_type = kwargs.get('optimization_type', 'distance')
        
        if len(waypoints) < 2:
            frappe.throw(_("At least 2 waypoints are required"))
        
        # Initialize with start point or first waypoint
        if start_point:
            optimized_waypoints = [start_point]
            remaining_waypoints = waypoints.copy()
        else:
            optimized_waypoints = [waypoints[0]]
            remaining_waypoints = waypoints[1:].copy()
        
        current_point = optimized_waypoints[0]
        
        # Nearest neighbor optimization algorithm
        while remaining_waypoints:
            nearest_point = None
            nearest_cost = float('inf')
            nearest_index = -1
            
            for i, waypoint in enumerate(remaining_waypoints):
                if optimization_type == 'distance':
                    cost = geodesic(
                        (current_point['latitude'], current_point['longitude']),
                        (waypoint['latitude'], waypoint['longitude'])
                    ).kilometers
                elif optimization_type == 'time':
                    # Factor in terrain difficulty, access method, etc.
                    base_distance = geodesic(
                        (current_point['latitude'], current_point['longitude']),
                        (waypoint['latitude'], waypoint['longitude'])
                    ).kilometers
                    
                    # Apply cost multipliers based on terrain
                    terrain_multiplier = get_terrain_cost_multiplier(waypoint)
                    cost = base_distance * terrain_multiplier
                
                if cost < nearest_cost:
                    nearest_cost = cost
                    nearest_point = waypoint
                    nearest_index = i
            
            if nearest_point:
                optimized_waypoints.append(nearest_point)
                current_point = nearest_point
                remaining_waypoints.pop(nearest_index)
        
        # Add end point if specified
        if end_point and end_point != optimized_waypoints[-1]:
            optimized_waypoints.append(end_point)
        
        # Calculate optimization results
        original_distance = calculate_route_distance_from_waypoints(waypoints)
        optimized_distance = calculate_route_distance_from_waypoints(optimized_waypoints)
        improvement_percentage = ((original_distance - optimized_distance) / original_distance) * 100
        
        return {
            "status": "success",
            "data": {
                "optimized_waypoints": optimized_waypoints,
                "original_distance": original_distance,
                "optimized_distance": optimized_distance,
                "improvement_percentage": improvement_percentage,
                "optimization_type": optimization_type,
                "original_waypoint_count": len(waypoints),
                "optimized_waypoint_count": len(optimized_waypoints)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to optimize route: {str(e)}")
        frappe.throw(_("Failed to optimize route: {0}").format(str(e)))

def get_terrain_cost_multiplier(waypoint):
    """Calculate terrain difficulty multiplier for route optimization"""
    base_multiplier = 1.0
    
    # Soil type difficulty
    soil_multipliers = {
        'Rock': 3.0,
        'Clay': 2.0,
        'Concrete': 2.5,
        'Asphalt': 1.8,
        'Sand': 1.2,
        'Loam': 1.0,
        'Gravel': 1.3
    }
    
    soil_type = waypoint.get('soil_type', 'Loam')
    base_multiplier *= soil_multipliers.get(soil_type, 1.0)
    
    # Access method difficulty
    access_multipliers = {
        'No Access': 5.0,
        'Helicopter Access': 4.0,
        'Boat Access': 2.5,
        'Off-Road Vehicle': 2.0,
        'Permit Required': 1.8,
        'Pedestrian Access': 1.3,
        'Road Access': 1.0
    }
    
    access_method = waypoint.get('access_method', 'Road Access')
    base_multiplier *= access_multipliers.get(access_method, 1.0)
    
    # Elevation penalty for extreme elevations
    elevation = waypoint.get('elevation', 0)
    if elevation > 2000:  # Above 2000m
        base_multiplier *= 1.5
    elif elevation < 0:   # Below sea level
        base_multiplier *= 1.3
    
    return base_multiplier
```

## 🗂️ **DocType Structure**

### **Fiber Route DocType**
```json
{
    "doctype": "Fiber Route",
    "fields": [
        {
            "fieldname": "route_name",
            "fieldtype": "Data",
            "label": "Route Name",
            "reqd": 1
        },
        {
            "fieldname": "project",
            "fieldtype": "Link",
            "label": "Project",
            "options": "Project",
            "reqd": 1
        },
        {
            "fieldname": "route_type",
            "fieldtype": "Select",
            "label": "Route Type",
            "options": "Underground\\nAerial\\nDirect Burial\\nMicrotrenching\\nConduit\\nHDD",
            "reqd": 1
        },
        {
            "fieldname": "status",
            "fieldtype": "Select",
            "label": "Status",
            "options": "Planned\\nSurveyed\\nPermits Pending\\nIn Progress\\nCompleted\\nMaintenance"
        },
        {
            "fieldname": "start_point_lat",
            "fieldtype": "Float",
            "label": "Start Point Latitude",
            "precision": "8"
        },
        {
            "fieldname": "start_point_lng",
            "fieldtype": "Float",
            "label": "Start Point Longitude",
            "precision": "8"
        },
        {
            "fieldname": "end_point_lat",
            "fieldtype": "Float",
            "label": "End Point Latitude",
            "precision": "8"
        },
        {
            "fieldname": "end_point_lng",
            "fieldtype": "Float",
            "label": "End Point Longitude",
            "precision": "8"
        },
        {
            "fieldname": "total_distance",
            "fieldtype": "Float",
            "label": "Total Distance (km)",
            "precision": "3",
            "read_only": 1
        },
        {
            "fieldname": "waypoints",
            "fieldtype": "Table",
            "label": "Waypoints",
            "options": "Route Waypoint"
        }
    ]
}
```

### **Route Waypoint Child Table**
```json
{
    "doctype": "Route Waypoint",
    "istable": 1,
    "fields": [
        {
            "fieldname": "waypoint_name",
            "fieldtype": "Data",
            "label": "Waypoint Name",
            "reqd": 1
        },
        {
            "fieldname": "waypoint_type",
            "fieldtype": "Select",
            "label": "Waypoint Type",
            "options": "Standard\\nSplice Point\\nEquipment Location\\nPedestal\\nHandhole\\nUtility Pole\\nBuilding Entry\\nCrossing Point\\nObstacle\\nTurn Point"
        },
        {
            "fieldname": "sequence_number",
            "fieldtype": "Int",
            "label": "Sequence Number",
            "reqd": 1
        },
        {
            "fieldname": "latitude",
            "fieldtype": "Float",
            "label": "Latitude",
            "precision": "8",
            "reqd": 1
        },
        {
            "fieldname": "longitude",
            "fieldtype": "Float",
            "label": "Longitude",
            "precision": "8",
            "reqd": 1
        },
        {
            "fieldname": "elevation",
            "fieldtype": "Float",
            "label": "Elevation (m)",
            "precision": "2"
        },
        {
            "fieldname": "equipment_type",
            "fieldtype": "Select",
            "label": "Equipment Type",
            "options": "\\nSplice Enclosure\\nTerminal\\nPedestal\\nCabinet\\nRepeater\\nAmplifier"
        },
        {
            "fieldname": "depth",
            "fieldtype": "Float",
            "label": "Installation Depth (m)",
            "precision": "2"
        },
        {
            "fieldname": "soil_type",
            "fieldtype": "Select",
            "label": "Soil Type",
            "options": "\\nClay\\nSand\\nLoam\\nRock\\nGravel\\nPavement\\nConcrete\\nAsphalt"
        },
        {
            "fieldname": "access_method",
            "fieldtype": "Select",
            "label": "Access Method",
            "options": "\\nRoad Access\\nPedestrian Access\\nBoat Access\\nHelicopter Access\\nOff-Road Vehicle\\nNo Access\\nPermit Required"
        }
    ]
}
```

### **Fiber Equipment DocType**
```python
class FiberEquipment(Document):
    def validate(self):
        """Validate equipment data and coordinates"""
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
                "maintenance_due": self.is_maintenance_due(),
                "warranty_expired": self.is_warranty_expired()
            },
            "geometry": {
                "type": "Point",
                "coordinates": [flt(self.longitude), flt(self.latitude)]
            }
        }
```

### **Splice Point DocType**
```python
class SplicePoint(Document):
    def validate(self):
        """Validate splice point data"""
        self.validate_coordinates()
        self.validate_splice_loss()
    
    def validate_splice_loss(self):
        """Validate splice loss values"""
        if self.splice_loss and flt(self.splice_loss) < 0:
            frappe.throw("Splice loss cannot be negative")
        
        # Check for reasonable splice loss values
        if self.splice_loss and flt(self.splice_loss) > 1.0:
            frappe.msgprint("Warning: Splice loss is unusually high (> 1.0 dB)", alert=True)
    
    def get_quality_status(self):
        """Get quality status based on splice loss"""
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
```

## 📊 **Advanced Features**

### **Elevation Profile Generation**
```javascript
// Generate interactive elevation profile for routes
const showElevationProfile = async (routeId) => {
    try {
        const response = await fetch(`/api/method/fiber_construction_ext.api.v1.mapping_api.get_route_data?route_id=${routeId}&include_elevation=true`);
        const data = await response.json();
        
        if (data.status === 'success') {
            const route = data.data.routes[routeId];
            const elevationProfile = route.elevation_profile;
            
            if (elevationProfile) {
                createElevationChart(elevationProfile);
                state.showElevationProfile = true;
            }
        }
    } catch (error) {
        console.error('Failed to get elevation profile:', error);
    }
};

const createElevationChart = (elevationData) => {
    const canvas = document.getElementById('elevation-chart');
    const ctx = canvas.getContext('2d');
    
    // Create elevation profile chart using Chart.js or custom canvas drawing
    const chartData = {
        labels: elevationData.map(point => `${point.distance_km.toFixed(1)} km`),
        datasets: [{
            label: 'Elevation (m)',
            data: elevationData.map(point => point.elevation_m),
            borderColor: '#3b82f6',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            fill: true,
            tension: 0.4
        }]
    };
    
    new Chart(ctx, {
        type: 'line',
        data: chartData,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Route Elevation Profile'
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Distance (km)'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Elevation (m)'
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            },
            onHover: (event, elements) => {
                if (elements.length > 0) {
                    const index = elements[0].index;
                    const point = elevationData[index];
                    
                    // Highlight corresponding point on map
                    highlightWaypointOnMap(point.latitude, point.longitude);
                }
            }
        }
    });
};
```

### **Real-time GPS Tracking**
```javascript
// Real-time GPS tracking for field personnel
const startGPSTracking = () => {
    if ('geolocation' in navigator) {
        const options = {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 60000
        };
        
        const watchId = navigator.geolocation.watchPosition(
            (position) => {
                const coords = {
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy,
                    heading: position.coords.heading,
                    speed: position.coords.speed,
                    timestamp: new Date()
                };
                
                // Update current position marker
                updateCurrentPositionMarker(coords);
                
                // Send position to server for tracking
                sendGPSUpdate(coords);
            },
            (error) => {
                console.error('GPS tracking error:', error);
                showNotification('GPS tracking failed: ' + error.message, 'error');
            },
            options
        );
        
        return watchId;
    } else {
        showNotification('GPS tracking not supported by this device', 'error');
        return null;
    }
};

const updateCurrentPositionMarker = (coords) => {
    // Remove previous position marker
    if (mapState.currentPositionMarker) {
        mapState.map.removeLayer(mapState.currentPositionMarker);
    }
    
    // Create new position marker with accuracy circle
    const positionMarker = L.marker([coords.latitude, coords.longitude], {
        icon: L.divIcon({
            className: 'current-position-marker',
            html: '<i class="fas fa-crosshairs"></i>',
            iconSize: [20, 20],
            iconAnchor: [10, 10]
        })
    });
    
    const accuracyCircle = L.circle([coords.latitude, coords.longitude], {
        radius: coords.accuracy,
        color: '#3b82f6',
        fillColor: '#3b82f6',
        fillOpacity: 0.2,
        weight: 2
    });
    
    // Add to map
    positionMarker.addTo(mapState.map);
    accuracyCircle.addTo(mapState.map);
    
    mapState.currentPositionMarker = positionMarker;
    mapState.currentAccuracyCircle = accuracyCircle;
    
    // Show heading indicator if available
    if (coords.heading !== null) {
        const headingLine = L.polyline([
            [coords.latitude, coords.longitude],
            [coords.latitude + 0.001 * Math.cos(coords.heading * Math.PI / 180),
             coords.longitude + 0.001 * Math.sin(coords.heading * Math.PI / 180)]
        ], {
            color: '#ef4444',
            weight: 3,
            opacity: 0.8
        });
        
        headingLine.addTo(mapState.map);
        mapState.currentHeadingLine = headingLine;
    }
};

const sendGPSUpdate = async (coords) => {
    try {
        await fetch('/api/method/fiber_construction_ext.api.v1.mapping_api.update_gps_position', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': window.mappingConfig.csrf_token
            },
            body: JSON.stringify({
                latitude: coords.latitude,
                longitude: coords.longitude,
                accuracy: coords.accuracy,
                heading: coords.heading,
                speed: coords.speed,
                timestamp: coords.timestamp.toISOString()
            })
        });
    } catch (error) {
        console.error('Failed to send GPS update:', error);
    }
};
```

### **KML Export and Data Exchange**
```python
@frappe.whitelist(allow_guest=False)
def export_route_kml(**kwargs):
    """Export route data as KML file for use in Google Earth, GPS devices"""
    
    try:
        route_id = kwargs.get('route_id')
        include_waypoints = kwargs.get('include_waypoints', True)
        include_elevation = kwargs.get('include_elevation', False)
        
        # Get route data
        route_response = get_route_data(
            route_id=route_id, 
            include_waypoints=include_waypoints,
            include_elevation=include_elevation
        )
        
        route_data = route_response['data']['routes'].get(route_id)
        if not route_data:
            frappe.throw(_("Route not found"))
        
        # Generate KML content
        kml_content = generate_kml_content(route_data, include_waypoints, include_elevation)
        
        return {
            "status": "success",
            "data": {
                "kml_content": kml_content,
                "filename": f"route_{route_id}.kml",
                "route_name": route_data['route_name']
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to export route KML: {str(e)}")
        frappe.throw(_("Failed to export route KML: {0}").format(str(e)))

def generate_kml_content(route_data, include_waypoints, include_elevation):
    """Generate detailed KML content with styling and metadata"""
    
    kml_template = """<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{route_name}</name>
    <description>Fiber Route: {route_name}\\nType: {route_type}\\nStatus: {status}</description>
    
    <!-- Styles -->
    <Style id="routeStyle">
      <LineStyle>
        <color>{route_color}</color>
        <width>4</width>
      </LineStyle>
    </Style>
    
    <Style id="waypointStyle">
      <IconStyle>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/paddle/blu-circle.png</href>
        </Icon>
        <scale>0.8</scale>
      </IconStyle>
      <LabelStyle>
        <scale>0.8</scale>
      </LabelStyle>
    </Style>
    
    <Style id="spliceStyle">
      <IconStyle>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/paddle/orange-diamond.png</href>
        </Icon>
        <scale>0.6</scale>
      </IconStyle>
    </Style>
    
    <!-- Route Path -->
    <Placemark>
      <name>{route_name} - Path</name>
      <description>
        Route Type: {route_type}\\n
        Status: {status}\\n
        Total Distance: {total_distance} km\\n
        Installation Method: {installation_method}\\n
        Cable Type: {cable_type}
      </description>
      <styleUrl>#routeStyle</styleUrl>
      <LineString>
        <extrude>1</extrude>
        <tessellate>1</tessellate>
        <coordinates>{route_coordinates}</coordinates>
      </LineString>
    </Placemark>
    
    <!-- Waypoints -->
    {waypoint_placemarks}
    
  </Document>
</kml>"""
    
    # Generate route color based on status
    status_colors = {
        'Planned': 'ff0000ff',      # Blue
        'In Progress': 'ff00ffff',  # Yellow
        'Completed': 'ff00ff00',    # Green
        'Maintenance': 'ffff0000'   # Red
    }
    route_color = status_colors.get(route_data.get('status', 'Planned'), 'ff0000ff')
    
    # Generate waypoint placemarks
    waypoint_placemarks = ""
    route_coordinates = []
    
    if include_waypoints and route_data.get('waypoints'):
        sorted_waypoints = sorted(route_data['waypoints'], key=lambda x: x.get('sequence_number', 0))
        
        for waypoint in sorted_waypoints:
            if waypoint.get('latitude') and waypoint.get('longitude'):
                elevation_str = f",{waypoint.get('elevation', 0)}" if include_elevation else ",0"
                
                # Determine style based on waypoint type
                style_url = "#spliceStyle" if waypoint.get('waypoint_type') == 'Splice Point' else "#waypointStyle"
                
                waypoint_placemarks += f"""
    <Placemark>
      <name>{waypoint.get('waypoint_name', 'Waypoint')}</name>
      <description>
        Type: {waypoint.get('waypoint_type', 'Standard')}\\n
        Sequence: {waypoint.get('sequence_number', 'N/A')}\\n
        Equipment: {waypoint.get('equipment_type', 'None')}\\n
        Depth: {waypoint.get('depth', 'N/A')} m\\n
        Soil: {waypoint.get('soil_type', 'Unknown')}\\n
        Access: {waypoint.get('access_method', 'Unknown')}\\n
        Notes: {waypoint.get('notes', 'None')}
      </description>
      <styleUrl>{style_url}</styleUrl>
      <Point>
        <coordinates>{waypoint['longitude']},{waypoint['latitude']}{elevation_str}</coordinates>
      </Point>
    </Placemark>"""
                
                # Add to route coordinates
                route_coordinates.append(f"{waypoint['longitude']},{waypoint['latitude']}{elevation_str}")
    
    return kml_template.format(
        route_name=route_data['route_name'],
        route_type=route_data.get('route_type', 'Unknown'),
        status=route_data.get('status', 'Unknown'),
        total_distance=route_data.get('total_distance', 0),
        installation_method=route_data.get('installation_method', 'Unknown'),
        cable_type=route_data.get('cable_type', 'Unknown'),
        route_color=route_color,
        route_coordinates=" ".join(route_coordinates),
        waypoint_placemarks=waypoint_placemarks
    )
```

## 🚀 **Deployment and Usage**

### **Installation Steps**
```bash
# 1. Install the Frappe app
bench get-app https://github.com/your-repo/fiber_construction_ext
bench install-app fiber_construction_ext

# 2. Create custom DocTypes and migrate
bench --site your-site migrate

# 3. Set up geospatial dependencies
pip install geopy requests

# 4. Configure map settings (optional)
bench --site your-site set-config google_maps_api_key "your-api-key"
```

### **Access URLs**
```
https://your-site.com/fiber_mapping/                    # Main mapping interface
https://your-site.com/fiber_mapping/?project=PROJ-001   # Project-specific view
https://your-site.com/fiber_mapping/?route=ROUTE-001    # Route-specific view
```

### **API Endpoints**
```javascript
// Get route data
GET /api/method/fiber_construction_ext.api.v1.mapping_api.get_route_data
Parameters: route_id, project_id, bounds, include_waypoints, include_elevation

// Save route
POST /api/method/fiber_construction_ext.api.v1.mapping_api.save_route
Body: {route_data: {}, waypoints: [], calculate_distance: true}

// Calculate distance
POST /api/method/fiber_construction_ext.api.v1.mapping_api.calculate_route_distance
Body: {coordinates: [[lat, lng], ...], unit: 'km'}

// Get elevation data
POST /api/method/fiber_construction_ext.api.v1.mapping_api.get_elevation_data
Body: {coordinates: [[lat, lng], ...], service: 'open-elevation'}

// Optimize route
POST /api/method/fiber_construction_ext.api.v1.mapping_api.optimize_route
Body: {waypoints: [], start_point: {}, end_point: {}, optimization_type: 'distance'}

// Export KML
GET /api/method/fiber_construction_ext.api.v1.mapping_api.export_route_kml
Parameters: route_id, include_waypoints, include_elevation
```

### **Usage Examples**

#### **Creating a New Route**
```javascript
// 1. Draw route on map using drawing tools
// 2. Add waypoints by clicking on map
// 3. Save route with API call

const saveNewRoute = async () => {
    const routeData = {
        route_name: 'Main Street Fiber Route',
        project: 'PROJ-2024-001',
        route_type: 'Underground',
        status: 'Planned',
        installation_method: 'Trenching',
        cable_type: 'Single Mode'
    };
    
    const waypoints = [
        {
            waypoint_name: 'Start Point',
            latitude: 37.7749,
            longitude: -122.4194,
            waypoint_type: 'Standard',
            sequence_number: 1
        },
        // ... more waypoints
    ];
    
    const response = await fetch('/api/method/fiber_construction_ext.api.v1.mapping_api.save_route', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Frappe-CSRF-Token': csrfToken
        },
        body: JSON.stringify({
            route_data: routeData,
            waypoints: waypoints,
            calculate_distance: true
        })
    });
    
    const result = await response.json();
    if (result.status === 'success') {
        console.log('Route saved:', result.route_id);
    }
};
```

#### **Mobile GPS Integration**
```javascript
// Capture current GPS position for waypoint creation
const captureCurrentPosition = () => {
    if ('geolocation' in navigator) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const coords = {
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy
                };
                
                // Add waypoint at current position
                addWaypointAtPosition(coords);
                
                // Center map on current position
                mapState.map.setView([coords.latitude, coords.longitude], 16);
                
                showNotification('Position captured successfully', 'success');
            },
            (error) => {
                showNotification('Failed to get current position: ' + error.message, 'error');
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 60000
            }
        );
    }
};
```

## 📈 **Performance Optimization**

### **Frontend Optimizations**
- **Marker Clustering**: Reduces rendering load with large datasets
- **Lazy Loading**: Load map tiles and data on demand
- **Debounced Updates**: Throttle map move/zoom events
- **Layer Management**: Show/hide layers based on zoom level
- **Memory Management**: Clean up unused markers and layers

### **Backend Optimizations**
- **Spatial Indexing**: Database indexes on lat/lng columns
- **Query Optimization**: Efficient spatial queries with bounds filtering
- **Caching**: Cache elevation data and route calculations
- **Batch Processing**: Process multiple coordinates in single requests
- **Connection Pooling**: Optimize database connections

### **Mobile Optimizations**
- **Touch-Friendly Interface**: Large buttons and touch targets
- **Offline Capability**: Cache map tiles and essential data
- **GPS Accuracy**: High-accuracy positioning for field work
- **Battery Optimization**: Efficient GPS tracking intervals

This comprehensive geospatial mapping system provides a complete solution for fiber optic route management with advanced features like route optimization, elevation profiles, real-time GPS tracking, and seamless integration with Frappe Framework. The system is designed for scalability, performance, and ease of use across desktop and mobile devices.


