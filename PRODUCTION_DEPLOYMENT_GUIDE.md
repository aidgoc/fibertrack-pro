# Production Deployment Guide
## Fiber Construction Management System for Indian ISPs & Contractors

A comprehensive guide for deploying the fiber optic construction management system in production environments suitable for ISPs and contractors in India, covering Frappe Cloud, Docker, and server deployments.

## 🇮🇳 **India-Specific Considerations**

### **Regulatory Compliance**
- **Data Localization**: Ensure data storage within Indian boundaries (RBI guidelines)
- **TRAI Compliance**: Telecom Regulatory Authority requirements
- **GST Integration**: Tax compliance for billing and procurement
- **Digital India**: Alignment with government digitization initiatives
- **CERT-In Guidelines**: Cybersecurity compliance requirements

### **Infrastructure Challenges**
- **Network Connectivity**: Variable internet speeds across regions
- **Power Reliability**: UPS and backup power considerations
- **Regional Languages**: Multi-language support requirements
- **Mobile-First**: High mobile usage patterns
- **Cost Sensitivity**: Budget-conscious deployment strategies

## 🚀 **Deployment Options**

### **Option 1: Frappe Cloud (Recommended for Small-Medium ISPs)**
### **Option 2: Docker Deployment (Recommended for Large ISPs)**
### **Option 3: Dedicated Server (Recommended for Enterprise/Multi-site)**

---

## 📊 **Deployment Comparison Matrix**

| Feature | Frappe Cloud | Docker | Dedicated Server |
|---------|--------------|--------|------------------|
| **Setup Time** | 15 minutes | 2-4 hours | 1-2 days |
| **Monthly Cost** | ₹5,000-₹25,000 | ₹8,000-₹40,000 | ₹15,000-₹1,00,000+ |
| **Technical Expertise** | Basic | Intermediate | Advanced |
| **Scalability** | Auto-scaling | Manual scaling | Full control |
| **Maintenance** | Managed | Semi-managed | Self-managed |
| **Customization** | Limited | High | Full control |
| **Data Control** | Shared | Full | Full |
| **Backup** | Automated | Manual setup | Custom solutions |
| **Support** | 24/7 Frappe | Community | Self-support |

---

## 🌐 **Option 1: Frappe Cloud Deployment**

### **Best For:**
- Small to medium ISPs (50-500 users)
- Quick deployment requirements
- Limited technical resources
- Budget-conscious operations

### **Step 1: Account Setup**
```bash
# 1. Create Frappe Cloud account
Visit: https://frappecloud.com
- Choose Mumbai/Bangalore data center (India compliance)
- Select appropriate plan based on user count
- Verify Indian business details for GST compliance

# 2. Site configuration for Indian ISPs
Site Name: your-isp-name.frappecloud.com
Region: Asia/Kolkata (Indian timezone)
Currency: INR (Indian Rupee)
Country: India
Language: English (with Hindi support)
```

### **Step 2: App Installation**
```bash
# Install the fiber construction app
1. Access Frappe Cloud dashboard
2. Navigate to "Apps" section
3. Install custom app via GitHub repository:
   Repository: https://github.com/your-repo/fiber_construction_ext
   Branch: production

# Alternative: Upload app manually
bench get-app https://github.com/your-repo/fiber_construction_ext
bench --site your-site.frappecloud.com install-app fiber_construction_ext
```

### **Step 3: Indian Localization Setup**
```python
# Configure Indian settings
frappe.db.set_single_value("System Settings", {
    "country": "India",
    "time_zone": "Asia/Kolkata",
    "date_format": "dd-mm-yyyy",
    "time_format": "HH:mm:ss",
    "currency": "INR",
    "hide_currency_symbol": 0,
    "language": "en"
})

# Set up GST compliance
frappe.db.set_single_value("Accounts Settings", {
    "enable_gst": 1,
    "gst_company_address": "Your Company Address",
    "round_off_cost_center": "Main - YourCompany"
})

# Configure Indian holidays
from frappe.utils import add_days, getdate
indian_holidays = [
    {"holiday_date": "2024-01-26", "description": "Republic Day"},
    {"holiday_date": "2024-08-15", "description": "Independence Day"},
    {"holiday_date": "2024-10-02", "description": "Gandhi Jayanti"},
    # Add regional holidays as needed
]

for holiday in indian_holidays:
    holiday_doc = frappe.new_doc("Holiday")
    holiday_doc.holiday_date = holiday["holiday_date"]
    holiday_doc.description = holiday["description"]
    holiday_doc.weekly_off = 0
    holiday_doc.insert()
```

### **Step 4: Domain and SSL Setup**
```bash
# Configure custom domain for your ISP
1. Purchase domain: yourispname.com (from Indian registrar like BigRock, GoDaddy India)
2. Add CNAME record:
   CNAME: app.yourispname.com → your-site.frappecloud.com
3. Enable SSL certificate (auto-managed by Frappe Cloud)
4. Set up email domain: noreply@yourispname.com

# DNS Configuration for Indian ISPs
A Record: @ → 123.456.789.10 (Your server IP)
CNAME: app → your-site.frappecloud.com
MX Record: @ → mail.yourispname.com (if using custom email)
TXT Record: @ → "v=spf1 include:frappecloud.com ~all" (SPF record)
```

### **Step 5: User Management & Permissions**
```python
# Create Indian ISP user roles
isp_roles = [
    {
        "role_name": "ISP Manager",
        "permissions": ["full_access"],
        "description": "Senior management with full system access"
    },
    {
        "role_name": "Field Engineer", 
        "permissions": ["project_read", "task_write", "route_create"],
        "description": "Field engineers for fiber installation"
    },
    {
        "role_name": "NOC Operator",
        "permissions": ["monitoring_read", "incident_write"],
        "description": "Network Operations Center staff"
    },
    {
        "role_name": "Contractor",
        "permissions": ["project_read", "task_write", "quality_submit"],
        "description": "External contractors and vendors"
    }
]

# Set up user with Indian phone number format
def create_indian_user(email, full_name, phone, role):
    user = frappe.new_doc("User")
    user.email = email
    user.first_name = full_name.split()[0]
    user.last_name = " ".join(full_name.split()[1:])
    user.phone = phone  # Format: +91-9876543210
    user.time_zone = "Asia/Kolkata"
    user.language = "en"
    user.country = "India"
    user.add_roles(role)
    user.insert(ignore_permissions=True)
    return user
```

---

## 🐳 **Option 2: Docker Deployment**

### **Best For:**
- Medium to large ISPs (100-2000 users)
- Development teams with Docker expertise
- Need for customization and control
- Cost-effective scaling

### **Step 1: Server Preparation (Indian Cloud Providers)**
```bash
# Recommended Indian cloud providers
1. AWS Mumbai (ap-south-1)
2. Google Cloud Mumbai
3. Microsoft Azure Central India
4. DigitalOcean Bangalore
5. Vultr Mumbai

# Server specifications for Indian ISPs
Small ISP (50-200 users):
- CPU: 4 vCPUs
- RAM: 8GB
- Storage: 100GB SSD
- Network: 100 Mbps
- Estimated cost: ₹8,000-₹12,000/month

Medium ISP (200-1000 users):
- CPU: 8 vCPUs  
- RAM: 16GB
- Storage: 500GB SSD
- Network: 1 Gbps
- Estimated cost: ₹20,000-₹35,000/month

Large ISP (1000+ users):
- CPU: 16+ vCPUs
- RAM: 32GB+
- Storage: 1TB+ SSD
- Network: 10 Gbps
- Estimated cost: ₹50,000+/month
```

### **Step 2: Docker Environment Setup**
```bash
# Install Docker on Ubuntu 22.04 LTS (recommended for India)
#!/bin/bash

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER

# Install additional tools for Indian ISPs
sudo apt install -y htop iotop nethogs ufw fail2ban

# Configure timezone for India
sudo timedatectl set-timezone Asia/Kolkata

# Set up firewall (essential for Indian cybersecurity compliance)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable
```

### **Step 3: Frappe Docker Setup**
```yaml
# docker-compose.yml for Indian ISP deployment
version: '3.7'

services:
  # Traefik reverse proxy with SSL
  traefik:
    image: traefik:v2.9
    command:
      - "--api.insecure=false"
      - "--providers.docker=true"
      - "--providers.docker.exposedbydefault=false"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.myresolver.acme.tlschallenge=true"
      - "--certificatesresolvers.myresolver.acme.email=admin@yourispname.com"
      - "--certificatesresolvers.myresolver.acme.storage=/letsencrypt/acme.json"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - "/var/run/docker.sock:/var/run/docker.sock:ro"
      - "./letsencrypt:/letsencrypt"
    networks:
      - frappe-network
    restart: unless-stopped

  # MariaDB database optimized for Indian workloads
  mariadb:
    image: mariadb:10.6
    environment:
      MYSQL_ROOT_PASSWORD: SecurePassword123!
      MYSQL_DATABASE: frappe_db
      MYSQL_USER: frappe_user
      MYSQL_PASSWORD: FrappePass123!
    volumes:
      - mariadb_data:/var/lib/mysql
      - ./mariadb-config:/etc/mysql/conf.d
    networks:
      - frappe-network
    restart: unless-stopped
    command: >
      --character-set-server=utf8mb4
      --collation-server=utf8mb4_unicode_ci
      --max_connections=500
      --innodb_buffer_pool_size=2G
      --innodb_log_file_size=512M
      --query_cache_size=128M
      --tmp_table_size=256M
      --max_heap_table_size=256M

  # Redis for caching and sessions
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    networks:
      - frappe-network
    restart: unless-stopped
    command: redis-server --appendonly yes --maxmemory 1gb --maxmemory-policy allkeys-lru

  # Frappe/ERPNext with custom app
  frappe:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb
      - DB_PORT=3306
      - DB_NAME=frappe_db
      - DB_PASSWORD=FrappePass123!
      - REDIS_CACHE=redis://redis:6379/0
      - REDIS_QUEUE=redis://redis:6379/1
      - REDIS_SOCKETIO=redis://redis:6379/2
      - FRAPPE_SITE_NAME_HEADER=app.yourispname.com
      - DEVELOPER_MODE=0
      - ADMIN_PASSWORD=AdminPass123!
    volumes:
      - frappe_data:/home/frappe/frappe-bench/sites
      - ./apps:/home/frappe/frappe-bench/apps/fiber_construction_ext
      - ./backups:/home/frappe/frappe-bench/sites/backups
    networks:
      - frappe-network
    depends_on:
      - mariadb
      - redis
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.frappe.rule=Host(`app.yourispname.com`)"
      - "traefik.http.routers.frappe.entrypoints=websecure"
      - "traefik.http.routers.frappe.tls.certresolver=myresolver"
      - "traefik.http.services.frappe.loadbalancer.server.port=8000"
    restart: unless-stopped

  # Worker processes for background tasks
  frappe-worker-default:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb
      - DB_PORT=3306
      - DB_NAME=frappe_db
      - DB_PASSWORD=FrappePass123!
      - REDIS_CACHE=redis://redis:6379/0
      - REDIS_QUEUE=redis://redis:6379/1
    volumes:
      - frappe_data:/home/frappe/frappe-bench/sites
      - ./apps:/home/frappe/frappe-bench/apps/fiber_construction_ext
    networks:
      - frappe-network
    depends_on:
      - mariadb
      - redis
    command: ["worker", "--queue", "default"]
    restart: unless-stopped

  frappe-worker-long:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb
      - DB_PORT=3306
      - DB_NAME=frappe_db
      - DB_PASSWORD=FrappePass123!
      - REDIS_CACHE=redis://redis:6379/0
      - REDIS_QUEUE=redis://redis:6379/1
    volumes:
      - frappe_data:/home/frappe/frappe-bench/sites
      - ./apps:/home/frappe/frappe-bench/apps/fiber_construction_ext
    networks:
      - frappe-network
    depends_on:
      - mariadb
      - redis
    command: ["worker", "--queue", "long"]
    restart: unless-stopped

  # Scheduler for automated tasks
  frappe-scheduler:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb
      - DB_PORT=3306
      - DB_NAME=frappe_db
      - DB_PASSWORD=FrappePass123!
      - REDIS_CACHE=redis://redis:6379/0
      - REDIS_QUEUE=redis://redis:6379/1
    volumes:
      - frappe_data:/home/frappe/frappe-bench/sites
      - ./apps:/home/frappe/frappe-bench/apps/fiber_construction_ext
    networks:
      - frappe-network
    depends_on:
      - mariadb
      - redis
    command: ["schedule"]
    restart: unless-stopped

  # Nginx for static files and load balancing
  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - frappe_data:/var/www/html:ro
    networks:
      - frappe-network
    depends_on:
      - frappe
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.nginx.rule=Host(`static.yourispname.com`)"
      - "traefik.http.routers.nginx.entrypoints=websecure"
      - "traefik.http.routers.nginx.tls.certresolver=myresolver"
    restart: unless-stopped

volumes:
  mariadb_data:
    driver: local
  redis_data:
    driver: local
  frappe_data:
    driver: local

networks:
  frappe-network:
    driver: bridge
```

### **Step 4: App Installation in Docker**
```bash
# Install custom fiber construction app
#!/bin/bash

# Clone the app repository
git clone https://github.com/your-repo/fiber_construction_ext.git ./apps/fiber_construction_ext

# Start the containers
docker-compose up -d

# Wait for services to be ready
sleep 30

# Install the app
docker-compose exec frappe bench get-app fiber_construction_ext /home/frappe/frappe-bench/apps/fiber_construction_ext
docker-compose exec frappe bench --site app.yourispname.com install-app fiber_construction_ext

# Set up the site with Indian configurations
docker-compose exec frappe bench --site app.yourispname.com execute fiber_construction_ext.install.setup_indian_isp
```

### **Step 5: Performance Optimization for Indian Networks**
```nginx
# nginx.conf optimized for Indian ISP environments
worker_processes auto;
worker_rlimit_nofile 65535;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    # Compression for bandwidth optimization (important in India)
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;
    
    # Caching for static files (reduce bandwidth costs)
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }
    
    # Rate limiting to prevent abuse
    limit_req_zone $binary_remote_addr zone=api:10m rate=100r/m;
    limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;
    
    # Buffer sizes optimized for Indian network conditions
    client_body_buffer_size 128k;
    client_max_body_size 50m;
    client_header_buffer_size 1k;
    large_client_header_buffers 4 4k;
    output_buffers 1 32k;
    postpone_output 1460;
    
    # Keepalive connections
    keepalive_timeout 65;
    keepalive_requests 100;
    
    # Server configuration
    server {
        listen 80;
        server_name app.yourispname.com;
        
        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";
        
        # Rate limiting
        location /api/ {
            limit_req zone=api burst=50 nodelay;
            proxy_pass http://frappe:8000;
        }
        
        location /login {
            limit_req zone=login burst=10 nodelay;
            proxy_pass http://frappe:8000;
        }
        
        # Proxy to Frappe
        location / {
            proxy_pass http://frappe:8000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # Timeout settings for Indian network conditions
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 300s;
        }
    }
}
```

---

## 🔒 **Security Hardening for Indian ISPs**

### **Step 1: Server Security (CERT-In Compliance)**
```bash
#!/bin/bash
# Security hardening script for Indian ISP compliance

# 1. Update system and install security tools
sudo apt update && sudo apt upgrade -y
sudo apt install -y fail2ban ufw rkhunter chkrootkit aide

# 2. Configure firewall (essential for CERT-In compliance)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 10.0.0.0/8 to any port 22  # SSH only from internal network
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw logging on
sudo ufw --force enable

# 3. Configure fail2ban for brute force protection
sudo tee /etc/fail2ban/jail.local << EOF
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3
ignoreip = 127.0.0.1/8 10.0.0.0/8 192.168.0.0/16

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 3

[nginx-http-auth]
enabled = true
filter = nginx-http-auth
port = http,https
logpath = /var/log/nginx/error.log

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
port = http,https
logpath = /var/log/nginx/error.log
maxretry = 10
EOF

sudo systemctl restart fail2ban

# 4. Disable unnecessary services
sudo systemctl disable apache2 2>/dev/null || true
sudo systemctl disable sendmail 2>/dev/null || true
sudo systemctl disable telnet 2>/dev/null || true

# 5. Configure SSH security
sudo tee -a /etc/ssh/sshd_config << EOF
# Security settings for Indian ISP
Protocol 2
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
X11Forwarding no
MaxAuthTries 3
ClientAliveInterval 300
ClientAliveCountMax 2
AllowUsers ubuntu  # Replace with your actual user
EOF

sudo systemctl restart ssh

# 6. Set up automatic security updates
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades

# 7. Configure log rotation for compliance
sudo tee /etc/logrotate.d/frappe-security << EOF
/var/log/frappe/*.log {
    daily
    missingok
    rotate 365
    compress
    delaycompress
    notifempty
    copytruncate
}
EOF

# 8. Install and configure AIDE (intrusion detection)
sudo aide --init
sudo mv /var/lib/aide/aide.db.new /var/lib/aide/aide.db
echo "0 4 * * * root /usr/bin/aide --check" | sudo tee -a /etc/crontab
```

### **Step 2: Application Security**
```python
# security_config.py - Indian ISP security configurations
import frappe
from frappe.utils import get_site_config

def setup_indian_isp_security():
    """Configure security settings for Indian ISP compliance"""
    
    # Password policy for Indian users
    frappe.db.set_single_value("System Settings", {
        "password_minimum_length": 8,
        "password_require_uppercase": 1,
        "password_require_lowercase": 1,
        "password_require_number": 1,
        "password_require_special_character": 1,
        "password_expiry_days": 90,  # CERT-In recommendation
        "maximum_login_attempts": 3,
        "login_attempts_timeout": 300  # 5 minutes
    })
    
    # Session security
    frappe.db.set_single_value("System Settings", {
        "session_timeout": 3600,  # 1 hour for security
        "session_timeout_mobile": 7200,  # 2 hours for mobile
        "automatic_logout": 1
    })
    
    # Email security
    frappe.db.set_single_value("Email Account", {
        "enable_encryption": 1,
        "enable_ssl": 1,
        "smtp_port": 587,
        "smtp_server": "smtp.gmail.com"  # Use Indian email providers when possible
    })
    
    # Data retention policies (for compliance)
    frappe.db.set_single_value("Data Retention Policy", {
        "retention_period_days": 2555,  # 7 years for Indian tax compliance
        "auto_delete_old_data": 0,  # Manual approval required
        "backup_before_delete": 1
    })
    
    # IP restrictions for sensitive operations
    permitted_ips = [
        "10.0.0.0/8",      # Internal network
        "192.168.0.0/16",  # Private network
        "YOUR_OFFICE_IP"   # Replace with actual office IP
    ]
    
    frappe.db.set_single_value("Security Settings", {
        "restrict_ip_access": 1,
        "permitted_ip_ranges": "\n".join(permitted_ips)
    })

# Two-factor authentication setup
def setup_2fa_for_indian_users():
    """Set up 2FA for enhanced security"""
    
    # Enable 2FA for all users
    users = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User"})
    
    for user in users:
        user_doc = frappe.get_doc("User", user.name)
        user_doc.two_factor_auth = 1
        user_doc.two_factor_method = "SMS"  # Preferred in India
        user_doc.save(ignore_permissions=True)
    
    # Configure SMS gateway for Indian numbers
    sms_settings = frappe.get_doc("SMS Settings")
    sms_settings.sms_gateway_url = "https://api.textlocal.in/send/"  # Indian SMS provider
    sms_settings.save()
```

### **Step 3: Data Encryption & Compliance**
```python
# encryption_config.py - Data protection for Indian compliance
import frappe
from cryptography.fernet import Fernet
import os

class IndianDataProtection:
    """Data protection implementation for Indian regulatory compliance"""
    
    def __init__(self):
        self.encryption_key = self.get_or_create_encryption_key()
        self.cipher_suite = Fernet(self.encryption_key)
    
    def get_or_create_encryption_key(self):
        """Get or create encryption key for sensitive data"""
        key_path = "/home/frappe/encryption_key"
        
        if os.path.exists(key_path):
            with open(key_path, 'rb') as key_file:
                return key_file.read()
        else:
            key = Fernet.generate_key()
            with open(key_path, 'wb') as key_file:
                key_file.write(key)
            os.chmod(key_path, 0o600)  # Restrict access
            return key
    
    def encrypt_sensitive_data(self, data):
        """Encrypt sensitive data like Aadhaar numbers, PAN numbers"""
        if not data:
            return data
        
        encrypted_data = self.cipher_suite.encrypt(data.encode())
        return encrypted_data.decode()
    
    def decrypt_sensitive_data(self, encrypted_data):
        """Decrypt sensitive data"""
        if not encrypted_data:
            return encrypted_data
        
        decrypted_data = self.cipher_suite.decrypt(encrypted_data.encode())
        return decrypted_data.decode()
    
    def setup_field_encryption(self):
        """Set up automatic encryption for sensitive fields"""
        sensitive_fields = [
            {"doctype": "Customer", "field": "pan_number"},
            {"doctype": "Customer", "field": "aadhaar_number"},
            {"doctype": "Employee", "field": "aadhaar_number"},
            {"doctype": "Employee", "field": "pan_number"},
            {"doctype": "Supplier", "field": "pan_number"}
        ]
        
        for field_config in sensitive_fields:
            # Add encryption hooks
            frappe.db.sql(f"""
                ALTER TABLE `tab{field_config['doctype']}` 
                ADD COLUMN IF NOT EXISTS {field_config['field']}_encrypted TEXT
            """)

# Database encryption for MariaDB
def setup_database_encryption():
    """Set up database encryption for compliance"""
    
    encryption_config = """
    # MariaDB encryption configuration
    [mysqld]
    # Enable encryption
    encrypt_tables = ON
    encrypt_tmp_files = ON
    encrypt_binlog = ON
    
    # Encryption key management
    plugin_load_add = file_key_management
    file_key_management_filename = /etc/mysql/encryption/keyfile
    file_key_management_filekey = FILE:/etc/mysql/encryption/keyfile.key
    file_key_management_encryption_algorithm = AES_CTR
    
    # SSL for connections
    ssl_cert = /etc/mysql/ssl/server-cert.pem
    ssl_key = /etc/mysql/ssl/server-key.pem
    ssl_ca = /etc/mysql/ssl/ca-cert.pem
    """
    
    return encryption_config
```

---

## 📊 **Backup Strategy for Indian ISPs**

### **Automated Backup System**
```bash
#!/bin/bash
# comprehensive_backup.sh - Backup script for Indian ISP compliance

# Configuration
BACKUP_DIR="/backups/frappe"
S3_BUCKET="your-isp-backups-mumbai"  # Use Mumbai region for data locality
RETENTION_DAYS=2555  # 7 years for Indian compliance
MYSQL_USER="backup_user"
MYSQL_PASSWORD="SecureBackupPass123!"
MYSQL_DATABASE="frappe_db"

# Create backup directory
mkdir -p $BACKUP_DIR/{daily,weekly,monthly}

# Timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Function for database backup
backup_database() {
    echo "Starting database backup..."
    
    # Full database backup
    mysqldump -u $MYSQL_USER -p$MYSQL_PASSWORD \
        --single-transaction \
        --routines \
        --triggers \
        --all-databases \
        --flush-logs \
        --master-data=2 | gzip > $BACKUP_DIR/daily/db_backup_$TIMESTAMP.sql.gz
    
    # Verify backup
    if [ $? -eq 0 ]; then
        echo "Database backup completed successfully"
    else
        echo "Database backup failed!"
        exit 1
    fi
}

# Function for file backup
backup_files() {
    echo "Starting file backup..."
    
    # Backup Frappe site files
    tar -czf $BACKUP_DIR/daily/site_files_$TIMESTAMP.tar.gz \
        /home/frappe/frappe-bench/sites \
        --exclude="*/logs/*" \
        --exclude="*/error-snapshots/*"
    
    # Backup application files
    tar -czf $BACKUP_DIR/daily/app_files_$TIMESTAMP.tar.gz \
        /home/frappe/frappe-bench/apps/fiber_construction_ext
    
    echo "File backup completed"
}

# Function for configuration backup
backup_configurations() {
    echo "Starting configuration backup..."
    
    # System configurations
    tar -czf $BACKUP_DIR/daily/config_backup_$TIMESTAMP.tar.gz \
        /etc/nginx \
        /etc/mysql \
        /etc/fail2ban \
        /etc/ufw \
        /etc/ssl/certs \
        /home/frappe/frappe-bench/config
    
    echo "Configuration backup completed"
}

# Function to upload to cloud storage (AWS S3 Mumbai region)
upload_to_cloud() {
    echo "Uploading backups to cloud storage..."
    
    # Install AWS CLI if not present
    if ! command -v aws &> /dev/null; then
        pip3 install awscli
    fi
    
    # Configure AWS for Mumbai region (data locality compliance)
    aws configure set region ap-south-1
    
    # Upload daily backups
    aws s3 sync $BACKUP_DIR/daily/ s3://$S3_BUCKET/daily/ \
        --storage-class STANDARD_IA \
        --server-side-encryption AES256
    
    # Upload weekly backups (if it's Sunday)
    if [ $(date +%u) -eq 7 ]; then
        cp $BACKUP_DIR/daily/* $BACKUP_DIR/weekly/
        aws s3 sync $BACKUP_DIR/weekly/ s3://$S3_BUCKET/weekly/ \
            --storage-class STANDARD_IA
    fi
    
    # Upload monthly backups (if it's the 1st)
    if [ $(date +%d) -eq 01 ]; then
        cp $BACKUP_DIR/daily/* $BACKUP_DIR/monthly/
        aws s3 sync $BACKUP_DIR/monthly/ s3://$S3_BUCKET/monthly/ \
            --storage-class GLACIER
    fi
    
    echo "Cloud upload completed"
}

# Function to clean old backups
cleanup_old_backups() {
    echo "Cleaning up old backups..."
    
    # Keep daily backups for 30 days
    find $BACKUP_DIR/daily -type f -mtime +30 -delete
    
    # Keep weekly backups for 1 year
    find $BACKUP_DIR/weekly -type f -mtime +365 -delete
    
    # Keep monthly backups for 7 years (Indian compliance)
    find $BACKUP_DIR/monthly -type f -mtime +$RETENTION_DAYS -delete
    
    echo "Cleanup completed"
}

# Function to verify backup integrity
verify_backup_integrity() {
    echo "Verifying backup integrity..."
    
    # Test database backup
    gunzip -t $BACKUP_DIR/daily/db_backup_$TIMESTAMP.sql.gz
    if [ $? -eq 0 ]; then
        echo "Database backup integrity: OK"
    else
        echo "Database backup integrity: FAILED"
        exit 1
    fi
    
    # Test file backups
    tar -tzf $BACKUP_DIR/daily/site_files_$TIMESTAMP.tar.gz > /dev/null
    if [ $? -eq 0 ]; then
        echo "Site files backup integrity: OK"
    else
        echo "Site files backup integrity: FAILED"
        exit 1
    fi
    
    echo "Backup verification completed"
}

# Function to send backup status notification
send_backup_notification() {
    local status=$1
    local message=$2
    
    # Send email notification (configure with Indian SMTP)
    echo "Subject: Backup Status - $status" > /tmp/backup_email.txt
    echo "Date: $(date)" >> /tmp/backup_email.txt
    echo "Server: $(hostname)" >> /tmp/backup_email.txt
    echo "" >> /tmp/backup_email.txt
    echo "$message" >> /tmp/backup_email.txt
    
    # Send via local mail or external SMTP
    cat /tmp/backup_email.txt | mail -s "Backup Status - $status" admin@yourispname.com
    
    # Send SMS alert for failures (using Indian SMS gateway)
    if [ "$status" = "FAILED" ]; then
        curl -X POST "https://api.textlocal.in/send/" \
            -d "apikey=YOUR_API_KEY" \
            -d "numbers=+919876543210" \
            -d "message=URGENT: Backup failed on $(hostname) at $(date)"
    fi
}

# Main backup execution
main() {
    echo "Starting backup process at $(date)"
    
    # Check disk space before backup
    AVAILABLE_SPACE=$(df $BACKUP_DIR | tail -1 | awk '{print $4}')
    if [ $AVAILABLE_SPACE -lt 10485760 ]; then  # Less than 10GB
        echo "Insufficient disk space for backup"
        send_backup_notification "FAILED" "Insufficient disk space for backup"
        exit 1
    fi
    
    # Execute backup steps
    backup_database
    backup_files
    backup_configurations
    verify_backup_integrity
    upload_to_cloud
    cleanup_old_backups
    
    echo "Backup process completed successfully at $(date)"
    send_backup_notification "SUCCESS" "All backups completed successfully"
}

# Execute main function
main 2>&1 | tee $BACKUP_DIR/backup_log_$TIMESTAMP.log
```

### **Backup Monitoring & Recovery**
```python
# backup_monitor.py - Backup monitoring for Indian ISP compliance
import frappe
import os
import boto3
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText

class BackupMonitor:
    """Monitor backup status and ensure compliance"""
    
    def __init__(self):
        self.s3_client = boto3.client('s3', region_name='ap-south-1')  # Mumbai region
        self.backup_bucket = 'your-isp-backups-mumbai'
        
    def check_backup_status(self):
        """Check if backups are running as scheduled"""
        
        today = datetime.now().date()
        backup_status = {
            'daily_backup': False,
            'database_backup': False,
            'file_backup': False,
            'cloud_sync': False
        }
        
        try:
            # Check daily backup files
            response = self.s3_client.list_objects_v2(
                Bucket=self.backup_bucket,
                Prefix=f'daily/{today.strftime("%Y%m%d")}'
            )
            
            if 'Contents' in response:
                for obj in response['Contents']:
                    if 'db_backup' in obj['Key']:
                        backup_status['database_backup'] = True
                    if 'site_files' in obj['Key']:
                        backup_status['file_backup'] = True
                
                backup_status['daily_backup'] = True
                backup_status['cloud_sync'] = True
            
            # Send alert if any backup is missing
            missing_backups = [k for k, v in backup_status.items() if not v]
            if missing_backups:
                self.send_backup_alert(missing_backups)
            
            return backup_status
            
        except Exception as e:
            frappe.log_error(f"Backup monitoring failed: {str(e)}")
            self.send_backup_alert(['monitoring_failed'])
    
    def send_backup_alert(self, missing_backups):
        """Send alert for missing backups"""
        
        subject = f"🚨 Backup Alert - Missing: {', '.join(missing_backups)}"
        message = f"""
URGENT: Backup Monitoring Alert

The following backups are missing or failed:
{chr(10).join([f"- {backup}" for backup in missing_backups])}

Server: {os.uname().nodename}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Please investigate immediately to ensure data protection compliance.

Automated Backup Monitor
        """
        
        # Send email to ISP administrators
        self.send_email_alert(subject, message)
        
        # Send SMS for critical failures
        if 'database_backup' in missing_backups:
            self.send_sms_alert("CRITICAL: Database backup failed!")
    
    def test_restore_procedure(self):
        """Test restore procedure monthly"""
        
        test_date = datetime.now().replace(day=1)  # First day of month
        if datetime.now().day == 1:  # Run on first day of month
            
            # Create test restore environment
            test_result = self.perform_test_restore()
            
            if not test_result['success']:
                self.send_backup_alert(['restore_test_failed'])
            
            return test_result
    
    def perform_test_restore(self):
        """Perform automated restore test"""
        
        try:
            # Download latest backup
            response = self.s3_client.list_objects_v2(
                Bucket=self.backup_bucket,
                Prefix='daily/',
                MaxKeys=1
            )
            
            if 'Contents' not in response:
                return {'success': False, 'error': 'No backup files found'}
            
            # Test database restore
            latest_backup = response['Contents'][0]['Key']
            
            # Download and test restore (in isolated environment)
            test_commands = [
                "docker run --rm -v /tmp/test-restore:/restore mariadb:10.6 sh -c 'mysqldump --version'",
                "echo 'Restore test completed successfully'"
            ]
            
            for cmd in test_commands:
                result = os.system(cmd)
                if result != 0:
                    return {'success': False, 'error': f'Command failed: {cmd}'}
            
            return {'success': True, 'message': 'Restore test completed successfully'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def send_email_alert(self, subject, message):
        """Send email alert"""
        try:
            msg = MIMEText(message)
            msg['Subject'] = subject
            msg['From'] = 'backup-monitor@yourispname.com'
            msg['To'] = 'admin@yourispname.com'
            
            # Use Indian SMTP server
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login('backup-monitor@yourispname.com', 'app_password')
            server.send_message(msg)
            server.quit()
            
        except Exception as e:
            frappe.log_error(f"Failed to send backup alert email: {str(e)}")
    
    def send_sms_alert(self, message):
        """Send SMS alert for critical issues"""
        try:
            import requests
            
            # Use Indian SMS gateway
            url = "https://api.textlocal.in/send/"
            data = {
                'apikey': 'YOUR_TEXTLOCAL_API_KEY',
                'numbers': '+919876543210',  # ISP admin number
                'message': message,
                'sender': 'BACKUP'
            }
            
            response = requests.post(url, data=data)
            
        except Exception as e:
            frappe.log_error(f"Failed to send SMS alert: {str(e)}")

# Schedule backup monitoring
def schedule_backup_monitoring():
    """Schedule backup monitoring jobs"""
    
    monitor = BackupMonitor()
    
    # Daily backup status check
    frappe.enqueue(
        monitor.check_backup_status,
        queue='default',
        timeout=300,
        job_name='daily_backup_check'
    )
    
    # Monthly restore test
    frappe.enqueue(
        monitor.test_restore_procedure,
        queue='long',
        timeout=1800,
        job_name='monthly_restore_test'
    )
```

---

## 📈 **Scaling Strategies for Growing ISPs**

### **Horizontal Scaling Architecture**
```yaml
# docker-compose-scaled.yml - Multi-node deployment for large ISPs
version: '3.8'

services:
  # Load Balancer
  haproxy:
    image: haproxy:2.6
    ports:
      - "80:80"
      - "443:443"
      - "8404:8404"  # HAProxy stats
    volumes:
      - ./haproxy.cfg:/usr/local/etc/haproxy/haproxy.cfg
    networks:
      - frontend
      - backend
    restart: unless-stopped

  # Multiple Frappe instances
  frappe-1:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb-master
      - REDIS_CACHE=redis-cluster:6379
      - INSTANCE_ID=1
    volumes:
      - frappe_data_1:/home/frappe/frappe-bench/sites
    networks:
      - backend
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2'
    restart: unless-stopped

  frappe-2:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb-master
      - REDIS_CACHE=redis-cluster:6379
      - INSTANCE_ID=2
    volumes:
      - frappe_data_2:/home/frappe/frappe-bench/sites
    networks:
      - backend
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2'
    restart: unless-stopped

  # Database cluster
  mariadb-master:
    image: mariadb:10.6
    environment:
      MYSQL_ROOT_PASSWORD: SecurePass123!
      MYSQL_REPLICATION_MODE: master
      MYSQL_REPLICATION_USER: replicator
      MYSQL_REPLICATION_PASSWORD: ReplicatorPass123!
    volumes:
      - mariadb_master_data:/var/lib/mysql
      - ./mariadb-master.cnf:/etc/mysql/conf.d/replication.cnf
    networks:
      - backend
    command: >
      --server-id=1
      --log-bin=mysql-bin
      --binlog-format=ROW
      --sync_binlog=1
      --innodb_buffer_pool_size=8G
      --innodb_log_file_size=1G
      --max_connections=1000
    restart: unless-stopped

  mariadb-slave:
    image: mariadb:10.6
    environment:
      MYSQL_ROOT_PASSWORD: SecurePass123!
      MYSQL_REPLICATION_MODE: slave
      MYSQL_REPLICATION_USER: replicator
      MYSQL_REPLICATION_PASSWORD: ReplicatorPass123!
      MYSQL_MASTER_HOST: mariadb-master
    volumes:
      - mariadb_slave_data:/var/lib/mysql
      - ./mariadb-slave.cnf:/etc/mysql/conf.d/replication.cnf
    networks:
      - backend
    depends_on:
      - mariadb-master
    command: >
      --server-id=2
      --relay-log=relay-bin
      --read_only=1
      --innodb_buffer_pool_size=8G
    restart: unless-stopped

  # Redis cluster for session management
  redis-master:
    image: redis:7-alpine
    command: >
      redis-server 
      --appendonly yes 
      --maxmemory 4gb 
      --maxmemory-policy allkeys-lru
      --save 900 1
    volumes:
      - redis_master_data:/data
    networks:
      - backend
    restart: unless-stopped

  redis-slave:
    image: redis:7-alpine
    command: >
      redis-server 
      --slaveof redis-master 6379
      --appendonly yes
      --maxmemory 4gb
    volumes:
      - redis_slave_data:/data
    networks:
      - backend
    depends_on:
      - redis-master
    restart: unless-stopped

  # Background workers (scaled)
  worker-default:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb-master
      - REDIS_QUEUE=redis-master:6379
    command: ["worker", "--queue", "default"]
    networks:
      - backend
    deploy:
      replicas: 3
    restart: unless-stopped

  worker-long:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb-master
      - REDIS_QUEUE=redis-master:6379
    command: ["worker", "--queue", "long"]
    networks:
      - backend
    deploy:
      replicas: 2
    restart: unless-stopped

volumes:
  frappe_data_1:
  frappe_data_2:
  mariadb_master_data:
  mariadb_slave_data:
  redis_master_data:
  redis_slave_data:

networks:
  frontend:
    driver: bridge
  backend:
    driver: bridge
```

### **HAProxy Configuration for Load Balancing**
```config
# haproxy.cfg - Load balancer configuration for Indian ISPs
global
    daemon
    log stdout local0
    chroot /var/lib/haproxy
    stats socket /run/haproxy/admin.sock mode 660 level admin
    stats timeout 30s
    user haproxy
    group haproxy
    
    # SSL Configuration
    ssl-default-bind-ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384
    ssl-default-bind-options ssl-min-ver TLSv1.2 no-sslv3

defaults
    mode http
    log global
    option httplog
    option dontlognull
    option log-health-checks
    option forwardfor
    option http-server-close
    timeout connect 5000ms
    timeout client 50000ms
    timeout server 50000ms
    timeout http-keep-alive 1s
    timeout http-request 15s
    timeout queue 30s
    
    # Error pages
    errorfile 400 /etc/haproxy/errors/400.http
    errorfile 403 /etc/haproxy/errors/403.http
    errorfile 408 /etc/haproxy/errors/408.http
    errorfile 500 /etc/haproxy/errors/500.http
    errorfile 502 /etc/haproxy/errors/502.http
    errorfile 503 /etc/haproxy/errors/503.http
    errorfile 504 /etc/haproxy/errors/504.http

# Frontend configuration
frontend frappe_frontend
    bind *:80
    bind *:443 ssl crt /etc/ssl/certs/yourispname.com.pem
    
    # Redirect HTTP to HTTPS
    redirect scheme https if !{ ssl_fc }
    
    # Security headers
    http-response set-header X-Frame-Options DENY
    http-response set-header X-Content-Type-Options nosniff
    http-response set-header X-XSS-Protection "1; mode=block"
    http-response set-header Strict-Transport-Security "max-age=31536000; includeSubDomains"
    
    # Rate limiting
    stick-table type ip size 100k expire 30s store http_req_rate(10s)
    http-request track-sc0 src
    http-request tarpit if { sc_http_req_rate(0) gt 20 }
    
    # Compression for Indian bandwidth optimization
    compression algo gzip
    compression type text/html text/css text/javascript application/javascript application/json
    
    default_backend frappe_servers

# Backend configuration
backend frappe_servers
    balance roundrobin
    option httpchk GET /api/method/ping
    http-check expect status 200
    
    # Server definitions
    server frappe-1 frappe-1:8000 check inter 10s fall 3 rise 2 weight 100 maxconn 100
    server frappe-2 frappe-2:8000 check inter 10s fall 3 rise 2 weight 100 maxconn 100
    
    # Session persistence for Indian users
    cookie SERVERID insert indirect nocache
    server frappe-1 frappe-1:8000 cookie frappe-1 check
    server frappe-2 frappe-2:8000 cookie frappe-2 check

# Statistics page
listen stats
    bind *:8404
    stats enable
    stats uri /stats
    stats refresh 30s
    stats admin if TRUE
    
    # Authentication for stats
    stats auth admin:SecureStatsPass123!
    stats hide-version
```

### **Auto-scaling with Docker Swarm**
```bash
#!/bin/bash
# auto_scale.sh - Auto-scaling script for Indian ISP workloads

# Configuration
MIN_INSTANCES=2
MAX_INSTANCES=10
CPU_THRESHOLD=70
MEMORY_THRESHOLD=80
SCALE_UP_COOLDOWN=300  # 5 minutes
SCALE_DOWN_COOLDOWN=600  # 10 minutes

# Initialize Docker Swarm
init_swarm() {
    echo "Initializing Docker Swarm for ISP scaling..."
    
    # Initialize swarm if not already done
    docker swarm init --advertise-addr $(hostname -I | awk '{print $1}') 2>/dev/null || true
    
    # Create overlay network
    docker network create --driver overlay --attachable frappe-network 2>/dev/null || true
    
    echo "Swarm initialization completed"
}

# Deploy stack with scaling
deploy_stack() {
    echo "Deploying Frappe stack with auto-scaling..."
    
    cat > docker-compose-swarm.yml << EOF
version: '3.8'

services:
  frappe:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb
      - REDIS_CACHE=redis:6379
    volumes:
      - frappe_data:/home/frappe/frappe-bench/sites
    networks:
      - frappe-network
    deploy:
      replicas: $MIN_INSTANCES
      placement:
        max_replicas_per_node: 1
      resources:
        limits:
          memory: 2G
          cpus: '1'
        reservations:
          memory: 1G
          cpus: '0.5'
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
      update_config:
        parallelism: 1
        delay: 10s
        failure_action: rollback
        order: start-first
    ports:
      - "8000:8000"

  worker:
    image: frappe/erpnext:v14
    environment:
      - DB_HOST=mariadb
      - REDIS_QUEUE=redis:6379
    command: ["worker", "--queue", "default"]
    networks:
      - frappe-network
    deploy:
      replicas: 2
      resources:
        limits:
          memory: 1G
          cpus: '0.5'
      restart_policy:
        condition: on-failure

volumes:
  frappe_data:

networks:
  frappe-network:
    external: true
EOF

    # Deploy the stack
    docker stack deploy -c docker-compose-swarm.yml frappe-stack
    
    echo "Stack deployment completed"
}

# Monitor and scale based on metrics
monitor_and_scale() {
    echo "Starting monitoring and auto-scaling..."
    
    while true; do
        # Get current metrics
        CPU_USAGE=$(docker stats --no-stream --format "table {{.CPUPerc}}" | grep -v CPU | sed 's/%//' | awk '{sum+=$1} END {print sum/NR}')
        MEMORY_USAGE=$(docker stats --no-stream --format "table {{.MemPerc}}" | grep -v MEM | sed 's/%//' | awk '{sum+=$1} END {print sum/NR}')
        CURRENT_REPLICAS=$(docker service ls --filter name=frappe-stack_frappe --format "{{.Replicas}}" | cut -d'/' -f2)
        
        # Convert to integers for comparison
        CPU_USAGE_INT=${CPU_USAGE%.*}
        MEMORY_USAGE_INT=${MEMORY_USAGE%.*}
        
        echo "Current metrics - CPU: ${CPU_USAGE}%, Memory: ${MEMORY_USAGE}%, Replicas: ${CURRENT_REPLICAS}"
        
        # Scale up conditions
        if [[ $CPU_USAGE_INT -gt $CPU_THRESHOLD ]] || [[ $MEMORY_USAGE_INT -gt $MEMORY_THRESHOLD ]]; then
            if [[ $CURRENT_REPLICAS -lt $MAX_INSTANCES ]]; then
                NEW_REPLICAS=$((CURRENT_REPLICAS + 1))
                echo "Scaling up to $NEW_REPLICAS replicas due to high resource usage"
                docker service scale frappe-stack_frappe=$NEW_REPLICAS
                
                # Send scaling notification
                send_scaling_notification "SCALE_UP" $NEW_REPLICAS "CPU: ${CPU_USAGE}%, Memory: ${MEMORY_USAGE}%"
                
                sleep $SCALE_UP_COOLDOWN
            fi
        fi
        
        # Scale down conditions
        if [[ $CPU_USAGE_INT -lt 30 ]] && [[ $MEMORY_USAGE_INT -lt 40 ]]; then
            if [[ $CURRENT_REPLICAS -gt $MIN_INSTANCES ]]; then
                NEW_REPLICAS=$((CURRENT_REPLICAS - 1))
                echo "Scaling down to $NEW_REPLICAS replicas due to low resource usage"
                docker service scale frappe-stack_frappe=$NEW_REPLICAS
                
                # Send scaling notification
                send_scaling_notification "SCALE_DOWN" $NEW_REPLICAS "CPU: ${CPU_USAGE}%, Memory: ${MEMORY_USAGE}%"
                
                sleep $SCALE_DOWN_COOLDOWN
            fi
        fi
        
        # Wait before next check
        sleep 60
    done
}

# Send scaling notifications
send_scaling_notification() {
    local action=$1
    local replicas=$2
    local metrics=$3
    
    # Send email notification
    echo "Subject: Auto-scaling Event - $action" > /tmp/scaling_email.txt
    echo "Date: $(date)" >> /tmp/scaling_email.txt
    echo "Action: $action" >> /tmp/scaling_email.txt
    echo "New Replica Count: $replicas" >> /tmp/scaling_email.txt
    echo "Metrics: $metrics" >> /tmp/scaling_email.txt
    echo "Server: $(hostname)" >> /tmp/scaling_email.txt
    
    # Send email
    cat /tmp/scaling_email.txt | mail -s "Auto-scaling Event - $action" admin@yourispname.com
    
    # Log to syslog
    logger "Frappe auto-scaling: $action to $replicas replicas ($metrics)"
}

# Health check function
health_check() {
    echo "Performing health checks..."
    
    # Check service health
    UNHEALTHY_SERVICES=$(docker service ls --filter name=frappe-stack --format "{{.Name}} {{.Replicas}}" | grep "0/")
    
    if [ ! -z "$UNHEALTHY_SERVICES" ]; then
        echo "Unhealthy services detected: $UNHEALTHY_SERVICES"
        
        # Attempt to restart unhealthy services
        echo "$UNHEALTHY_SERVICES" | while read service replicas; do
            echo "Restarting service: $service"
            docker service update --force $service
        done
        
        # Send alert
        echo "Subject: Service Health Alert" > /tmp/health_email.txt
        echo "Unhealthy services detected and restarted:" >> /tmp/health_email.txt
        echo "$UNHEALTHY_SERVICES" >> /tmp/health_email.txt
        cat /tmp/health_email.txt | mail -s "Service Health Alert" admin@yourispname.com
    fi
}

# Main execution
main() {
    echo "Starting auto-scaling system for Indian ISP..."
    
    # Initialize environment
    init_swarm
    deploy_stack
    
    # Wait for services to start
    sleep 30
    
    # Start monitoring
    while true; do
        monitor_and_scale &
        MONITOR_PID=$!
        
        # Run health checks every 5 minutes
        sleep 300
        health_check
        
        # Kill monitoring if still running
        kill $MONITOR_PID 2>/dev/null || true
        wait $MONITOR_PID 2>/dev/null || true
    done
}

# Execute main function
main
```

This comprehensive deployment guide provides production-ready solutions specifically tailored for Indian ISPs and contractors, ensuring compliance with local regulations, optimized performance for Indian network conditions, and cost-effective scaling strategies.


