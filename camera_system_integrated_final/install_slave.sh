#!/bin/bash
SLAVES = {
    "rpi2": {"ip": "192.168.0.50"},
    "rpi3": {"ip": "192.168.0.231"},
    "rpi4": {"ip": "192.168.0.232"},
    "rpi5": {"ip": "192.168.0.233"},
    "rpi6": {"ip": "192.168.0.234", "mac": "2c:cf:67:63:36:bb"},
    "rpi7": {"ip": "192.168.0.235"},
}

for slave in "${SLAVES[@]}"; do
    IFS=':' read -r hostname ip <<< "$slave"
    echo "Installing on $hostname ($ip)..."

    # SSH into the slave device and run installation commands
    ssh "andrc1@$ip" << EOF
        sudo apt update
        sudo apt install -y python3 python3-pip
        python3 -m venv /home/andrc1/slave/venv
        source /home/andrc1/slave/venv/bin/activate

        # Create a generic requirements.txt file
        echo "Creating requirements.txt file..."
        cat > /home/andrc1/slave/requirements.txt << 'EOL'
# Example Python packages
requests==2.28.1
numpy==1.23.5
pandas==1.5.3
EOL

        # Install packages from requirements.txt
        pip install -r /home/andrc1/slave/requirements.txt

        # Create systemd service file
        sudo bash -c 'cat > /etc/systemd/system/slave_module.service << EOL
[Unit]
Description=Slave Module Service
After=network.target

[Service]
ExecStart=/home/andrc1/slave/venv/bin/python /home/andrc1/slave/slave_module.py
WorkingDirectory=/home/andrc1/slave
StandardOutput=inherit
StandardError=inherit
Restart=always
User=andrc1

[Install]
WantedBy=multi-user.target
EOL'

        # Enable and start the service
        sudo systemctl enable slave_module.service
        sudo systemctl start slave_module.service

        # Cleanup old files and unnecessary items
        echo "Cleaning up old files and unnecessary items..."
        CLEANUP_DIR="/home/andrc1/Desktop/cleanup_$(date +%Y%m%d_%H%M%S)"
        mkdir -p \$CLEANUP_DIR

        # Move old files and unnecessary items to the cleanup directory
        find /home/andrc1/slave -type f -name "*.bak" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.old" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.tmp" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.swp" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.save" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.log" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type d -name "temp" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type d -name "tmp" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type d -name "cache" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.conf.old" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.cfg.old" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type d -name "old_files" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type d -name "unnecessary_scripts" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type d -name "unnecessary_folders" -exec mv {} \$CLEANUP_DIR \;
        find /home/andrc1/slave -type f -name "*.temp" -exec mv {} \$CLEANUP_DIR \;

        echo "Cleanup complete. Files moved to \$CLEANUP_DIR for inspection."

        # Remove and disable any existing and possibly interfering .service files
        echo "Removing and disabling interfering .service files..."
        for service in \$(systemctl list-units --type=service --state=active | grep ".service" | awk '{print \$1}'); do
            if [ "\$service" != "slave_module.service" ]; then
                sudo systemctl stop \$service
                sudo systemctl disable \$service
                sudo rm /etc/systemd/system/\$service
            fi
        done

        echo "Interfering .service files removed and disabled."

        # Shutdown the slave device
        echo "Shutting down the slave device..."
        sudo shutdown -h now
EOF

    echo "Installation complete on $hostname ($ip)."
done

echo "All installations complete."
