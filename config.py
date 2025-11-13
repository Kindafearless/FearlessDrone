"""
FearlessDrone Configuration
Adjust these settings for your specific hardware setup
"""

# MSP Configuration
MSP_PORT = '/dev/ttyUSB0'  # Serial port for flight controller
                            # Linux: /dev/ttyUSB0, /dev/ttyACM0
                            # Windows: COM3, COM4, etc.
                            # Mac: /dev/tty.usbserial-*

MSP_BAUDRATE = 115200       # Standard Betaflight baudrate

# Web Server Configuration
WEB_HOST = '0.0.0.0'        # Listen on all interfaces
WEB_PORT = 5000             # Web interface port

# Flight Controller Settings
FC_VARIANT = 'Betaflight'   # Flight controller firmware
FC_MIN_ARM_THROTTLE = 1000  # Minimum throttle for arming
FC_MAX_THROTTLE = 2000      # Maximum throttle value

# RC Channel Mapping (Standard AETR - Aileron, Elevator, Throttle, Rudder)
CHANNEL_ROLL = 0     # Channel 1: Aileron (Roll)
CHANNEL_PITCH = 1    # Channel 2: Elevator (Pitch)
CHANNEL_THROTTLE = 2 # Channel 3: Throttle
CHANNEL_YAW = 3      # Channel 4: Rudder (Yaw)
CHANNEL_AUX1 = 4     # Channel 5: ARM switch
CHANNEL_AUX2 = 5     # Channel 6: Flight mode
CHANNEL_AUX3 = 6     # Channel 7: Additional functions
CHANNEL_AUX4 = 7     # Channel 8: Additional functions

# Autonomous Flight Settings
ALTITUDE_HOLD_PID = {
    'kp': 2.0,
    'ki': 0.5,
    'kd': 1.0,
    'output_limit': 500.0
}

POSITION_HOLD_PID = {
    'kp': 1.0,
    'ki': 0.1,
    'kd': 0.5,
    'output_limit': 500.0
}

# Safety Settings
BATTERY_WARNING_VOLTAGE = 3.5    # Per cell voltage warning (volts)
BATTERY_CRITICAL_VOLTAGE = 3.3   # Per cell critical voltage (volts)
BATTERY_CELL_COUNT = 4           # Number of LiPo cells (3S, 4S, 6S)

MAX_FLIGHT_TIME = 600            # Maximum flight time in seconds
FAILSAFE_RTL_ALTITUDE = 10.0     # RTL altitude in meters

# Telemetry Settings
TELEMETRY_RATE_HZ = 10           # Telemetry update rate (Hz)
CONTROL_RATE_HZ = 20             # Control update rate (Hz)

# Logging
LOG_LEVEL = 'INFO'               # DEBUG, INFO, WARNING, ERROR
LOG_TO_FILE = True               # Enable file logging
LOG_FILE = 'logs/fearless_drone.log'

# Development/Debug
DEBUG_MODE = False               # Enable debug features
SIMULATE_DRONE = False           # Simulate drone without hardware (testing)
