# boot.py -- run on boot-up
import network
import time
import gc

# ==========================================
# Wi-Fi Configuration
# ==========================================
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ==========================================
# Access Point (AP) Fallback Configuration
# ==========================================
# If the ESP32 cannot connect to your home Wi-Fi, it will start its own.
# You can connect your Android phone directly to this AP.
AP_SSID = "ESP32-Fan-Controller"
AP_PASSWORD = ""  # Leave empty for an open network, or set to at least 8 characters

def connect_wifi():
    print("\n--- Network Initialization ---")
    
    # 1. Try to connect to Local Wi-Fi (Station Mode)
    sta_if = network.WLAN(network.STA_IF)
    sta_if.active(True)
    
    if WIFI_SSID and WIFI_SSID != "YOUR_WIFI_SSID":
        print("Connecting to Wi-Fi network: '{}'...".format(WIFI_SSID))
        sta_if.connect(WIFI_SSID, WIFI_PASSWORD)
        
        # Wait up to 10 seconds (20 * 0.5s) for connection
        for _ in range(20):
            if sta_if.isconnected():
                print("\n[SUCCESS] Connected to local Wi-Fi network!")
                print("IP Configuration (IP, Mask, Gateway, DNS):")
                print("  ", sta_if.ifconfig())
                return True
            time.sleep(0.5)
            print(".", end="")
        print("\n[TIMEOUT] Wi-Fi connection timed out.")
    else:
        print("[INFO] No Wi-Fi credentials configured.")
        
    # Disable STA if not connected to save resources
    sta_if.active(False)
        
    # 2. Fallback to Access Point (AP Mode)
    print("\nStarting Access Point (AP)...")
    ap_if = network.WLAN(network.AP_IF)
    ap_if.active(True)
    
    # In MicroPython ESP32:
    # 0 = open, 2 = WPA, 3 = WPA2, 4 = WPA/WPA2
    auth_mode = 0  # Default to OPEN
    ap_pass = ""
    
    if AP_PASSWORD and len(AP_PASSWORD) >= 8:
        ap_pass = AP_PASSWORD
        auth_mode = 3  # WPA2
        print("AP Password set. Security: WPA2")
    else:
        print("AP Password too short or empty. Security: Open Network")
        
    try:
        ap_if.config(essid=AP_SSID, password=ap_pass, authmode=auth_mode)
    except Exception as e:
        print("[ERROR] Failed to configure AP: ", e)
        # Fallback to absolute defaults
        ap_if.config(essid=AP_SSID)
    
    # Allow time for AP interface to activate fully
    time.sleep(1)
    print("[SUCCESS] Access Point is active!")
    print("  SSID:        ", AP_SSID)
    print("  ESP32 IP:    ", ap_if.ifconfig()[0])
    return False

# Run Wi-Fi configuration
connect_wifi()

# Collect garbage to ensure optimal memory starting conditions
gc.collect()
