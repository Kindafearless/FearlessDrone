"""
Autonomous Flight Controller
Implements basic autonomous flight modes:
- Position Hold
- Altitude Hold
- Return to Launch (RTL)
- Waypoint Navigation
"""

import time
import math
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass
from enum import Enum

from ..msp.protocol import MSPClient


class FlightMode(Enum):
    """Autonomous flight modes"""
    MANUAL = "manual"
    ALTITUDE_HOLD = "altitude_hold"
    POSITION_HOLD = "position_hold"
    RETURN_TO_LAUNCH = "rtl"
    WAYPOINT = "waypoint"
    LAND = "land"


@dataclass
class Position:
    """3D Position"""
    latitude: float = 0.0
    longitude: float = 0.0
    altitude: float = 0.0  # meters


@dataclass
class Waypoint:
    """Navigation waypoint"""
    position: Position
    hold_time: float = 0.0  # seconds to hold at waypoint
    reached: bool = False


class PIDController:
    """Simple PID controller for autonomous flight"""

    def __init__(self, kp: float, ki: float, kd: float, output_limit: float = 500.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.output_limit = output_limit

        self.integral = 0.0
        self.previous_error = 0.0
        self.previous_time = time.time()

    def update(self, setpoint: float, measurement: float) -> float:
        """Update PID controller and return output"""
        current_time = time.time()
        dt = current_time - self.previous_time

        if dt <= 0:
            dt = 0.01  # Prevent division by zero

        # Calculate error
        error = setpoint - measurement

        # Proportional term
        p_term = self.kp * error

        # Integral term with anti-windup
        self.integral += error * dt
        self.integral = max(-self.output_limit, min(self.output_limit, self.integral))
        i_term = self.ki * self.integral

        # Derivative term
        derivative = (error - self.previous_error) / dt
        d_term = self.kd * derivative

        # Calculate output
        output = p_term + i_term + d_term
        output = max(-self.output_limit, min(self.output_limit, output))

        # Save state
        self.previous_error = error
        self.previous_time = current_time

        return output

    def reset(self):
        """Reset controller state"""
        self.integral = 0.0
        self.previous_error = 0.0
        self.previous_time = time.time()


class AutonomousController:
    """Autonomous flight controller"""

    def __init__(self, msp_client: MSPClient):
        """Initialize autonomous controller"""
        self.msp = msp_client
        self.mode = FlightMode.MANUAL

        # Position tracking
        self.current_position = Position()
        self.launch_position = Position()
        self.target_position = Position()

        # Waypoint navigation
        self.waypoints: List[Waypoint] = []
        self.current_waypoint_index = 0

        # PID controllers for position/altitude hold
        # Note: These are outer loop controllers that output desired rates
        # The inner loop (rate control) is handled by Betaflight
        self.altitude_pid = PIDController(kp=2.0, ki=0.5, kd=1.0, output_limit=500)
        self.position_x_pid = PIDController(kp=1.0, ki=0.1, kd=0.5, output_limit=500)
        self.position_y_pid = PIDController(kp=1.0, ki=0.1, kd=0.5, output_limit=500)

        # Target altitude for altitude hold (meters)
        self.target_altitude = 0.0

        # Update loop
        self.running = False
        self.update_rate = 20  # Hz

    def set_launch_position(self, position: Optional[Position] = None):
        """Set launch position for RTL"""
        if position:
            self.launch_position = position
        else:
            # Use current position as launch position
            self.launch_position = Position(
                latitude=self.current_position.latitude,
                longitude=self.current_position.longitude,
                altitude=0.0  # Ground level
            )
        print(f"Launch position set: {self.launch_position}")

    def update_current_position(self):
        """Update current position from sensors"""
        # Get altitude from barometer
        altitude_data = self.msp.get_altitude()
        if altitude_data:
            self.current_position.altitude = altitude_data['altitude']

        # Note: GPS integration would go here
        # For now, GPS position tracking is not implemented
        # You would need to add GPS module and MSP GPS commands

    def enable_altitude_hold(self, target_altitude: Optional[float] = None):
        """Enable altitude hold mode"""
        if target_altitude is not None:
            self.target_altitude = target_altitude
        else:
            # Hold current altitude
            self.update_current_position()
            self.target_altitude = self.current_position.altitude

        self.altitude_pid.reset()
        self.mode = FlightMode.ALTITUDE_HOLD
        print(f"Altitude hold enabled at {self.target_altitude}m")

    def enable_position_hold(self):
        """Enable position hold mode (requires GPS)"""
        self.update_current_position()
        self.target_position = Position(
            latitude=self.current_position.latitude,
            longitude=self.current_position.longitude,
            altitude=self.current_position.altitude
        )

        self.altitude_pid.reset()
        self.position_x_pid.reset()
        self.position_y_pid.reset()

        self.mode = FlightMode.POSITION_HOLD
        print(f"Position hold enabled at {self.target_position}")

    def enable_rtl(self):
        """Enable Return to Launch mode"""
        if self.launch_position.latitude == 0 and self.launch_position.longitude == 0:
            print("Warning: Launch position not set, using current position")
            self.set_launch_position()

        self.target_position = Position(
            latitude=self.launch_position.latitude,
            longitude=self.launch_position.longitude,
            altitude=10.0  # RTL at 10m altitude
        )

        self.altitude_pid.reset()
        self.position_x_pid.reset()
        self.position_y_pid.reset()

        self.mode = FlightMode.RETURN_TO_LAUNCH
        print("RTL mode enabled")

    def add_waypoint(self, waypoint: Waypoint):
        """Add waypoint to mission"""
        self.waypoints.append(waypoint)
        print(f"Waypoint added: {waypoint}")

    def start_waypoint_mission(self):
        """Start waypoint navigation"""
        if not self.waypoints:
            print("No waypoints defined")
            return False

        self.current_waypoint_index = 0
        self.mode = FlightMode.WAYPOINT
        print(f"Starting waypoint mission with {len(self.waypoints)} waypoints")
        return True

    def calculate_distance(self, pos1: Position, pos2: Position) -> float:
        """
        Calculate horizontal distance between two positions in meters
        Uses Haversine formula for lat/lon
        """
        # Earth radius in meters
        R = 6371000

        lat1 = math.radians(pos1.latitude)
        lat2 = math.radians(pos2.latitude)
        dlat = math.radians(pos2.latitude - pos1.latitude)
        dlon = math.radians(pos2.longitude - pos1.longitude)

        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

        return R * c

    def calculate_bearing(self, pos1: Position, pos2: Position) -> float:
        """Calculate bearing from pos1 to pos2 in degrees (0-360)"""
        lat1 = math.radians(pos1.latitude)
        lat2 = math.radians(pos2.latitude)
        dlon = math.radians(pos2.longitude - pos1.longitude)

        y = math.sin(dlon) * math.cos(lat2)
        x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)

        bearing = math.atan2(y, x)
        bearing = math.degrees(bearing)
        bearing = (bearing + 360) % 360

        return bearing

    def update(self) -> Tuple[int, int, int, int]:
        """
        Update autonomous controller
        Returns: (roll, pitch, yaw, throttle) RC values (1000-2000)
        """
        # Update current position
        self.update_current_position()

        # Default outputs (centered)
        roll = 1500
        pitch = 1500
        yaw = 1500
        throttle = 1500

        if self.mode == FlightMode.MANUAL:
            # Manual mode - no autonomous control
            return roll, pitch, yaw, throttle

        elif self.mode == FlightMode.ALTITUDE_HOLD:
            # Altitude hold - control throttle to maintain altitude
            throttle_correction = self.altitude_pid.update(
                self.target_altitude,
                self.current_position.altitude
            )
            throttle = int(1500 + throttle_correction)
            throttle = max(1000, min(2000, throttle))

        elif self.mode == FlightMode.POSITION_HOLD:
            # Position hold - control roll/pitch to maintain position
            # Note: This requires GPS and proper position estimation

            # Altitude control
            throttle_correction = self.altitude_pid.update(
                self.target_position.altitude,
                self.current_position.altitude
            )
            throttle = int(1500 + throttle_correction)

            # Position control (placeholder - needs GPS)
            # Would calculate distance and bearing to target
            # Then convert to roll/pitch commands

            throttle = max(1000, min(2000, throttle))

        elif self.mode == FlightMode.RETURN_TO_LAUNCH:
            # RTL - navigate back to launch position
            distance = self.calculate_distance(self.current_position, self.target_position)

            if distance < 2.0:  # Within 2 meters
                # Switch to landing mode
                print("Reached launch position, initiating landing")
                self.mode = FlightMode.LAND
            else:
                # Navigate towards launch position
                bearing = self.calculate_bearing(self.current_position, self.target_position)

                # Altitude control
                throttle_correction = self.altitude_pid.update(
                    self.target_position.altitude,
                    self.current_position.altitude
                )
                throttle = int(1500 + throttle_correction)
                throttle = max(1000, min(2000, throttle))

                # Heading/position control would go here
                # Requires GPS and compass

        elif self.mode == FlightMode.LAND:
            # Landing - slowly descend
            # Reduce throttle to descend at ~0.5 m/s
            throttle = 1400  # Below hover throttle

            # Check if landed (altitude < 0.2m or low throttle with no climb)
            if self.current_position.altitude < 0.2:
                throttle = 1000  # Cut throttle
                print("Landed - disarming recommended")

        elif self.mode == FlightMode.WAYPOINT:
            # Waypoint navigation
            if self.current_waypoint_index < len(self.waypoints):
                current_wp = self.waypoints[self.current_waypoint_index]

                distance = self.calculate_distance(
                    self.current_position,
                    current_wp.position
                )

                if distance < 2.0:  # Reached waypoint
                    current_wp.reached = True
                    print(f"Reached waypoint {self.current_waypoint_index}")
                    self.current_waypoint_index += 1

                    if self.current_waypoint_index >= len(self.waypoints):
                        print("Mission complete")
                        self.mode = FlightMode.POSITION_HOLD
                else:
                    # Navigate to waypoint
                    bearing = self.calculate_bearing(self.current_position, current_wp.position)

                    # Altitude control
                    throttle_correction = self.altitude_pid.update(
                        current_wp.position.altitude,
                        self.current_position.altitude
                    )
                    throttle = int(1500 + throttle_correction)
                    throttle = max(1000, min(2000, throttle))

        return roll, pitch, yaw, throttle

    def get_status(self) -> Dict:
        """Get current autonomous controller status"""
        return {
            'mode': self.mode.value,
            'current_position': {
                'latitude': self.current_position.latitude,
                'longitude': self.current_position.longitude,
                'altitude': self.current_position.altitude
            },
            'target_position': {
                'latitude': self.target_position.latitude,
                'longitude': self.target_position.longitude,
                'altitude': self.target_position.altitude
            },
            'launch_position': {
                'latitude': self.launch_position.latitude,
                'longitude': self.launch_position.longitude,
                'altitude': self.launch_position.altitude
            },
            'waypoints': len(self.waypoints),
            'current_waypoint': self.current_waypoint_index
        }


if __name__ == '__main__':
    # Test example
    from ..msp.protocol import MSPClient

    msp = MSPClient('/dev/ttyUSB0', 115200)
    if msp.connect():
        controller = AutonomousController(msp)

        # Set launch position
        controller.set_launch_position()

        # Enable altitude hold at 5 meters
        controller.enable_altitude_hold(5.0)

        # Run control loop
        try:
            while True:
                roll, pitch, yaw, throttle = controller.update()
                print(f"Commands - R:{roll} P:{pitch} Y:{yaw} T:{throttle}")

                # Send to flight controller
                msp.set_rc_channels([roll, pitch, throttle, yaw, 1500, 1500, 1500, 1500])

                time.sleep(1.0 / controller.update_rate)

        except KeyboardInterrupt:
            print("Stopping")
            msp.disconnect()
