# Fiber Construction Extension for ERPNext

A comprehensive ERPNext extension that enhances the existing Project and Task modules with specialized fields and workflows for fiber optic construction projects.

## 🎯 **Overview**

This extension app **extends ERPNext's native Project and Task DocTypes** rather than creating standalone modules. It leverages ERPNext's existing functionality while adding fiber construction-specific features through:

- **Custom Fields** - GPS coordinates, route maps, equipment tracking
- **Business Logic** - Automated validations and calculations  
- **Notifications** - Progress alerts, permit expiry warnings
- **Client Scripts** - GPS capture, route mapping, photo upload
- **Dashboard Enhancements** - Fiber construction metrics

## 🏗️ **Key Features Added to ERPNext**

### **Enhanced Project DocType**
- **GPS Coordinates**: Start/end point coordinates with validation
- **Route Specifications**: Fiber type, length, installation method, burial depth
- **File Management**: Route maps, as-built drawings, survey reports
- **Permit Tracking**: Environmental, excavation, utility clearance permits
- **Equipment Allocation**: Required equipment with availability checking
- **Cost Estimation**: Automated cost calculation based on specifications

### **Enhanced Task DocType**  
- **Location Tracking**: GPS coordinates for each task
- **Equipment Usage**: Real-time equipment checkout and condition tracking
- **Progress Metrics**: Fiber length installed, splice count, testing results
- **Safety Management**: Weather conditions, safety checklists, crew size
- **Photo Documentation**: Location-tagged photos with categories
- **Testing Integration**: Test result recording and validation

### **Automated Workflows**
- **Default Task Generation**: Auto-create fiber construction tasks
- **Equipment Allocation**: Smart equipment assignment
- **Progress Calculations**: Auto-update project progress from tasks
- **Permit Monitoring**: Expiry date tracking and alerts
- **Cost Tracking**: Real-time cost vs budget monitoring

## 📊 **Code Examples**

### **1. Adding Custom Fields via Hooks**

```python
# hooks.py
doc_events = {
    "Project": {
        "validate": "fiber_construction_ext.project_extensions.validate_project",
        "on_update": "fiber_construction_ext.project_extensions.on_project_update",
        "on_submit": "fiber_construction_ext.project_extensions.on_project_submit"
    },
    "Task": {
        "validate": "fiber_construction_ext.task_extensions.validate_task",
        "on_update": "fiber_construction_ext.task_extensions.on_task_update"
    }
}

# Custom Field Installation
def add_project_custom_fields():
    project_fields = {
        "Project": [
            {
                "fieldname": "fiber_construction_section",
                "label": "Fiber Construction Details", 
                "fieldtype": "Section Break",
                "insert_after": "project_type"
            },
            {
                "fieldname": "start_latitude",
                "label": "Start Point Latitude",
                "fieldtype": "Float",
                "precision": 8,
                "insert_after": "fiber_construction_section"
            },
            {
                "fieldname": "route_map_file",
                "label": "Route Map File",
                "fieldtype": "Attach",
                "insert_after": "start_longitude"
            }
        ]
    }
    create_custom_fields(project_fields, update=True)
```

### **2. GPS Coordinate Validation**

```python
# project_extensions.py
def validate_coordinates(doc):
    """Validate GPS coordinates are within valid ranges"""
    if doc.start_latitude:
        if not (-90 <= flt(doc.start_latitude) <= 90):
            frappe.throw(_("Start Latitude must be between -90 and 90 degrees"))
    
    # Calculate route distance if coordinates provided
    if all([doc.start_latitude, doc.start_longitude, doc.end_latitude, doc.end_longitude]):
        calculated_distance = calculate_distance(
            doc.start_latitude, doc.start_longitude,
            doc.end_latitude, doc.end_longitude
        )
        
        if doc.fiber_route_length and abs(calculated_distance - flt(doc.fiber_route_length)) > 0.5:
            frappe.msgprint(
                _("Calculated distance ({0} km) differs from specified route length ({1} km)").format(
                    calculated_distance, doc.fiber_route_length
                ), alert=True
            )
```

### **3. Automated Cost Calculation**

```python
def calculate_estimated_costs(doc):
    """Calculate estimated project costs based on specifications"""
    if not doc.fiber_route_length:
        return
    
    cost_rates = {
        "Trenching": 15000,
        "Directional Drilling": 25000, 
        "Aerial": 8000,
        "Microtrenching": 10000
    }
    
    base_cost = flt(doc.fiber_route_length) * cost_rates.get(doc.installation_method, 15000)
    
    # Additional costs for armored cables
    if doc.fiber_type == "Armored":
        base_cost *= 1.3
    
    # Add permit costs
    permit_cost = 0
    if doc.environmental_permits: permit_cost += 5000
    if doc.excavation_permits: permit_cost += 3000
    
    total_cost = base_cost + permit_cost
    
    if not doc.total_costing_amount:
        doc.total_costing_amount = total_cost
```

### **4. Equipment Tracking Logic**

```python
# task_extensions.py
def update_equipment_usage(doc):
    """Update equipment usage tracking"""
    for equipment in doc.equipment_required:
        if equipment.equipment_id and equipment.hours_used:
            # Create maintenance log
            maintenance_log = frappe.get_doc({
                "doctype": "Asset Maintenance Log",
                "asset_name": equipment.equipment_id,
                "task": doc.name,
                "completion_date": today(),
                "description": f"Used for {equipment.hours_used} hours"
            })
            maintenance_log.insert(ignore_permissions=True)
```

### **5. Client-Side GPS Capture**

```javascript
// project_extension.js
function capture_gps_coordinates(frm, field_prefix) {
    if (!navigator.geolocation) {
        frappe.msgprint(__('Geolocation not supported'));
        return;
    }
    
    navigator.geolocation.getCurrentPosition(
        function(position) {
            frm.set_value(field_prefix + '_latitude', position.coords.latitude.toFixed(6));
            frm.set_value(field_prefix + '_longitude', position.coords.longitude.toFixed(6));
            
            frappe.show_alert({
                message: __('GPS coordinates captured'),
                indicator: 'green'
            });
        },
        function(error) {
            frappe.msgprint(__('GPS Error: ') + error.message);
        }
    );
}

// Auto-calculate route distance
frappe.ui.form.on("Project", {
    custom_start_latitude: function(frm) {
        calculate_route_distance(frm);
    }
});
```

### **6. Automated Notifications**

```python
# notifications.py
def send_permit_expiry_alert(project):
    """Send permit expiry alert"""
    days_remaining = (project.permit_expiry_date - today()).days
    
    message = f"""
    <h3 style="color: red;">URGENT: Permit Expiring Soon</h3>
    <p><strong>Project:</strong> {project.project_name}</p>
    <p><strong>Days Remaining:</strong> {days_remaining}</p>
    <p>Please initiate renewal process immediately.</p>
    """
    
    frappe.sendmail(
        recipients=[project.user],
        subject=f"URGENT: Permit Expiring - {project.project_name}",
        message=message
    )

# Scheduled in hooks.py
scheduler_events = {
    "daily": [
        "fiber_construction_ext.notifications.check_permit_expirations"
    ]
}
```

### **7. Route Mapping Integration**

```javascript
// Route mapping with file upload support
function show_route_map(frm) {
    const map_dialog = new frappe.ui.Dialog({
        title: __('Project Route Map'),
        fields: [
            {
                fieldtype: 'Attach',
                fieldname: 'route_file',
                label: __('Upload Route Map')
            },
            {
                fieldtype: 'Data', 
                fieldname: 'map_link',
                label: __('Google Maps Link')
            },
            {
                fieldtype: 'HTML',
                options: '<div id="route_display"></div>'
            }
        ]
    });
    
    map_dialog.show();
    display_current_route(frm.doc);
}
```

## 🚀 **Installation & Setup**

### **Prerequisites**
- ERPNext v13+ installed and running
- Administrator access to Frappe/ERPNext instance

### **Installation Steps**

1. **Copy App to ERPNext**
   ```bash
   # Copy the fiber_construction_ext folder to your ERPNext apps directory
   cp -r fiber_construction_ext /path/to/frappe-bench/apps/
   
   # Install the app
   bench --site your-site.local install-app fiber_construction_ext
   ```

2. **Run Migrations**
   ```bash
   bench --site your-site.local migrate
   bench --site your-site.local build
   ```

3. **Verify Installation**
   - Go to **Project** DocType - you should see new "Fiber Construction Details" section
   - Go to **Task** DocType - you should see new "Fiber Construction Task Details" section
   - Check **Setup > Custom Field** to see all added fields

### **Configuration**

1. **Create Custom Roles** (Done automatically)
   - Fiber Technician
   - Installation Supervisor  
   - Permit Coordinator

2. **Set Up Users**
   ```python
   # Assign roles to users
   user = frappe.get_doc("User", "technician@company.com")
   user.add_roles("Fiber Technician", "Employee")
   user.save()
   ```

3. **Configure Equipment Assets**
   ```python
   # Create equipment assets for tracking
   equipment = frappe.get_doc({
       "doctype": "Asset",
       "asset_name": "Fusion Splicer FS-001",
       "asset_category": "Fusion Splicer", 
       "company": "Your Company"
   })
   equipment.insert()
   ```

## 📋 **Usage Examples**

### **Creating a Fiber Project**

1. **Go to Project List > New**
2. **Fill basic project details**
3. **In "Fiber Construction Details" section:**
   - Set Fiber Type: "Single Mode"
   - Route Length: 5.2 km
   - Installation Method: "Trenching"
   - Click GPS buttons to capture coordinates

4. **Upload route map file**
5. **Configure permit requirements**
6. **Save and Submit**

### **Managing Tasks**

1. **Tasks auto-generated on project submission**
2. **For each task:**
   - Assign to crew member
   - Capture GPS location
   - Track equipment usage
   - Upload progress photos
   - Record testing results

### **Equipment Tracking**

```javascript
// Equipment checkout workflow
1. Open Task > Equipment section
2. Click "Checkout Equipment" 
3. Select equipment from available list
4. Record start time and condition
5. During work: track usage hours
6. On completion: record end condition
```

### **Real-time Notifications**

The system automatically sends:
- **Daily Progress Updates** - Project progress summary
- **Permit Expiry Alerts** - 7 days before expiration  
- **Equipment Maintenance** - When condition degrades
- **Milestone Notifications** - 25%, 50%, 75%, 100% completion

## 🔧 **Advanced Customization**

### **Adding New Equipment Types**

```python
# In install.py, extend equipment options
equipment_types = [
    "Fusion Splicer", "OTDR", "Power Meter", 
    "Excavator", "Trencher", "Your Custom Type"
]
```

### **Custom Validation Rules**

```python
# Add to project_extensions.py
def custom_validation(doc, method):
    if doc.fiber_type == "Aerial" and doc.burial_depth > 0:
        frappe.throw("Aerial cables should not have burial depth")
```

### **Integration with External Systems**

```python
# GPS coordinate import from surveying equipment
@frappe.whitelist()
def import_survey_coordinates(project_name, coordinates_file):
    # Parse coordinates from file
    # Update project waypoints
    # Validate coordinate accuracy
    pass
```

## 📊 **Reporting & Analytics**

### **Built-in Reports**
- Fiber Construction Progress Dashboard
- Equipment Utilization Report  
- Project Cost Analysis
- Safety Compliance Report

### **Custom Queries**

```python
# Get project progress summary
def get_project_metrics(project_name):
    return frappe.db.sql("""
        SELECT 
            p.project_name,
            p.custom_fiber_route_length as planned_length,
            SUM(t.custom_fiber_length_installed) as installed_length,
            COUNT(t.name) as total_tasks,
            COUNT(CASE WHEN t.status = 'Completed' THEN 1 END) as completed_tasks
        FROM `tabProject` p
        LEFT JOIN `tabTask` t ON p.name = t.project  
        WHERE p.name = %s
        GROUP BY p.name
    """, project_name, as_dict=True)
```

## 🔐 **Security & Permissions**

### **Role-Based Access**
- **System Manager**: Full access to all features
- **Project Manager**: Project creation, task assignment, reporting
- **Fiber Technician**: Task updates, equipment tracking, photo upload
- **Installation Supervisor**: Team management, safety oversight

### **Field-Level Permissions**
```python
# Restrict sensitive fields
frappe.db.set_value("Custom Field", "Project-custom_budget", "permlevel", 1)
```

## 🐛 **Troubleshooting**

### **Common Issues**

1. **GPS Not Working**
   - Ensure HTTPS connection
   - Check browser location permissions
   - Verify device GPS is enabled

2. **Custom Fields Not Showing**
   ```bash
   bench --site your-site.local clear-cache
   bench --site your-site.local reload-doc fiber_construction_ext Project
   ```

3. **Equipment Tracking Issues**
   - Verify Asset DocType exists
   - Check equipment master data
   - Confirm user permissions

### **Debug Mode**
```bash
# Enable developer mode for debugging
bench --site your-site.local set-config developer_mode 1
```

## 🎓 **Training & Support**

### **User Training Checklist**
- [ ] Project setup and GPS coordinate capture
- [ ] Task management and equipment tracking  
- [ ] Photo documentation workflow
- [ ] Safety checklist procedures
- [ ] Testing result recording
- [ ] Report generation and analysis

### **Administrator Setup**
- [ ] User roles and permissions
- [ ] Equipment master data creation
- [ ] Notification preferences
- [ ] Custom field configuration
- [ ] Report customization

## 📈 **Benefits Achieved**

✅ **Enhanced ERPNext with fiber-specific functionality**  
✅ **GPS-based location tracking for projects and tasks**  
✅ **Automated cost calculations and progress tracking**  
✅ **Real-time equipment usage monitoring**  
✅ **Integrated safety and compliance management**  
✅ **Comprehensive photo documentation system**  
✅ **Automated notifications and alerts**  
✅ **Route mapping and file management**  
✅ **Testing result tracking and validation**  
✅ **Mobile-friendly interface for field crews**

## 🔄 **Integration Points**

### **With ERPNext Modules**
- **Projects**: Enhanced with fiber construction fields
- **Tasks**: Extended with location and equipment tracking
- **Assets**: Equipment checkout and maintenance
- **HR**: Crew member skills and certifications
- **Accounts**: Cost tracking and budget management
- **Stock**: Material usage tracking

### **External Integrations**
- **GIS Systems**: Coordinate export/import
- **Testing Equipment**: OTDR result import
- **Mobile Apps**: GPS and photo capture
- **Mapping Services**: Route visualization

---

**This ERPNext extension transforms standard project management into a comprehensive fiber construction management system while maintaining full compatibility with ERPNext's existing functionality.**


