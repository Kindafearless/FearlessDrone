"""
MSP (MultiWii Serial Protocol) Implementation
Communicates with Betaflight flight controller via UART/Serial
Based on flight-controller-technical-specs.md Section: MSP Protocol
"""

import struct
import serial
import time
from enum import IntEnum
from typing import Optional, Dict, Any, List


class MSPCommand(IntEnum):
    """MSP Command Codes"""
    # Status and Info
    MSP_API_VERSION = 1
    MSP_FC_VARIANT = 2
    MSP_FC_VERSION = 3
    MSP_BOARD_INFO = 4
    MSP_BUILD_INFO = 5

    # Real-time Data
    MSP_STATUS = 101
    MSP_RAW_IMU = 102
    MSP_SERVO = 103
    MSP_MOTOR = 104
    MSP_RC = 105
    MSP_RAW_GPS = 106
    MSP_COMP_GPS = 107
    MSP_ATTITUDE = 108
    MSP_ALTITUDE = 109
    MSP_ANALOG = 110
    MSP_RC_TUNING = 111
    MSP_PID = 112

    # Configuration
    MSP_SET_RAW_RC = 200
    MSP_SET_RAW_GPS = 201
    MSP_SET_PID = 202
    MSP_SET_RC_TUNING = 204
    MSP_ACC_CALIBRATION = 205
    MSP_MAG_CALIBRATION = 206
    MSP_SET_MOTOR = 214
    MSP_SET_HEAD = 211

    # Advanced
    MSP_BOXNAMES = 116
    MSP_BOXIDS = 119
    MSP_SET_4WAY_IF = 245


class MSPMessage:
    """Represents an MSP message"""

    def __init__(self, command: int, payload: bytes = b''):
        self.command = command
        self.payload = payload
        self.size = len(payload)

    def encode(self) -> bytes:
        """Encode MSP message to bytes for transmission"""
        # MSP v1 format: $M< size command payload crc
        header = b'$M<'
        size = self.size
        command = self.command

        # Calculate CRC (XOR of size, command, and payload bytes)
        crc = size ^ command
        for byte in self.payload:
            crc ^= byte

        return header + bytes([size, command]) + self.payload + bytes([crc])

    @staticmethod
    def decode(data: bytes) -> Optional['MSPMessage']:
        """Decode MSP message from bytes"""
        if len(data) < 6:  # Minimum message size
            return None

        # Check header
        if data[0:3] != b'$M>' and data[0:3] != b'$M<':
            return None

        size = data[3]
        command = data[4]

        if len(data) < 6 + size:
            return None

        payload = data[5:5+size]
        crc_received = data[5+size]

        # Verify CRC
        crc_calculated = size ^ command
        for byte in payload:
            crc_calculated ^= byte

        if crc_calculated != crc_received:
            return None

        return MSPMessage(command, payload)


class MSPClient:
    """MSP Client for communicating with Betaflight flight controller"""

    def __init__(self, port: str = '/dev/ttyUSB0', baudrate: int = 115200):
        """
        Initialize MSP client

        Args:
            port: Serial port (e.g., '/dev/ttyUSB0' for Linux, 'COM3' for Windows)
            baudrate: Serial baudrate (115200 standard for Betaflight)
        """
        self.port = port
        self.baudrate = baudrate
        self.serial: Optional[serial.Serial] = None
        self.connected = False

    def connect(self) -> bool:
        """Connect to flight controller"""
        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1.0,
                write_timeout=1.0
            )
            self.connected = True
            print(f"Connected to flight controller on {self.port}")
            return True
        except serial.SerialException as e:
            print(f"Failed to connect to {self.port}: {e}")
            self.connected = False
            return False

    def disconnect(self):
        """Disconnect from flight controller"""
        if self.serial and self.serial.is_open:
            self.serial.close()
        self.connected = False
        print("Disconnected from flight controller")

    def send_command(self, command: int, payload: bytes = b'') -> bool:
        """Send MSP command to flight controller"""
        if not self.connected or not self.serial:
            return False

        msg = MSPMessage(command, payload)
        try:
            self.serial.write(msg.encode())
            return True
        except serial.SerialException as e:
            print(f"Error sending command: {e}")
            return False

    def read_response(self, timeout: float = 1.0) -> Optional[MSPMessage]:
        """Read MSP response from flight controller"""
        if not self.connected or not self.serial:
            return None

        start_time = time.time()
        buffer = b''

        while time.time() - start_time < timeout:
            if self.serial.in_waiting > 0:
                buffer += self.serial.read(self.serial.in_waiting)

                # Try to decode message
                if len(buffer) >= 6:
                    msg = MSPMessage.decode(buffer)
                    if msg:
                        return msg

            time.sleep(0.001)  # Small delay to prevent CPU spinning

        return None

    def request(self, command: int, payload: bytes = b'', timeout: float = 1.0) -> Optional[MSPMessage]:
        """Send command and wait for response"""
        if self.send_command(command, payload):
            return self.read_response(timeout)
        return None

    # High-level API methods

    def get_status(self) -> Optional[Dict[str, Any]]:
        """Get flight controller status"""
        response = self.request(MSPCommand.MSP_STATUS)
        if response and len(response.payload) >= 11:
            data = struct.unpack('<HHHHIBBH', response.payload[:15])
            return {
                'cycle_time': data[0],  # microseconds
                'i2c_errors': data[1],
                'sensors': data[2],     # Bitmask of active sensors
                'flight_mode_flags': data[3],  # Current flight mode
                'config_profile': data[4],
                'system_load': data[5],  # 0-100%
                'gyro_cycle_time': data[6],
                'flight_mode_count': data[7],
                'arming_disable_flags': data[8] if len(data) > 8 else 0
            }
        return None

    def get_attitude(self) -> Optional[Dict[str, float]]:
        """Get current attitude (roll, pitch, yaw)"""
        response = self.request(MSPCommand.MSP_ATTITUDE)
        if response and len(response.payload) >= 6:
            roll, pitch, yaw = struct.unpack('<hhh', response.payload[:6])
            return {
                'roll': roll / 10.0,   # degrees
                'pitch': pitch / 10.0,  # degrees
                'yaw': yaw             # degrees
            }
        return None

    def get_raw_imu(self) -> Optional[Dict[str, Any]]:
        """Get raw IMU data (gyro, accelerometer)"""
        response = self.request(MSPCommand.MSP_RAW_IMU)
        if response and len(response.payload) >= 18:
            data = struct.unpack('<hhhhhhhhh', response.payload[:18])
            return {
                'accel': {'x': data[0], 'y': data[1], 'z': data[2]},  # Raw accelerometer
                'gyro': {'x': data[3], 'y': data[4], 'z': data[5]},   # Raw gyro (deg/s)
                'mag': {'x': data[6], 'y': data[7], 'z': data[8]}     # Raw magnetometer
            }
        return None

    def get_rc_channels(self) -> Optional[List[int]]:
        """Get RC channel values"""
        response = self.request(MSPCommand.MSP_RC)
        if response:
            num_channels = len(response.payload) // 2
            channels = struct.unpack(f'<{num_channels}H', response.payload)
            return list(channels)
        return None

    def get_analog(self) -> Optional[Dict[str, Any]]:
        """Get battery voltage and current"""
        response = self.request(MSPCommand.MSP_ANALOG)
        if response and len(response.payload) >= 7:
            vbat, mah_drawn, rssi, amperage = struct.unpack('<BHHH', response.payload[:7])
            return {
                'voltage': vbat / 10.0,      # volts
                'mah_drawn': mah_drawn,      # mAh
                'rssi': rssi,                # 0-1023
                'amperage': amperage / 100.0  # amps
            }
        return None

    def get_motor_values(self) -> Optional[List[int]]:
        """Get current motor output values"""
        response = self.request(MSPCommand.MSP_MOTOR)
        if response:
            num_motors = len(response.payload) // 2
            motors = struct.unpack(f'<{num_motors}H', response.payload)
            return list(motors)
        return None

    def set_rc_channels(self, channels: List[int]) -> bool:
        """
        Set RC channel values for manual control

        Args:
            channels: List of 8 or 16 channel values (1000-2000 typically)
        """
        # Ensure we have at least 8 channels
        while len(channels) < 8:
            channels.append(1500)  # Center position

        payload = struct.pack(f'<{len(channels)}H', *channels)
        return self.send_command(MSPCommand.MSP_SET_RAW_RC, payload)

    def arm(self) -> bool:
        """Arm the drone (enable motors)"""
        # Set channel 5 (AUX1) high to arm (assuming default Betaflight config)
        channels = [1500, 1500, 1000, 1500, 2000, 1500, 1500, 1500]
        return self.set_rc_channels(channels)

    def disarm(self) -> bool:
        """Disarm the drone (disable motors)"""
        # Set channel 5 (AUX1) low to disarm
        channels = [1500, 1500, 1000, 1500, 1000, 1500, 1500, 1500]
        return self.set_rc_channels(channels)

    def get_altitude(self) -> Optional[Dict[str, float]]:
        """Get altitude data"""
        response = self.request(MSPCommand.MSP_ALTITUDE)
        if response and len(response.payload) >= 6:
            altitude, vario = struct.unpack('<ih', response.payload[:6])
            return {
                'altitude': altitude / 100.0,  # meters
                'vario': vario / 100.0         # m/s (vertical speed)
            }
        return None


if __name__ == '__main__':
    # Test/example usage
    msp = MSPClient('/dev/ttyUSB0', 115200)

    if msp.connect():
        # Get status
        status = msp.get_status()
        print(f"Status: {status}")

        # Get attitude
        attitude = msp.get_attitude()
        print(f"Attitude: {attitude}")

        # Get battery
        analog = msp.get_analog()
        print(f"Battery: {analog}")

        msp.disconnect()
