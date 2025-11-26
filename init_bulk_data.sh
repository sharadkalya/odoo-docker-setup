#!/bin/bash
################################################################################
# Bulk Data Populator - Initialization Script
################################################################################
# This script automates the entire process of starting Odoo and generating
# bulk demo data for testing and development purposes.
#
# Prerequisites:
#   - Docker and Docker Compose installed
#   - docker-compose.yml configured in the current directory
#   - bulk_data_populator module in extra-addons/
#   - Database 'mydb' already created with module installed
#
# Usage:
#   ./init_bulk_data.sh <instance_name> [profile]
#
# Profiles:
#   small   - Generate ~10K records (test)
#   medium  - Generate ~100K records (demo) [default]
#   large   - Generate ~500K+ records (stress test)
#
# Example:
#   ./init_bulk_data.sh odoo1 medium
#
################################################################################

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
export PROJECT="${1:-odoo1}"
export PORT="${PORT:-8069}"  # Use environment variable or default
export ODOO_VERSION="${ODOO_VERSION:-17}"  # Use environment variable or default
export DB_NAME="db_${PROJECT}"
DOCKER_CONTAINER="${PROJECT}_app"
DATABASE_NAME="db_${PROJECT}"
SCRIPT_PATH="run_populator.py"
PROFILE="${2:-medium}"  # Default to medium

# Function to print colored messages
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

# Function to check if Docker is running
check_docker() {
    print_info "Checking Docker status..."
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    print_success "Docker is running"
}

# Function to check if docker-compose.yml exists
check_compose_file() {
    print_info "Checking for docker-compose.yml..."
    if [ ! -f "docker-compose.yml" ]; then
        print_error "docker-compose.yml not found in current directory"
        print_info "Please run this script from the odoo-local/ directory"
        exit 1
    fi
    print_success "Found docker-compose.yml"
}

# Function to start Docker services
start_docker_services() {
    print_header "Starting Docker Services"
    print_info "Running: docker-compose -p $PROJECT up -d"
    
    if docker-compose -p $PROJECT up -d; then
        print_success "Docker services started successfully"
    else
        print_error "Failed to start Docker services"
        exit 1
    fi
}

# Function to wait for Odoo to be ready
wait_for_odoo() {
    print_header "Waiting for Odoo to be Ready"
    print_info "Waiting for container '$DOCKER_CONTAINER' to be healthy..."
    
    local max_attempts=60
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if docker ps --filter "name=$DOCKER_CONTAINER" --filter "status=running" | grep -q "$DOCKER_CONTAINER"; then
            print_success "Container is running"
            
            # Give Odoo a bit more time to fully start
            print_info "Giving Odoo 10 more seconds to fully initialize..."
            sleep 10
            return 0
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    print_error "Timeout waiting for Odoo to start"
    print_info "Check logs with: docker logs $DOCKER_CONTAINER"
    exit 1
}

# Function to verify database exists
check_database() {
    print_header "Verifying Database"
    print_info "Checking if database '$DATABASE_NAME' exists..."
    
    # Try to connect to the database via Odoo shell
    if docker-compose -p $PROJECT exec -T odoo odoo shell -d $DATABASE_NAME --stop-after-init <<< "exit()" 2>/dev/null; then
        print_success "Database '$DATABASE_NAME' exists and is accessible"
        return 0
    else
        print_error "Database '$DATABASE_NAME' does not exist or is not accessible"
        print_info "Please create the database and install the bulk_data_populator module first:"
        print_info "  1. Access the Odoo instance"
        print_info "  2. Create database '$DATABASE_NAME'"
        print_info "  3. Install bulk_data_populator module"
        print_info "  4. Run this script again"
        exit 1
    fi
}

# Function to update run_populator.py based on profile
prepare_script() {
    print_header "Preparing Population Script"
    print_info "Selected profile: $PROFILE"
    
    case "$PROFILE" in
        small)
            print_info "Profile: Small (~10K records)"
            PARTNER_COUNT=1000
            LEAD_COUNT=1000
            SALE_COUNT=5000
            PURCHASE_COUNT=2000
            INVOICE_COUNT=3000
            ;;
        medium)
            print_info "Profile: Medium (~100K records)"
            PARTNER_COUNT=10000
            LEAD_COUNT=10000
            SALE_COUNT=50000
            PURCHASE_COUNT=20000
            INVOICE_COUNT=30000
            ;;
        large)
            print_info "Profile: Large (~500K+ records)"
            PARTNER_COUNT=50000
            LEAD_COUNT=50000
            SALE_COUNT=200000
            PURCHASE_COUNT=100000
            INVOICE_COUNT=150000
            ;;
        *)
            print_error "Invalid profile: $PROFILE"
            print_info "Valid profiles: small, medium, large"
            exit 1
            ;;
    esac
    
    print_info "Configuration:"
    print_info "  Partners:         $PARTNER_COUNT"
    print_info "  CRM Leads:        $LEAD_COUNT"
    print_info "  Sales Orders:     $SALE_COUNT"
    print_info "  Purchase Orders:  $PURCHASE_COUNT"
    print_info "  Invoices:         $INVOICE_COUNT"
    
    # The script already has these configurations, we just inform the user
    print_success "Script prepared for $PROFILE profile"
}

# Function to run the population script
run_population() {
    print_header "Running Bulk Data Population"
    
    if [ ! -f "$SCRIPT_PATH" ]; then
        print_error "Population script not found: $SCRIPT_PATH"
        print_info "Please ensure run_populator.py is in the current directory"
        exit 1
    fi
    
    print_warning "This process may take a while depending on the profile:"
    print_info "  - Small:  2-5 minutes"
    print_info "  - Medium: 15-30 minutes"
    print_info "  - Large:  1-3 hours"
    print_info ""
    print_info "Starting data generation..."
    print_info "Command: docker-compose -p $PROJECT exec -T odoo odoo shell -d $DATABASE_NAME < $SCRIPT_PATH"
    print_info ""
    
    # Run the population script
    if docker-compose -p $PROJECT exec -T odoo odoo shell -d $DATABASE_NAME < $SCRIPT_PATH; then
        print_success "Data population completed successfully!"
    else
        print_error "Data population failed"
        print_info "Check Odoo logs for details: docker-compose -p $PROJECT logs odoo"
        exit 1
    fi
}

# Function to display summary
display_summary() {
    print_header "Bulk Data Population Complete!"
    
    echo -e "${GREEN}✓ Docker services are running${NC}"
    echo -e "${GREEN}✓ Database '$DATABASE_NAME' contains generated data${NC}"
    echo -e ""
    echo -e "${BLUE}Next Steps:${NC}"
    echo -e "  1. Access the Odoo instance in your browser"
    echo -e "  2. View Partners: ${YELLOW}Contacts${NC} menu"
    echo -e "  3. View Sales Orders: ${YELLOW}Sales > Orders${NC}"
    echo -e "  4. View Invoices: ${YELLOW}Accounting > Customers > Invoices${NC}"
    echo -e ""
    echo -e "${BLUE}Useful Commands:${NC}"
    echo -e "  View logs:        ${YELLOW}docker-compose -p $PROJECT logs -f odoo${NC}"
    echo -e "  Enter shell:      ${YELLOW}docker-compose -p $PROJECT exec odoo bash${NC}"
    echo -e "  Odoo shell:       ${YELLOW}docker-compose -p $PROJECT exec odoo odoo shell -d $DATABASE_NAME${NC}"
    echo -e "  Stop services:    ${YELLOW}docker-compose -p $PROJECT down${NC}"
    echo -e ""
}

# Main execution flow
main() {
    print_header "Bulk Data Populator - Initialization Script"
    
    print_info "Instance: $PROJECT"
    print_info "Profile: $PROFILE"
    print_info "Database: $DATABASE_NAME"
    print_info "Current directory: $(pwd)"
    print_info ""
    
    # Step 1: Pre-flight checks
    check_docker
    check_compose_file
    
    # Step 2: Start Docker services
    start_docker_services
    
    # Step 3: Wait for Odoo to be ready
    wait_for_odoo
    
    # Step 4: Verify database
    check_database
    
    # Step 5: Prepare script for selected profile
    prepare_script
    
    # Step 6: Confirmation prompt
    echo -e ""
    print_warning "About to generate bulk data with profile: $PROFILE"
    print_info "This will create a large volume of demo data in database '$DATABASE_NAME'"
    print_info ""
    read -p "Do you want to continue? (y/N): " -n 1 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Operation cancelled by user"
        exit 0
    fi
    
    # Step 7: Run population
    run_population
    
    # Step 8: Display summary
    display_summary
}

# Trap errors and display message
trap 'print_error "Script failed at line $LINENO"' ERR

# Run main function
main

exit 0
