#!/bin/bash

# Restart All Slave Services Script
# This script restarts the camera_slave service on all configured devices

# Configuration
declare -A SLAVES=(
    ["rep1"]="192.168.0.201"
    ["rep2"]="192.168.0.202"
    ["rep3"]="192.168.0.203"
    ["rep4"]="192.168.0.204"
    ["rep5"]="192.168.0.205"
    ["rep6"]="192.168.0.206"
    ["rep7"]="192.168.0.207"
)

SLAVE_USER="pi"
SSH_OPTS="-o ConnectTimeout=10 -o StrictHostKeyChecking=no"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${BLUE}[INFO]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; }
success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }

restart_slave_service() {
    local slave_name=$1
    local slave_ip=$2
    
    log "Restarting service on $slave_name ($slave_ip)..."
    
    # Test connectivity first
    if ! ping -c 1 -W 3 "$slave_ip" &> /dev/null; then
        error "$slave_name is not reachable"
        return 1
    fi
    
    # Stop service
    log "  Stopping camera_slave service..."
    if ssh $SSH_OPTS "$SLAVE_USER@$slave_ip" "sudo systemctl stop camera_slave" 2>/dev/null; then
        success "  Service stopped"
    else
        warning "  Failed to stop service (may not be running)"
    fi
    
    sleep 2
    
    # Start service
    log "  Starting camera_slave service..."
    if ssh $SSH_OPTS "$SLAVE_USER@$slave_ip" "sudo systemctl start camera_slave" 2>/dev/null; then
        success "  Service started"
    else
        error "  Failed to start service"
        return 1
    fi
    
    sleep 2
    
    # Check status
    log "  Checking service status..."
    local status=$(ssh $SSH_OPTS "$SLAVE_USER@$slave_ip" "sudo systemctl is-active camera_slave" 2>/dev/null)
    
    if [ "$status" = "active" ]; then
        success "$slave_name service restarted successfully"
        return 0
    else
        error "$slave_name service status: $status"
        
        # Show recent logs
        log "  Recent logs from $slave_name:"
        ssh $SSH_OPTS "$SLAVE_USER@$slave_ip" "sudo journalctl -u camera_slave --no-pager -n 5" 2>/dev/null
        return 1
    fi
}

show_service_status() {
    local slave_name=$1
    local slave_ip=$2
    
    if ping -c 1 -W 3 "$slave_ip" &> /dev/null; then
        local status=$(ssh $SSH_OPTS "$SLAVE_USER@$slave_ip" "sudo systemctl is-active camera_slave" 2>/dev/null)
        if [ "$status" = "active" ]; then
            echo "  $slave_name ($slave_ip): ✅ Active"
        else
            echo "  $slave_name ($slave_ip): ❌ $status"
        fi
    else
        echo "  $slave_name ($slave_ip): 🔴 Unreachable"
    fi
}

main() {
    echo "=========================================="
    echo "🔄 SLAVE SERVICE RESTART SCRIPT"
    echo "=========================================="
    
    # Parse arguments
    local specific_slave=""
    local status_only=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            -s|--slave)
                specific_slave="$2"
                shift 2
                ;;
            --status)
                status_only=true
                shift
                ;;
            -h|--help)
                echo "Usage: $0 [OPTIONS]"
                echo "Options:"
                echo "  -s, --slave SLAVE    Restart specific slave only"
                echo "  --status            Show status only, don't restart"
                echo "  -h, --help          Show this help"
                exit 0
                ;;
            *)
                error "Unknown option: $1"
                exit 1
                ;;
        esac
    done
    
    if [ "$status_only" = true ]; then
        log "Checking service status on all slaves..."
        for slave_name in "${!SLAVES[@]}"; do
            show_service_status "$slave_name" "${SLAVES[$slave_name]}"
        done
        exit 0
    fi
    
    if [ -n "$specific_slave" ]; then
        if [ -z "${SLAVES[$specific_slave]}" ]; then
            error "Unknown slave: $specific_slave"
            echo "Available slaves: ${!SLAVES[@]}"
            exit 1
        fi
        
        restart_slave_service "$specific_slave" "${SLAVES[$specific_slave]}"
        exit $?
    fi
    
    # Restart all slaves
    local success_count=0
    local total_count=${#SLAVES[@]}
    
    for slave_name in "${!SLAVES[@]}"; do
        slave_ip="${SLAVES[$slave_name]}"
        
        if restart_slave_service "$slave_name" "$slave_ip"; then
            success_count=$((success_count + 1))
        fi
        
        echo # Add spacing between slaves
    done
    
    echo "=========================================="
    log "Service restart summary: $success_count/$total_count successful"
    
    if [ $success_count -eq $total_count ]; then
        success "All slave services restarted successfully!"
        
        log "Waiting 5 seconds for services to fully initialize..."
        sleep 5
        
        log "Final status check:"
        for slave_name in "${!SLAVES[@]}"; do
            show_service_status "$slave_name" "${SLAVES[$slave_name]}"
        done
        
    else
        warning "Some slave services failed to restart properly"
        log "Check individual slave logs for more details"
    fi
    
    echo "=========================================="
}

main "$@"
