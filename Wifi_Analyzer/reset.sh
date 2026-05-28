#!/bin/bash
# This script resets network interfaces, stopping monitor mode and restarting network services.

# --- Helper function to run commands ---
run_command() {
  echo "Executing: $@"
  if ! "$@"; then
    echo "Error: Command failed."
    return 1
  fi
  return 0
}

# --- Function to get monitor interfaces ---
get_monitor_interfaces() {
  iwconfig | grep 'Mode:Monitor' | awk '{print $1}'
}

# --- Function to stop monitor mode on a given interface ---
stop_monitor_mode() {
  interface="$1"
  echo "Stopping monitor mode on $interface..."
  sudo airmon-ng stop "$interface"
}

# --- Function to restart network services ---
restart_network_services() {
  echo "Restarting network services..."
  # Try systemctl first (for systemd-based systems)
  run_command sudo systemctl restart NetworkManager
  run_command sudo systemctl restart wpa_supplicant
  # Fallback to service command (for older sysvinit systems)
  run_command sudo service NetworkManager restart
  run_command sudo service wpa_supplicant restart
}

# --- Main script logic ---

# Check if the script is run with sudo
if [[ $EUID -ne 0 ]]; then
  echo "This script must be run with sudo."
  exit 1
fi

# Find interfaces in monitor mode
monitor_interfaces=$(get_monitor_interfaces)

if [[ -n "$monitor_interfaces" ]]; then
  echo "Found the following interfaces in monitor mode:"
  for interface in $monitor_interfaces; do
    echo "  - $interface"
    stop_monitor_mode "$interface"
  done
  echo "Monitor mode has been stopped on all detected interfaces."
else
  echo "No interfaces found in monitor mode."
fi

restart_network_services
echo "Network services should be restored."
echo "Script finished."
