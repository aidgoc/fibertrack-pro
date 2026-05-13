# Fiber Management App - Installation Guide

This guide provides step-by-step instructions for installing and setting up the Fiber Management Frappe app.

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 18.04+, CentOS 7+), macOS, or Windows with WSL
- **Python**: 3.8 or higher
- **Node.js**: 18.x or higher
- **Database**: MariaDB 10.3+ or MySQL 8.0+
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: Minimum 10GB free space

### Required Software

1. **Frappe Framework** (version 16 or higher)
2. **ERPNext** (optional, for enhanced functionality)
3. **Git** (for version control)
4. **Redis** (for caching and queuing)

## Installation Methods

### Method 1: Fresh Frappe Installation with Fiber Management

#### Step 1: Install Frappe Bench

```bash
# Install required packages (Ubuntu/Debian)
sudo apt update
sudo apt install -y python3-dev python3-pip python3-venv \
    software-properties-common mariadb-server mariadb-client \
    redis-server nginx git curl

# Install Node.js
curl -sL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install yarn
npm install -g yarn

# Install bench
pip3 install frappe-bench

# Initialize bench
bench init fiber-bench --frappe-branch version-16
cd fiber-bench
```

#### Step 2: Create New Site

```bash
# Create a new site
bench new-site fiber-management.local --admin-password admin123

# Set site as default
bench use fiber-management.local
```

#### Step 3: Install Fiber Management App

```bash
# Copy the fiber_management folder to apps directory
cp -r /path/to/fiber_management ./apps/

# Install the app
bench --site fiber-management.local install-app fiber_management

# Start development server
bench start
```

### Method 2: Add to Existing Frappe Installation

#### Step 1: Navigate to Your Bench

```bash
cd /path/to/your/existing/bench
```

#### Step 2: Add the App

```bash
# Copy app to apps directory
cp -r /path/to/fiber_management ./apps/

# Or if using git repository
bench get-app fiber_management https://github.com/your-repo/fiber_management.git
```

#### Step 3: Install on Site

```bash
# Install the app on your site
bench --site your-site.local install-app fiber_management

# Run migrations
bench --site your-site.local migrate

# Build assets
bench build
```

### Method 3: Docker Installation

#### Step 1: Create Docker Environment

```yaml
# docker-compose.yml
version: '3.8'

services:
  frappe:
    image: frappe/frappe:latest
    ports:
      - "8000:8000"
    volumes:
      - ./fiber_management:/home/frappe/frappe-bench/apps/fiber_management
    environment:
      - INSTALL_APPS=fiber_management
    depends_on:
      - db
      - redis

  db:
    image: mariadb:10.6
    environment:
      MYSQL_ROOT_PASSWORD: admin123
      MYSQL_DATABASE: fiber_management
    volumes:
      - db_data:/var/lib/mysql

  redis:
    image: redis:alpine

volumes:
  db_data:
```

#### Step 2: Run Docker Setup

```bash
# Start containers
docker-compose up -d

# Create site inside container
docker-compose exec frappe bench new-site fiber-management.local --admin-password admin123

# Install app
docker-compose exec frappe bench --site fiber-management.local install-app fiber_management
```

## Post-Installation Configuration

### Step 1: Access the Application

1. Open your web browser
2. Navigate to `http://localhost:8000` (or your configured domain)
3. Login with:
   - **Username**: Administrator
   - **Password**: admin123 (or your set password)

### Step 2: Initial Setup Wizard

The app includes an automatic setup that runs after installation:

1. **Custom Roles Creation**
   - Fiber Technician
   - Splice Technician
   - Survey Engineer
   - Installation Supervisor
   - Permit Coordinator

2. **Sample Data Installation**
   - Demo project
   - Sample crew member
   - Example fiber route

3. **Workspace Creation**
   - Fiber Management workspace with shortcuts

### Step 3: User Management

#### Create User Accounts

```bash
# Create users via CLI
bench --site fiber-management.local add-user john.smith@company.com --first-name John --last-name Smith

# Or via Web Interface:
# Setup > Users and Permissions > User
```

#### Assign Roles

1. Go to **Setup** > **Users and Permissions** > **User**
2. Select a user
3. In the **Roles** section, assign appropriate roles:
   - **System Manager**: Full access
   - **Project Manager**: Project oversight
   - **Fiber Technician**: Field operations
   - **Installation Supervisor**: Crew management
   - **Permit Coordinator**: Regulatory compliance

### Step 4: System Configuration

#### Configure File Upload Settings

```python
# In site_config.json
{
    "max_file_size": 50000000,  # 50MB
    "allowed_file_extensions": [
        ".jpg", ".jpeg", ".png", ".gif", ".tiff", 
        ".pdf", ".doc", ".docx", ".xls", ".xlsx"
    ]
}
```

#### Set Up Email Configuration

```python
# Email settings in site_config.json
{
    "mail_server": "smtp.gmail.com",
    "mail_port": 587,
    "use_tls": 1,
    "mail_login": "your-email@company.com",
    "mail_password": "your-app-password"
}
```

#### Configure Print Settings

1. Go to **Setup** > **Printing** > **Print Settings**
2. Set company letterhead
3. Configure print formats for reports

### Step 5: Customize for Your Organization

#### Update Company Information

1. Go to **Setup** > **Company**
2. Update company details:
   - Company name
   - Address
   - Contact information
   - Logo

#### Configure Currency and Regional Settings

1. Go to **Setup** > **Settings** > **System Settings**
2. Set:
   - Default currency
   - Date format
   - Time zone
   - Language

#### Set Up Naming Series

The app creates default naming series, but you can customize:

1. Go to **Setup** > **Settings** > **Naming Series**
2. Modify prefixes as needed:
   - Projects: `PROJ-.YYYY.-` → `FIB-PROJ-.YYYY.-`
   - Routes: `ROUTE-.YYYY.-` → `FIB-RT-.YYYY.-`

## Verification and Testing

### Step 1: Verify Installation

1. **Check App Installation**
   ```bash
   bench --site fiber-management.local list-apps
   ```
   Should show `fiber_management` in the list.

2. **Verify DocTypes**
   - Go to **Setup** > **Customize** > **DocType**
   - Search for "Project", "Fiber Route", "Crew Member", etc.
   - Ensure all DocTypes are present

3. **Test Workspace**
   - Navigate to "Fiber Management" workspace
   - Verify all shortcuts are working

### Step 2: Create Test Data

#### Test Project Creation

1. Go to **Fiber Management** > **Project** > **New**
2. Fill in required fields:
   - Project Name: "Test Installation Project"
   - Project Type: "Fiber Installation"
   - Status: "Planning"
   - Start Date: Today's date
   - Expected End Date: Future date

3. Save and verify GPS coordinates field works

#### Test Photo Upload

1. In the test project, scroll to "Project Photos"
2. Add a new row
3. Upload a test image
4. Verify image displays correctly

#### Test Relationships

1. Create a test Fiber Route linked to the project
2. Create a test Task linked to the project
3. Verify relationships work correctly

### Step 3: Test Mobile Compatibility

1. Open the application on a mobile device
2. Test photo capture functionality
3. Verify GPS location capture
4. Test form responsiveness

## Production Deployment

### Step 1: Production Setup

```bash
# Set up production configuration
bench --site fiber-management.local set-config maintenance_mode 0
bench --site fiber-management.local set-config developer_mode 0

# Set up HTTPS
bench setup lets-encrypt fiber-management.local

# Configure production database
bench --site fiber-management.local set-config db_host production-db-server
```

### Step 2: Performance Optimization

```bash
# Enable caching
bench --site fiber-management.local set-config enable_scheduler 1

# Optimize database
bench --site fiber-management.local optimize-database

# Build production assets
bench build --production
```

### Step 3: Backup Configuration

```bash
# Set up automated backups
bench --site fiber-management.local set-config backup_path /path/to/backups
bench --site fiber-management.local set-config auto_backup 1

# Create backup cron job
crontab -e
# Add: 0 2 * * * /path/to/bench/env/bin/bench --site fiber-management.local backup --with-files
```

## Security Considerations

### Step 1: User Security

1. **Strong Passwords**
   - Enforce password policies
   - Regular password updates
   - Two-factor authentication (if available)

2. **Role-Based Access**
   - Principle of least privilege
   - Regular role audits
   - Remove inactive users

### Step 2: System Security

1. **Database Security**
   ```bash
   # Secure MariaDB installation
   sudo mysql_secure_installation
   ```

2. **Firewall Configuration**
   ```bash
   # Configure UFW (Ubuntu)
   sudo ufw allow 22      # SSH
   sudo ufw allow 80      # HTTP
   sudo ufw allow 443     # HTTPS
   sudo ufw enable
   ```

3. **SSL/TLS Configuration**
   - Use Let's Encrypt certificates
   - Redirect HTTP to HTTPS
   - Configure secure headers

## Troubleshooting

### Common Installation Issues

#### 1. Permission Errors
```bash
# Fix ownership
sudo chown -R frappe:frappe /path/to/bench

# Fix permissions
chmod -R 755 /path/to/bench
```

#### 2. Database Connection Issues
```bash
# Check MariaDB status
sudo systemctl status mariadb

# Test connection
mysql -u root -p

# Reset database password if needed
bench --site fiber-management.local set-admin-password new-password
```

#### 3. Node.js/Yarn Issues
```bash
# Update Node.js
curl -sL https://deb.nodesource.com/setup_16.x | sudo -E bash -
sudo apt-get install -y nodejs

# Clear npm/yarn cache
npm cache clean --force
yarn cache clean
```

#### 4. App Installation Failures
```bash
# Check logs
bench --site fiber-management.local console

# Reinstall app
bench --site fiber-management.local uninstall-app fiber_management
bench --site fiber-management.local install-app fiber_management
```

### Performance Issues

#### 1. Slow Loading
- Enable caching
- Optimize database queries
- Check system resources

#### 2. Large File Uploads
- Increase file size limits
- Configure nginx timeouts
- Monitor storage space

### Getting Help

1. **Frappe Community**
   - [Frappe Community Forum](https://discuss.frappe.io/)
   - [Frappe Documentation](https://frappeframework.com/docs)

2. **Error Logs**
   ```bash
   # Check error logs
   tail -f sites/fiber-management.local/logs/web.log
   tail -f sites/fiber-management.local/logs/worker.log
   ```

3. **Debug Mode**
   ```bash
   # Enable developer mode for debugging
   bench --site fiber-management.local set-config developer_mode 1
   ```

## Maintenance

### Regular Maintenance Tasks

#### Daily
- Monitor system resources
- Check error logs
- Verify backup completion

#### Weekly
- Update system packages
- Review user access
- Performance monitoring

#### Monthly
- Database optimization
- Security updates
- Backup verification

### Updating the App

```bash
# Pull latest changes (if using git)
cd apps/fiber_management
git pull origin main

# Run migrations
bench --site fiber-management.local migrate

# Build assets
bench build

# Restart services
bench restart
```

---

**Installation Complete!** Your Fiber Management app should now be fully functional and ready for production use.


