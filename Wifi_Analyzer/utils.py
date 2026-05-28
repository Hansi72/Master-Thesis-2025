# wifi_analyzer/utils.py
import subprocess
import os
import sys
import re
import datetime
import time
from collections import defaultdict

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

#returns rssi of all detected access points in dBm
def get_rssi(interface):
    data = run_command(f'sudo iw dev {interface} scan 2>&1 | grep -E "SSID|signal:"', capture_output=True, check_error=False, shell=True)

    signal_data = {}
    last_signal = None

    signal_pattern = re.compile(r'signal: (-?\d+\.\d+)\s+dBm')
    ssid_pattern = re.compile(r'SSID: (.+)')

    lines = data[0].strip().split('\n')
    for line in lines:
        line = line.strip()

        # Check for a signal in the current line.
        signal_match = signal_pattern.search(line)
        if signal_match:
            # Extract the float value for comparison.
            # .group(1) now only contains the number thanks to the parentheses in the regex.
            last_signal = float(signal_match.group(1))
            continue

        # Check for an SSID in the current line.
        ssid_match = ssid_pattern.search(line)
        if ssid_match:
            ssid = ssid_match.group(1).strip()

            # If an SSID is found and we have a signal from a previous line,
            # process the entry.
            if last_signal is not None:
                # Check if the SSID already exists in our dictionary.
                if ssid in signal_data:
                    # If it exists, compare the new signal with the existing one.
                    # A higher number (closer to zero) means a stronger signal.
                    current_signal = signal_data[ssid]
                    if last_signal > current_signal:
                        signal_data[ssid] = last_signal
                else:
                    # If the SSID is new, add it to the dictionary.
                    signal_data[ssid] = last_signal
            last_signal = None
    return signal_data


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

def create_capture_dir():
    """
    Create a capture directory structure, returns the directory path of current capture location.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    #create base capture directory
    base_capture_dir = os.path.join(script_dir, "captures")
    if not os.path.exists(base_capture_dir):
        os.makedirs(base_capture_dir)
        print(f"Created base directory: {base_capture_dir}")

    #create directory for current capture
    today_date = datetime.date.today().strftime("%Y-%m-%d")
    suffix = 0
    new_dir = os.path.join(base_capture_dir, f"{today_date}-{suffix}")
    while(os.path.exists(new_dir)):
        suffix = suffix + 1
        new_dir = os.path.join(base_capture_dir, f"{today_date}-{suffix}")
    os.makedirs(new_dir)
    return new_dir

