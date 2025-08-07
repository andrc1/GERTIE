#!/bin/bash

echo "Installing integrated camera services..."

cat > /etc/systemd/system/camera_master.service << 'EOF'
[Unit]
Description=Integrated Camera Master GUI
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/pi/camera_system_integrated/master/__main__.py
WorkingDirectory=/home/pi/camera_system_integrated/master
Restart=always
User=pi

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/camera_slave.service << 'EOF'
[Unit]
Description=Integrated Camera Slave Listener
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/pi/camera_system_integrated/slave/__main__.py
WorkingDirectory=/home/pi/camera_system_integrated/slave
Restart=always
User=pi

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo "Services ready. Use one of these commands:"
echo "  sudo systemctl enable --now camera_master.service"
echo "  sudo systemctl enable --now camera_slave.service"