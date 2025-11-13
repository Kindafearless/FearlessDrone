/**
 * FearlessDrone Web Control Interface
 * Handles UI interactions and WebSocket communication
 */

class DroneController {
    constructor() {
        this.socket = null;
        this.connected = false;
        this.armed = false;
        this.flightMode = 'manual';

        // Control values
        this.controls = {
            roll: 0,      // -1.0 to 1.0
            pitch: 0,     // -1.0 to 1.0
            yaw: 0,       // -1.0 to 1.0
            throttle: 0   // 0.0 to 1.0
        };

        // Telemetry data
        this.telemetry = {
            attitude: { roll: 0, pitch: 0, yaw: 0 },
            battery: { voltage: 0, current: 0, mah_drawn: 0 },
            altitude: { altitude: 0, vario: 0 },
            status: { system_load: 0, cycle_time: 0 }
        };

        // Keyboard control
        this.keyboardEnabled = false;
        this.pressedKeys = new Set();

        this.init();
    }

    init() {
        this.setupWebSocket();
        this.setupEventListeners();
        this.setupKeyboardControls();
        this.log('System initialized', 'info');
    }

    setupWebSocket() {
        this.socket = io();

        this.socket.on('connect', () => {
            this.log('WebSocket connected', 'info');
        });

        this.socket.on('disconnect', () => {
            this.log('WebSocket disconnected', 'warning');
        });

        this.socket.on('status', (data) => {
            this.updateConnectionStatus(data);
        });

        this.socket.on('telemetry', (data) => {
            this.updateTelemetry(data);
        });

        this.socket.on('error', (data) => {
            this.log(data.message, 'error');
        });
    }

    setupEventListeners() {
        // Connection buttons
        document.getElementById('btn-connect').addEventListener('click', () => this.connect());
        document.getElementById('btn-disconnect').addEventListener('click', () => this.disconnect());

        // Arming buttons
        document.getElementById('btn-arm').addEventListener('click', () => this.arm());
        document.getElementById('btn-disarm').addEventListener('click', () => this.disarm());

        // Flight mode selector
        document.getElementById('flight-mode').addEventListener('change', (e) => {
            this.setFlightMode(e.target.value);
        });

        // Control sliders
        const updateControl = (id, key, normalize = true) => {
            const slider = document.getElementById(id);
            const display = document.getElementById(`${id}-value`);

            slider.addEventListener('input', (e) => {
                let value = parseFloat(e.target.value);

                if (normalize) {
                    // Normalize to -1.0 to 1.0 or 0.0 to 1.0
                    if (id === 'throttle') {
                        this.controls[key] = value / 100.0;
                        display.textContent = `${value}%`;
                    } else {
                        this.controls[key] = value / 100.0;
                        display.textContent = value;
                    }
                }

                this.sendControlUpdate();
            });
        };

        updateControl('throttle', 'throttle');
        updateControl('roll', 'roll');
        updateControl('pitch', 'pitch');
        updateControl('yaw', 'yaw');

        // Center controls button
        document.getElementById('btn-center').addEventListener('click', () => this.centerControls());

        // Mission controls
        document.getElementById('btn-set-launch').addEventListener('click', () => this.setLaunchPosition());
        document.getElementById('btn-rtl').addEventListener('click', () => this.returnToLaunch());
        document.getElementById('btn-land').addEventListener('click', () => this.emergencyLand());

        // Log controls
        document.getElementById('btn-clear-log').addEventListener('click', () => this.clearLog());
    }

    setupKeyboardControls() {
        document.addEventListener('keydown', (e) => {
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') {
                return; // Don't capture if typing in input field
            }

            this.pressedKeys.add(e.key.toLowerCase());
            this.updateControlsFromKeyboard();
            e.preventDefault();
        });

        document.addEventListener('keyup', (e) => {
            this.pressedKeys.delete(e.key.toLowerCase());
            this.updateControlsFromKeyboard();
            e.preventDefault();
        });

        // Update keyboard controls at 20Hz
        setInterval(() => {
            if (this.pressedKeys.size > 0) {
                this.updateControlsFromKeyboard();
            }
        }, 50);
    }

    updateControlsFromKeyboard() {
        if (!this.connected || this.flightMode !== 'manual') {
            return;
        }

        const speed = 0.05; // Increment per frame

        // Roll: A/D
        if (this.pressedKeys.has('a')) {
            this.controls.roll = Math.max(-1, this.controls.roll - speed);
        } else if (this.pressedKeys.has('d')) {
            this.controls.roll = Math.min(1, this.controls.roll + speed);
        } else {
            // Return to center
            this.controls.roll *= 0.9;
            if (Math.abs(this.controls.roll) < 0.01) this.controls.roll = 0;
        }

        // Pitch: W/S
        if (this.pressedKeys.has('w')) {
            this.controls.pitch = Math.min(1, this.controls.pitch + speed);
        } else if (this.pressedKeys.has('s')) {
            this.controls.pitch = Math.max(-1, this.controls.pitch - speed);
        } else {
            this.controls.pitch *= 0.9;
            if (Math.abs(this.controls.pitch) < 0.01) this.controls.pitch = 0;
        }

        // Yaw: Q/E
        if (this.pressedKeys.has('q')) {
            this.controls.yaw = Math.max(-1, this.controls.yaw - speed);
        } else if (this.pressedKeys.has('e')) {
            this.controls.yaw = Math.min(1, this.controls.yaw + speed);
        } else {
            this.controls.yaw *= 0.9;
            if (Math.abs(this.controls.yaw) < 0.01) this.controls.yaw = 0;
        }

        // Throttle: Arrow Up/Down
        if (this.pressedKeys.has('arrowup')) {
            this.controls.throttle = Math.min(1, this.controls.throttle + speed);
        } else if (this.pressedKeys.has('arrowdown')) {
            this.controls.throttle = Math.max(0, this.controls.throttle - speed);
        }

        // Space: Center all
        if (this.pressedKeys.has(' ')) {
            this.centerControls();
        }

        // Update UI
        this.updateControlSliders();
        this.sendControlUpdate();
    }

    updateControlSliders() {
        document.getElementById('throttle').value = this.controls.throttle * 100;
        document.getElementById('throttle-value').textContent = `${Math.round(this.controls.throttle * 100)}%`;

        document.getElementById('roll').value = this.controls.roll * 100;
        document.getElementById('roll-value').textContent = Math.round(this.controls.roll * 100);

        document.getElementById('pitch').value = this.controls.pitch * 100;
        document.getElementById('pitch-value').textContent = Math.round(this.controls.pitch * 100);

        document.getElementById('yaw').value = this.controls.yaw * 100;
        document.getElementById('yaw-value').textContent = Math.round(this.controls.yaw * 100);
    }

    async connect() {
        try {
            const response = await fetch('/api/connect', { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                this.connected = true;
                this.updateUIState();
                this.log('Connected to flight controller', 'info');
            } else {
                this.log(`Connection failed: ${data.message}`, 'error');
            }
        } catch (error) {
            this.log(`Connection error: ${error.message}`, 'error');
        }
    }

    async disconnect() {
        try {
            const response = await fetch('/api/disconnect', { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                this.connected = false;
                this.armed = false;
                this.updateUIState();
                this.log('Disconnected from flight controller', 'info');
            }
        } catch (error) {
            this.log(`Disconnect error: ${error.message}`, 'error');
        }
    }

    async arm() {
        if (this.controls.throttle > 0.1) {
            this.log('Cannot arm: Throttle must be at minimum', 'error');
            return;
        }

        try {
            const response = await fetch('/api/arm', { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                this.armed = true;
                this.updateUIState();
                this.log('ARMED - Motors enabled!', 'warning');
            } else {
                this.log(`Arming failed: ${data.error}`, 'error');
            }
        } catch (error) {
            this.log(`Arm error: ${error.message}`, 'error');
        }
    }

    async disarm() {
        try {
            const response = await fetch('/api/disarm', { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                this.armed = false;
                this.updateUIState();
                this.log('Disarmed - Motors disabled', 'info');
            } else {
                this.log(`Disarm failed: ${data.error}`, 'error');
            }
        } catch (error) {
            this.log(`Disarm error: ${error.message}`, 'error');
        }
    }

    async setFlightMode(mode) {
        try {
            const response = await fetch(`/api/mode/${mode}`, { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                this.flightMode = mode;
                this.log(`Flight mode changed to: ${mode}`, 'info');
            } else {
                this.log(`Mode change failed: ${data.error}`, 'error');
            }
        } catch (error) {
            this.log(`Mode change error: ${error.message}`, 'error');
        }
    }

    sendControlUpdate() {
        if (!this.connected || !this.socket) {
            return;
        }

        this.socket.emit('control', this.controls);
    }

    centerControls() {
        this.controls.roll = 0;
        this.controls.pitch = 0;
        this.controls.yaw = 0;
        this.controls.throttle = 0;

        this.updateControlSliders();
        this.sendControlUpdate();

        this.log('Controls centered', 'info');
    }

    async setLaunchPosition() {
        this.log('Launch position set to current location', 'info');
        // TODO: Implement via API
    }

    async returnToLaunch() {
        await this.setFlightMode('rtl');
        this.log('Return to Launch activated', 'warning');
    }

    async emergencyLand() {
        this.log('EMERGENCY LAND ACTIVATED', 'error');
        // TODO: Implement emergency landing
    }

    updateConnectionStatus(data) {
        this.connected = data.connected || false;
        this.armed = data.armed || false;
        this.flightMode = data.flight_mode || 'manual';

        this.updateUIState();
    }

    updateUIState() {
        // Connection status
        const statusIndicator = document.getElementById('status-indicator');
        const statusText = document.getElementById('status-text');

        statusIndicator.className = 'indicator ' + (this.connected ? 'connected' : 'disconnected');
        statusText.textContent = this.connected ? 'Connected' : 'Disconnected';

        // Arm status
        const armIndicator = document.getElementById('arm-indicator');
        const armText = document.getElementById('arm-text');

        armIndicator.className = 'indicator ' + (this.armed ? 'armed' : 'disarmed');
        armText.textContent = this.armed ? 'ARMED' : 'DISARMED';

        // Enable/disable buttons
        document.getElementById('btn-connect').disabled = this.connected;
        document.getElementById('btn-disconnect').disabled = !this.connected;
        document.getElementById('btn-arm').disabled = !this.connected || this.armed;
        document.getElementById('btn-disarm').disabled = !this.connected || !this.armed;
        document.getElementById('flight-mode').disabled = !this.connected;
        document.getElementById('btn-set-launch').disabled = !this.connected;
        document.getElementById('btn-rtl').disabled = !this.connected || !this.armed;
        document.getElementById('btn-land').disabled = !this.connected || !this.armed;

        // Update current mode display
        document.getElementById('current-mode').textContent = this.flightMode;
    }

    updateTelemetry(data) {
        this.telemetry = data;

        // Update attitude
        if (data.attitude) {
            document.getElementById('roll-deg').textContent = `${data.attitude.roll?.toFixed(1) || 0}°`;
            document.getElementById('pitch-deg').textContent = `${data.attitude.pitch?.toFixed(1) || 0}°`;
            document.getElementById('yaw-deg').textContent = `${data.attitude.yaw || 0}°`;

            // Update artificial horizon
            this.updateHorizon(data.attitude.roll || 0, data.attitude.pitch || 0);
        }

        // Update battery
        if (data.battery) {
            document.getElementById('battery-voltage').textContent = `${data.battery.voltage?.toFixed(1) || 0}V`;
            document.getElementById('battery-current').textContent = `${data.battery.amperage?.toFixed(1) || 0}A`;
            document.getElementById('battery-mah').textContent = `${data.battery.mah_drawn || 0}mAh`;

            // Update battery bar (assuming 4S battery: 14.8V nominal, 16.8V max)
            const percentage = Math.min(100, Math.max(0, ((data.battery.voltage - 14.0) / (16.8 - 14.0)) * 100));
            document.getElementById('battery-level').style.width = `${percentage}%`;

            // Change color based on voltage
            const batteryLevel = document.getElementById('battery-level');
            if (percentage < 30) {
                batteryLevel.style.background = 'linear-gradient(90deg, #f44336 0%, #e57373 100%)';
            } else if (percentage < 60) {
                batteryLevel.style.background = 'linear-gradient(90deg, #ff9800 0%, #ffb74d 100%)';
            } else {
                batteryLevel.style.background = 'linear-gradient(90deg, #4caf50 0%, #8bc34a 100%)';
            }
        }

        // Update altitude
        if (data.altitude) {
            document.getElementById('altitude').textContent = `${data.altitude.altitude?.toFixed(1) || 0}m`;
            document.getElementById('vario').textContent = `${data.altitude.vario?.toFixed(1) || 0}m/s`;
        }

        // Update system status
        if (data.status) {
            document.getElementById('cpu-load').textContent = `${data.status.system_load || 0}%`;
            document.getElementById('loop-time').textContent = `${data.status.cycle_time || 0}μs`;
        }

        // Update flight mode
        if (data.flight_mode) {
            document.getElementById('current-mode').textContent = data.flight_mode;
        }
    }

    updateHorizon(roll, pitch) {
        const horizonLine = document.getElementById('horizon-line');

        // Apply rotation for roll
        // Apply vertical translation for pitch
        const pitchOffset = pitch * 2; // Scale factor for visualization

        horizonLine.style.transform = `rotate(${-roll}deg) translateY(${-pitchOffset}px)`;
    }

    log(message, level = 'info') {
        const logConsole = document.getElementById('log-console');
        const timestamp = new Date().toLocaleTimeString();

        const logEntry = document.createElement('div');
        logEntry.className = `log-entry ${level}`;
        logEntry.innerHTML = `<span class="timestamp">[${timestamp}]</span> ${message}`;

        logConsole.appendChild(logEntry);
        logConsole.scrollTop = logConsole.scrollHeight;

        console.log(`[${level.toUpperCase()}] ${message}`);
    }

    clearLog() {
        document.getElementById('log-console').innerHTML = '';
    }
}

// Initialize controller when page loads
let droneController;

document.addEventListener('DOMContentLoaded', () => {
    droneController = new DroneController();
});
