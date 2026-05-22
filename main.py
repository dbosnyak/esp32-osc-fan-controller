# main.py -- Core controller for ESP32 OSC Fan Controller
import socket
import time
import math
from machine import Pin, PWM
from osc import parse_osc

# ==========================================
# GPIO Pin Configuration (HW-310 / L293D)
# ==========================================
# Each fan requires 3 pins: 
#   - PWM Pin (connected to L293D Enable pin) for speed control
#   - IN1 & IN2 Pins (connected to L293D Input pins) for direction control
# Adjust these GPIO numbers to match your physical ESP32 wiring:
FAN_PINS = {
    "fan1": {"pwm": 25, "in1": 35, "in2": 34},
    "fan2": {"pwm": 26, "in1": 33, "in2": 32},
    "fan3": {"pwm": 2, "in1": 5, "in2": 18},
    "fan4": {"pwm": 4, "in1": 19, "in2": 21}
}

# ==========================================
# Network and OSC Configuration
# ==========================================
OSC_PORT = 8000  # Port to listen for incoming OSC packets

# ==========================================
# Global State Variables
# ==========================================
fan_active = False   # Controlled by /fan/on and /fan/off
current_mode = 1     # Controlled by /mode/1, /mode/2, /mode/3
start_time = time.ticks_ms()

# ==========================================
# Fan Driver Class
# ==========================================
class Fan:
    def __init__(self, name, pwm_pin, in1_pin, in2_pin):
        self.name = name
        
        # Configure Direction Pins
        self.in1 = Pin(in1_pin, Pin.OUT)
        self.in2 = Pin(in2_pin, Pin.OUT)
        
        # Configure PWM Speed Pin (1kHz)
        # In ESP32 MicroPython, PWM duty is 10-bit (0 - 1023)
        self.pwm = PWM(Pin(pwm_pin), freq=1000, duty=0)
        
        self.stop()
        print("[FAN INFO] Initialized {} (PWM: {}, IN1: {}, IN2: {})".format(
            name, pwm_pin, in1_pin, in2_pin
        ))

    def set_output(self, speed, direction):
        """
        Sets speed and direction.
        speed: float from 0.0 to 1.0
        direction: int (1 for forward, -1 for reverse, 0 for stop)
        """
        # Clamp speed between 0.0 and 1.0
        speed = max(0.0, min(1.0, speed))
        
        if direction == 0 or speed == 0.0:
            self.stop()
            return
            
        # 1. Set Direction Pins
        if direction == 1:
            self.in1.value(1)
            self.in2.value(0)
        elif direction == -1:
            self.in1.value(0)
            self.in2.value(1)
            
        # 2. Set PWM Duty Cycle (0 to 1023)
        duty_cycle = int(speed * 1023)
        self.pwm.duty(duty_cycle)

    def stop(self):
        self.pwm.duty(0)
        self.in1.value(0)
        self.in2.value(0)

# ==========================================
# Fan Behavior Stub (Customize your logic here!)
# ==========================================
def calculate_fan_outputs(elapsed_time, active, mode):
    """
    Computes the target speed and direction for each fan once per second.
    
    Parameters:
        elapsed_time (float): Seconds since the script started.
        active (bool): Whether the fans are enabled (/fan/on vs /fan/off).
        mode (int): The current operating mode (1, 2, or 3).
        
    Returns:
        list of tuples: [(speed1, dir1), (speed2, dir2), (speed3, dir3)]
                        where speed is 0.0-1.0, and dir is 1 (fwd), -1 (rev), or 0 (stop).
    """
    # If the system is not active, all fans must be off
    if not active:
        return [(0.0, 0), (0.0, 0), (0.0, 0)]
        
    # Example behaviors for each mode (fully customizable!)
    if mode == 1:
        # --- Mode 1: Steady Breeze ---
        # Constant speeds, all spinning forward at different rates
        return [
            (0.5, 1),   # Fan 1: 50% Speed, Forward
            (0.65, 1),  # Fan 2: 65% Speed, Forward
            (0.8, 1)    # Fan 3: 80% Speed, Forward
        ]
        
    elif mode == 2:
        # --- Mode 2: Natural Pulsing Breeze ---
        # Speed fluctuates smoothly using a sine wave to simulate natural wind
        # Pulse cycle is ~12 seconds
        wave = (math.sin(elapsed_time * 2 * math.pi / 12) + 1) / 2  # Range: 0.0 to 1.0
        
        # Scale speeds so they pulse but don't stop completely
        speed1 = 0.3 + (wave * 0.5)  # 30% to 80%
        speed2 = 0.4 + ((1 - wave) * 0.4)  # 40% to 80% (out of phase)
        speed3 = 0.5 + (wave * 0.4)  # 50% to 90%
        
        return [
            (speed1, 1),
            (speed2, 1),
            (speed3, 1)
        ]
        
    elif mode == 3:
        # --- Mode 3: Sequential Chasing & Reversing ---
        # Fans take turns spinning and alternating direction every 3 seconds
        cycle = int(elapsed_time) % 9
        
        if cycle < 3:
            # Fan 1 active (forward), others off
            return [(0.7, 1), (0.0, 0), (0.0, 0)]
        elif cycle < 6:
            # Fan 2 active (reverse), others off
            return [(0.0, 0), (0.7, -1), (0.0, 0)]
        else:
            # Fan 3 active (forward), others off
            return [(0.0, 0), (0.0, 0), (0.7, 1)]
            
    # Default fallback
    return [(0.0, 0), (0.0, 0), (0.0, 0)]

# ==========================================
# OSC Packet Handler
# ==========================================
def handle_osc_message(address, args):
    global fan_active, current_mode
    print("[OSC RX] Address: {} | Args: {}".format(address, args))
    
    if address == "/fan/on":
        fan_active = True
        print("[STATE] Fans ENABLED")
        
    elif address == "/fan/off":
        fan_active = False
        print("[STATE] Fans DISABLED")
        
    elif address == "/mode/1":
        current_mode = 1
        print("[STATE] Mode set to 1")
        
    elif address == "/mode/2":
        current_mode = 2
        print("[STATE] Mode set to 2")
        
    elif address == "/mode/3":
        current_mode = 3
        print("[STATE] Mode set to 3")

# ==========================================
# Main Execution Loop
# ==========================================
def main():
    print("\n--- Starting Main Control Loop ---")
    
    # Initialize Fan Objects
    fans = [
        Fan("Fan 1", FAN_PINS["fan1"]["pwm"], FAN_PINS["fan1"]["in1"], FAN_PINS["fan1"]["in2"]),
        Fan("Fan 2", FAN_PINS["fan2"]["pwm"], FAN_PINS["fan2"]["in1"], FAN_PINS["fan2"]["in2"]),
        Fan("Fan 3", FAN_PINS["fan3"]["pwm"], FAN_PINS["fan3"]["in1"], FAN_PINS["fan3"]["in2"])
    ]
    
    # Initialize UDP Socket for OSC
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('0.0.0.0', OSC_PORT))
    sock.setblocking(False)  # Non-blocking socket so we can run our timer loop
    
    print("[SOCKET] Listening for OSC on port {} (UDP)...".format(OSC_PORT))
    
    last_update_time = time.ticks_ms()
    
    while True:
        current_ticks = time.ticks_ms()
        
        # 1. Check for incoming UDP / OSC messages
        try:
            data, addr = sock.recvfrom(512)
            address, args = parse_osc(data)
            if address:
                handle_osc_message(address, args)
        except OSError:
            # Raised by non-blocking socket when no data is available
            pass
            
        # 2. Update fan outputs precisely once per second
        if time.ticks_diff(current_ticks, last_update_time) >= 1000:
            elapsed_sec = time.ticks_diff(current_ticks, start_time) / 1000.0
            last_update_time = current_ticks
            
            # Print current state status in console
            status_str = "Active" if fan_active else "Inactive"
            print("[TIMER] Uptime: {:.1f}s | Status: {} | Mode: {}".format(
                elapsed_sec, status_str, current_mode
            ))
            
            # Calculate target outputs
            outputs = calculate_fan_outputs(elapsed_sec, fan_active, current_mode)
            
            # Apply target speed/direction to each fan
            for i, fan in enumerate(fans):
                speed, direction = outputs[i]
                fan.set_output(speed, direction)
                if fan_active:
                    dir_str = "FWD" if direction == 1 else ("REV" if direction == -1 else "STOP")
                    print("  -> {}: Speed: {:.0f}% | Dir: {}".format(fan.name, speed * 100, dir_str))

        # Yield execution to allow background tasks to run in MicroPython
        time.sleep_ms(10)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[INFO] Script stopped by user. Turning off all fans.")
        # Try to cleanly shut off PWM pins
        for f_cfg in FAN_PINS.values():
            try:
                PWM(Pin(f_cfg["pwm"])).duty(0)
                Pin(f_cfg["in1"], Pin.OUT).value(0)
                Pin(f_cfg["in2"], Pin.OUT).value(0)
            except Exception:
                pass
