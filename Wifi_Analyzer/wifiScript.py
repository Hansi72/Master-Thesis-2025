import time
import subprocess
import os
import sys
import re
import datetime
from collections import defaultdict

def check_root_privileges():
    """Checks if the script is run with root privileges."""
    if not os.geteuid() == 0:
        print("This script needs to be run with sudo/root privileges for network interface manipulation.")
        sys.exit(1)

def choose_interface():
    try:
        # The 'iw dev' command lists all wireless devices
        stdout, _ = run_command(["iw", "dev"], capture_output=True)
        interfaces = []
        for line in stdout.splitlines():
            # Looks for lines that define a wireless device
            if "Interface" in line:
                # Extracts the interface name from the line
                interfaces.append(line.strip().split()[1])
    except Exception as e:
        print(f"Could not get interfaces: {e}")
        return None

    print("\nAvailable wireless interfaces:")
    for i, interface in enumerate(interfaces, 1):
        print(f"  {i}) {interface}")

    while True:
        try:
            choice = input(f"Please select an interface (1-{len(interfaces)}): ")
            index = int(choice) - 1
            if 0 <= index < len(interfaces):
                interfaceName = interfaces[index]
                print(f"Interface selected: {interfaceName}")
                break
            else:
                print("Invalid selection. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a number.")
    return interfaceName

def run_command(command, check_error=True, capture_output=False, shell=False):
    """Helper function to run shell commands."""
    print(f"Executing: {' '.join(command) if not shell else command}")
    try:
        process = subprocess.run(command, check=check_error, capture_output=capture_output, text=True, shell=shell)
        if capture_output:
            return process.stdout.strip(), process.stderr.strip()
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {e}")
        if capture_output:
            print(f"STDOUT: {e.stdout}")
            print(f"STDERR: {e.stderr}")
        return False
    except FileNotFoundError:
        print(f"Error: Command '{command[0]}' not found. Make sure it's installed and in your PATH.")
        return False
    except Exception as e:
        print(f"An unexpected error occurred while running command: {e}")
        return False

def get_wifi_info(interface):
    """
    Scans for nearby wireless networks and returns a detailed breakdown
    of each available network, including multiple protocols if present.
    """

    data, _ = run_command(f'sudo iw dev {interface} scan 2>/dev/null', check_error=False, capture_output=True, shell=True)

    if not data:
        print("Could not retrieve wireless scan data. Check interface and permissions.")
        return defaultdict(list)

    networks = re.split(r'BSS\s+([0-9a-fA-F:]{17})(?:\(on\s+[^)]+\))?\s+', data)[1:]

    wifi_data = defaultdict(list)

    # Iterate through the chunks of data for each BSS.
    for i in range(0, len(networks), 2):
        mac_address = networks[i]
        ap_data = networks[i+1]

        # Use a temporary dictionary to store the parsed data for the current AP.
        current_ap_info = {
            "ssid": "Hidden Network", # Default for hidden networks
            "rssi": None,
            "channel": None,
            "frequency": None,
            "security": "Open", # Default security
            "protocol": "802.11b/g" # Default protocol
        }

        # Extract SSID and signal strength first, as they are essential.
        ssid_match = re.search(r'SSID: (.+)', ap_data)
        if ssid_match:
            current_ap_info["ssid"] = ssid_match.group(1).strip()

        signal_match = re.search(r'signal: (-?\d+\.\d+)\s+dBm', ap_data)
        if signal_match:
            current_ap_info["rssi"] = float(signal_match.group(1))

        # determine channel
        channel_match = re.search(r'\*\s+primary channel:\s+(\d+)', ap_data)
        if channel_match:
            current_ap_info["channel"] = int(channel_match.group(1))
        
        # determine frequency
        freq_match = re.search(r'^\s+freq:\s+(\d+)', ap_data, re.MULTILINE)
        if freq_match:
            current_ap_info["frequency"] = int(freq_match.group(1))

        # Determine the highest supported Wi-Fi protocol by checking for capability blocks.
        if "HE Capabilities" in ap_data:
            current_ap_info["protocol"] = "802.11ax (Wi-Fi 6)"
        elif "VHT Capabilities" in ap_data:
            current_ap_info["protocol"] = "802.11ac (Wi-Fi 5)"
        elif "HT Capabilities" in ap_data:
            current_ap_info["protocol"] = "802.11n (Wi-Fi 4)"

        # Determine the security type. We check for the most modern/secure first.
        # Check for RSN block (WPA2/WPA3)
        rsn_match = re.search(r'RSN:\s*([\S\s]+?)(?:\n\s*[^W]|$)', ap_data)
        if rsn_match:
            rsn_block = rsn_match.group(1)
            # SAE is a key indicator for WPA3
            if "SAE" in rsn_block:
                current_ap_info["security"] = "WPA3"
            else:
                current_ap_info["security"] = "WPA2"
        # Check for WPA block (WPA/WPA1) if no RSN block found.
        elif "WPA:" in ap_data:
            current_ap_info["security"] = "WPA"
        # Check for WEP
        elif "WEP" in ap_data and "capability" in ap_data:
            current_ap_info["security"] = "WEP"
        # If none of the above, it's open, which is the default.

        # Only store the data if an RSSI was found.
        if current_ap_info["rssi"] is not None:
            wifi_data[current_ap_info["ssid"]].append(current_ap_info)

    return wifi_data

def setup_monitor_mode(interface):
    """Puts the specified interface into monitor mode."""
    print(f"Setting up monitor mode on {interface}...")
    run_command(["sudo", "airmon-ng", "check", "kill"])
    stdout, stderr = run_command(["sudo", "airmon-ng", "start", interface], capture_output=True)
    if not stdout:
        print("Failed to start monitor mode with airmon-ng. Check interface name and permissions.")
        return None

    match = re.search(r'\(monitor mode enabled on (.*?)\)', stdout)
    if match:
        monitor_interface = match.group(1)
        print(f"Monitor mode enabled on {monitor_interface}")
        return monitor_interface
    else:
        print("Could not determine monitor interface name from airmon-ng output. Check output below:")
        print(stdout)
        return None

def stop_monitor_mode(interface):
    """Stops monitor mode on the specified interface."""
    print(f"Stopping monitor mode on {interface}...")
    run_command(["sudo", "airmon-ng", "stop", interface])
    print("Restarting NetworkManager and wpa_supplicant...")
    run_command(["sudo", "systemctl", "start", "NetworkManager"], check_error=False)
    run_command(["sudo", "systemctl", "start", "wpa_supplicant"], check_error=False)
    time.sleep(5) # Give it a moment to recover


def main():
    
    check_root_privileges()

    interfaceName = choose_interface()

    #if interface is busy etc, run airmon-ng check kill..
    #run_command(["sudo", "airmon-ng", "check", "kill"], check_error=False)

    networks = get_wifi_info(interfaceName)
    
    if networks:
        print("\n--- Detected Wi-Fi Networks ---")
        for ssid, protocols in networks.items():
            print(f"SSID: {ssid}")
            for protocol_info in protocols:
                print(f"  - Protocol: {protocol_info['protocol']}")
                print(f"    RSSI: {protocol_info['rssi']} dBm")
                print(f"    Channel: {protocol_info['channel']}")
                print(f"    Frequency: {protocol_info['frequency']} MHz")
                print(f"    Security: {protocol_info['security']}")
            print("-" * 20)
    else:
        print("No networks found or scan failed.")

    #run_command(["sudo", "./reset.sh"])

main()
