# ESP32 OSC Fan Controller using MicroPython

This project implements a complete, highly-optimized MicroPython system for an **ESP32** connected to an **HW-310 (L293D)** motor controller shield to control **3 fans** (both speed via PWM and direction) via **OSC (Open Sound Control) messages** received over Wi-Fi.

## Project Structure

*   **`boot.py`**: Configures Wi-Fi with an automatic Access Point (AP) fallback.
*   **`osc.py`**: A custom, lightweight binary OSC packet parser optimized for MicroPython.
*   **`main.py`**: The core controller loop, setting up a UDP socket, handling incoming OSC packets, managing GPIO fan drivers, and executing a customizable once-per-second behavior loop.
*   **`test_osc.py`**: A local unit test script for the OSC parser.

---

## 🔌 Hardware Wiring (HW-310 / L293D)

By default, the 3 fans are configured to the following ESP32 pins in `main.py`:

| Fan Name | PWM Pin (L293D Enable) | IN1 Pin (Direction A) | IN2 Pin (Direction B) |
| :--- | :--- | :--- | :--- |
| **Fan 1** | GPIO 12 | GPIO 14 | GPIO 27 |
| **Fan 2** | GPIO 13 | GPIO 25 | GPIO 26 |
| **Fan 3** | GPIO 15 | GPIO 32 | GPIO 33 |

> [!TIP]
> You can easily adjust these GPIO numbers in `main.py` inside the `FAN_PINS` dictionary to match your exact wiring layout!

---

## 📡 Wi-Fi Configuration

In **`boot.py`**, update the following placeholders:
```python
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
```

### 📲 Access Point (AP) Mode Fallback
If the ESP32 is unable to connect to your local Wi-Fi within 10 seconds, it automatically starts its own Wi-Fi Access Point:
*   **SSID**: `ESP32-Fan-Controller`
*   **Password**: Open network (no password by default)
*   **ESP32 IP**: `192.168.4.1`

Connect your Android phone to this Wi-Fi network to control the fans directly!

---

## 📱 OSC Commands

The ESP32 listens on **UDP Port 8000** for the following OSC messages (from apps like TouchOSC, Open Stage Control, or OSC Controller on Android):

*   `/fan/on` — Enables fan control.
*   `/fan/off` — Disables/stops all fans immediately.
*   `/mode/1` — Sets the system to Mode 1 (Steady Breeze).
*   `/mode/2` — Sets the system to Mode 2 (Natural Pulsing Breeze using sine waves).
*   `/mode/3` — Sets the system to Mode 3 (Sequential Chasing & Reversing patterns).

---

## ⚙️ Customizing Fan Behaviors

The core fan speeds and directions are calculated once per second in the `calculate_fan_outputs` function inside `main.py`. 

```python
def calculate_fan_outputs(elapsed_time, active, mode):
    # Returns a list of (speed, direction) for the 3 fans
    # speed: 0.0 to 1.0
    # direction: 1 (forward), -1 (reverse), 0 (stop)
```

You can customize this function to implement any desired patterns, temperature-based math, or sequencing logic!

---

## 🚀 How to Flash & Run in Viper IDE

1. Open **Viper IDE**.
2. Connect your ESP32 board to your computer and select the correct port.
3. Open or upload `osc.py`, `boot.py`, and `main.py` onto your ESP32 board.
4. Update the Wi-Fi credentials in `boot.py`.
5. Run `main.py` to start the controller loop!
