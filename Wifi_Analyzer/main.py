from utils import *
import time

#config
#interfaceName = "wlx00c0cab68e70"
#vinterfaceName = interfaceName + "mon"

def main():
    check_root_privileges()

    run_command(["sudo", "./reset.sh"])

    interfaceName = choose_interface()

    #if interface is busy etc, run airmon-ng check kill..
    run_command(["sudo", "airmon-ng", "check", "kill"], check_error=False)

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

    setup_monitor_mode(interfaceName)

    #  capture_dir = create_capture_dir()

    #capture beacon frames using airodump-ng
    #  path = os.path.join(capture_dir, f"wifi_beacon_frames")
    #  run_command(["sudo", "timeout", "30", "airodump-ng", "--write", path, "--beacons", "wlan0mon"])
    run_command(["sudo", "airodump-ng", "--beacons", "wlan0mon"])



    run_command(["sudo", "./reset.sh"])

main()
