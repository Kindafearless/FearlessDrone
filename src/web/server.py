"""
Web Server for Drone Control
Provides REST API and WebSocket for real-time control and telemetry
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import threading
import time
import json
from typing import Dict, Any, Optional

from ..msp.protocol import MSPClient


class DroneWebServer:
    """Web server for drone control and telemetry"""

    def __init__(self, msp_port: str = '/dev/ttyUSB0', msp_baudrate: int = 115200):
        """Initialize web server"""
        self.app = Flask(__name__,
                        template_folder='../../templates',
                        static_folder='../../static')
        self.app.config['SECRET_KEY'] = 'fearless-drone-secret-2025'

        # Enable CORS for all routes
        CORS(self.app)

        # Initialize SocketIO
        self.socketio = SocketIO(self.app, cors_allowed_origins="*", async_mode='threading')

        # MSP client
        self.msp = MSPClient(msp_port, msp_baudrate)
        self.msp_connected = False

        # Flight state
        self.flight_mode = 'manual'  # manual, autonomous, hold, rtl (return to launch)
        self.is_armed = False
        self.telemetry_thread: Optional[threading.Thread] = None
        self.telemetry_running = False

        # Control inputs (RC channels)
        self.rc_channels = [1500] * 16  # Center all channels
        self.rc_channels[2] = 1000      # Throttle at minimum

        # Setup routes and socket handlers
        self._setup_routes()
        self._setup_socket_handlers()

    def _setup_routes(self):
        """Setup HTTP routes"""

        @self.app.route('/')
        def index():
            """Main control interface"""
            return render_template('index.html')

        @self.app.route('/api/connect', methods=['POST'])
        def connect():
            """Connect to flight controller"""
            if self.msp.connect():
                self.msp_connected = True
                self._start_telemetry()
                return jsonify({'success': True, 'message': 'Connected to flight controller'})
            return jsonify({'success': False, 'message': 'Failed to connect'}), 500

        @self.app.route('/api/disconnect', methods=['POST'])
        def disconnect():
            """Disconnect from flight controller"""
            self._stop_telemetry()
            self.msp.disconnect()
            self.msp_connected = False
            return jsonify({'success': True, 'message': 'Disconnected'})

        @self.app.route('/api/status', methods=['GET'])
        def get_status():
            """Get current drone status"""
            if not self.msp_connected:
                return jsonify({'error': 'Not connected'}), 400

            status = self.msp.get_status()
            attitude = self.msp.get_attitude()
            analog = self.msp.get_analog()

            return jsonify({
                'connected': self.msp_connected,
                'armed': self.is_armed,
                'flight_mode': self.flight_mode,
                'status': status,
                'attitude': attitude,
                'battery': analog
            })

        @self.app.route('/api/arm', methods=['POST'])
        def arm():
            """Arm the drone"""
            if not self.msp_connected:
                return jsonify({'error': 'Not connected'}), 400

            # Safety check
            if self.rc_channels[2] > 1100:  # Throttle not at minimum
                return jsonify({'error': 'Throttle must be at minimum to arm'}), 400

            if self.msp.arm():
                self.is_armed = True
                return jsonify({'success': True, 'message': 'Armed'})
            return jsonify({'error': 'Failed to arm'}), 500

        @self.app.route('/api/disarm', methods=['POST'])
        def disarm():
            """Disarm the drone"""
            if not self.msp_connected:
                return jsonify({'error': 'Not connected'}), 400

            if self.msp.disarm():
                self.is_armed = False
                return jsonify({'success': True, 'message': 'Disarmed'})
            return jsonify({'error': 'Failed to disarm'}), 500

        @self.app.route('/api/mode/<mode>', methods=['POST'])
        def set_mode(mode):
            """Set flight mode"""
            valid_modes = ['manual', 'autonomous', 'hold', 'rtl']
            if mode not in valid_modes:
                return jsonify({'error': f'Invalid mode. Must be one of: {valid_modes}'}), 400

            self.flight_mode = mode
            return jsonify({'success': True, 'mode': mode})

    def _setup_socket_handlers(self):
        """Setup WebSocket event handlers"""

        @self.socketio.on('connect')
        def handle_connect():
            """Client connected"""
            print('Client connected via WebSocket')
            emit('status', {
                'connected': self.msp_connected,
                'armed': self.is_armed,
                'flight_mode': self.flight_mode
            })

        @self.socketio.on('disconnect')
        def handle_disconnect():
            """Client disconnected"""
            print('Client disconnected')

        @self.socketio.on('control')
        def handle_control(data):
            """
            Handle control inputs from web interface

            Data format:
            {
                'roll': -1.0 to 1.0,
                'pitch': -1.0 to 1.0,
                'yaw': -1.0 to 1.0,
                'throttle': 0.0 to 1.0
            }
            """
            if not self.msp_connected:
                emit('error', {'message': 'Not connected to flight controller'})
                return

            if self.flight_mode != 'manual':
                emit('error', {'message': 'Must be in manual mode for direct control'})
                return

            try:
                # Convert normalized inputs (-1 to 1, or 0 to 1 for throttle) to RC values (1000-2000)
                roll = int(1500 + data.get('roll', 0) * 500)
                pitch = int(1500 + data.get('pitch', 0) * 500)
                yaw = int(1500 + data.get('yaw', 0) * 500)
                throttle = int(1000 + data.get('throttle', 0) * 1000)

                # Clamp values
                roll = max(1000, min(2000, roll))
                pitch = max(1000, min(2000, pitch))
                yaw = max(1000, min(2000, yaw))
                throttle = max(1000, min(2000, throttle))

                # Update RC channels
                self.rc_channels[0] = roll      # Channel 1: Roll
                self.rc_channels[1] = pitch     # Channel 2: Pitch
                self.rc_channels[2] = throttle  # Channel 3: Throttle
                self.rc_channels[3] = yaw       # Channel 4: Yaw

                # Send to flight controller
                self.msp.set_rc_channels(self.rc_channels)

            except Exception as e:
                emit('error', {'message': f'Control error: {str(e)}'})

        @self.socketio.on('request_telemetry')
        def handle_request_telemetry():
            """Client requests immediate telemetry update"""
            if self.msp_connected:
                telemetry = self._get_telemetry()
                emit('telemetry', telemetry)

    def _get_telemetry(self) -> Dict[str, Any]:
        """Get current telemetry data"""
        try:
            attitude = self.msp.get_attitude()
            analog = self.msp.get_analog()
            status = self.msp.get_status()
            imu = self.msp.get_raw_imu()
            altitude = self.msp.get_altitude()

            return {
                'timestamp': time.time(),
                'attitude': attitude or {},
                'battery': analog or {},
                'status': status or {},
                'imu': imu or {},
                'altitude': altitude or {},
                'flight_mode': self.flight_mode,
                'armed': self.is_armed
            }
        except Exception as e:
            print(f"Error getting telemetry: {e}")
            return {'error': str(e)}

    def _telemetry_loop(self):
        """Background thread for sending telemetry updates"""
        while self.telemetry_running:
            if self.msp_connected:
                telemetry = self._get_telemetry()
                self.socketio.emit('telemetry', telemetry)

            time.sleep(0.1)  # 10 Hz telemetry rate

    def _start_telemetry(self):
        """Start telemetry background thread"""
        if not self.telemetry_running:
            self.telemetry_running = True
            self.telemetry_thread = threading.Thread(target=self._telemetry_loop, daemon=True)
            self.telemetry_thread.start()
            print("Telemetry started")

    def _stop_telemetry(self):
        """Stop telemetry background thread"""
        if self.telemetry_running:
            self.telemetry_running = False
            if self.telemetry_thread:
                self.telemetry_thread.join(timeout=2.0)
            print("Telemetry stopped")

    def run(self, host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
        """Run the web server"""
        print(f"Starting drone web server on http://{host}:{port}")
        print(f"MSP Port: {self.msp.port}")
        print(f"Open your browser to http://localhost:{port} to control the drone")
        self.socketio.run(self.app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)


if __name__ == '__main__':
    server = DroneWebServer()
    server.run(debug=True)
