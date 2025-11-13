# FearlessDrone Control System

A web-based drone control system with remote control capabilities and autonomous flight modes.

## Features

### Remote Control via Web App
- **Real-time web interface** for drone control from any device
- **WebSocket-based** low-latency control
- **Live telemetry** display (attitude, battery, altitude, system status)
- **Keyboard and slider controls** for manual flight
- **Responsive design** works on desktop, tablet, and mobile

### Autonomous Flight Modes
- **Altitude Hold** - Maintain current altitude automatically
- **Position Hold** - Hold GPS position (requires GPS module)
- **Return to Launch (RTL)** - Automatically return to takeoff position
- **Waypoint Navigation** - Follow pre-programmed flight path
- **Emergency Land** - Controlled descent to ground

### Safety Features
- **Pre-flight safety checks** before arming
- **Battery monitoring** with voltage warnings
- **Failsafe systems** for signal loss
- **Emergency stop** (disarm) functionality
- **Real-time status monitoring**

## Hardware Requirements

Based on the specs in this repository, you'll need:

### Flight Controller Stack
- **Flight Controller**: SpeedyBee F405 V3 or similar (STM32F405, Betaflight)
- **ESC**: 4-in-1 ESC (included in stack or separate)
- **Motors**: 4x brushless motors (2207 size, 1800-2600KV)
- **Props**: 5-inch propellers

### Companion Computer (for web interface)
- **Raspberry Pi 4** (2GB+ RAM recommended) or similar SBC
- **USB-to-Serial adapter** (if not using Pi's built-in UART)

### Additional Components
- FPV camera and VTX (for video feed)
- Radio receiver (ELRS, CRSF, or SBUS)
- GPS module (optional, for position-based autonomous modes)
- Battery (4S or 6S LiPo)

See `drone-parts-list.md` and `flight-controller-technical-specs.md` for complete specifications.

## Software Architecture

```
┌─────────────────────────────────────────────────┐
│           Web Browser (Control UI)              │
│         HTML/CSS/JavaScript + WebSocket         │
└─────────────────┬───────────────────────────────┘
                  │ HTTP/WebSocket
                  ▼
┌─────────────────────────────────────────────────┐
│      Flask Web Server (Companion Computer)      │
│         - REST API                              │
│         - WebSocket Server                      │
│         - Autonomous Controller                 │
└─────────────────┬───────────────────────────────┘
                  │ MSP Protocol (Serial/UART)
                  ▼
┌─────────────────────────────────────────────────┐
│      Flight Controller (Betaflight)             │
│         - PID Control                           │
│         - Sensor Fusion                         │
│         - Motor Control (DShot)                 │
│         - Safety Systems                        │
└─────────────────────────────────────────────────┘
```

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/YourUsername/FearlessDrone.git
cd FearlessDrone
```

### 2. Install Dependencies

**On Raspberry Pi / Linux:**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-venv -y

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

**On macOS:**

```bash
# Install Python 3 (using Homebrew)
brew install python3

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**On Windows:**

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Serial Port

Edit `config.py` to set your flight controller's serial port:

```python
MSP_PORT = '/dev/ttyUSB0'  # Linux/Mac
# MSP_PORT = 'COM3'        # Windows
```

**Find your serial port:**

Linux/Mac:
```bash
ls /dev/tty*
# Look for /dev/ttyUSB0, /dev/ttyACM0, or similar
```

Windows: Check Device Manager → Ports (COM & LPT)

### 4. Connect Flight Controller

1. Connect flight controller to companion computer via USB
2. Configure Betaflight:
   - Flash latest Betaflight firmware
   - Configure motor outputs (DShot600 recommended)
   - Set up receiver (SBUS/CRSF/ELRS)
   - Enable MSP on USB VCP (Configuration → Ports)
   - Calibrate accelerometer and gyro

## Usage

### Starting the System

**Activate virtual environment:**
```bash
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
```

**Run the server:**
```bash
python main.py
```

**With custom settings:**
```bash
python main.py --msp-port /dev/ttyUSB0 --web-port 5000 --debug
```

**Command-line options:**
```
--msp-port       Serial port for MSP (default: /dev/ttyUSB0)
--msp-baudrate   Serial baudrate (default: 115200)
--web-host       Web server host (default: 0.0.0.0)
--web-port       Web server port (default: 5000)
--debug          Enable debug mode
```

### Accessing Web Interface

1. Open browser and navigate to: `http://localhost:5000`
   - Or from another device: `http://[raspberry-pi-ip]:5000`

2. Click **"Connect to Drone"**

3. Once connected, you'll see live telemetry

### Flying the Drone

#### Pre-Flight Checklist
- [ ] Props installed correctly (check rotation direction)
- [ ] Battery fully charged and connected
- [ ] Flight controller connected and responding
- [ ] Receiver bound and functioning
- [ ] Clear flying area (outdoors, away from people)
- [ ] Emergency stop plan ready

#### Manual Flight
1. **Ensure throttle at minimum** (0%)
2. Click **"ARM"** button
3. Verify "ARMED" status indicator (red)
4. Use controls:
   - **Throttle slider** or **↑/↓ arrows** - climb/descend
   - **Roll slider** or **A/D keys** - roll left/right
   - **Pitch slider** or **W/S keys** - pitch forward/back
   - **Yaw slider** or **Q/E keys** - rotate left/right
5. Click **"DISARM"** to stop motors

#### Autonomous Modes

**Altitude Hold:**
1. Fly to desired altitude manually
2. Select "Altitude Hold" from flight mode dropdown
3. Drone will maintain current altitude
4. Roll/pitch/yaw still manually controlled

**Return to Launch (RTL):**
1. Ensure GPS has lock (if GPS installed)
2. Click "Set Launch Position" before takeoff
3. Fly drone away
4. Click "Return to Launch" - drone flies back automatically
5. Land manually or click "Emergency Land"

### Safety Features

**Emergency Stop:**
- Click **"DISARM"** button immediately cuts motors
- Use if drone becomes unstable or loses control

**Battery Monitoring:**
- Warning at 3.5V per cell (orange indicator)
- Critical at 3.3V per cell (red indicator)
- Land immediately when critical

**Failsafe:**
- Configure in Betaflight: Configuration → Failsafe
- Recommended: Land on signal loss

## Troubleshooting

### Cannot Connect to Flight Controller

**Check serial port:**
```bash
ls /dev/tty*  # Linux/Mac
# Look for new device after plugging in FC
```

**Check permissions (Linux):**
```bash
sudo usermod -a -G dialout $USER
# Log out and back in
```

**Verify Betaflight MSP:**
- Open Betaflight Configurator
- Go to Ports tab
- Ensure MSP enabled on USB VCP
- Baudrate set to 115200

### Web Interface Not Loading

**Check server is running:**
```bash
python main.py
# Should see: "Running on http://0.0.0.0:5000"
```

**Check firewall:**
```bash
# Linux: Allow port 5000
sudo ufw allow 5000
```

**Try different port:**
```bash
python main.py --web-port 8080
```

### Controls Not Responding

1. **Check connection status** - should show "Connected"
2. **Verify flight mode** - must be "Manual" for direct control
3. **Check Betaflight receiver** - ensure receiving RC input
4. **Test with Betaflight Configurator** - verify MSP working

### Drone Won't Arm

**Common causes:**
- Throttle not at minimum
- Accelerometer not calibrated
- Betaflight arming disabled flags
- Battery voltage too low

**Check in Betaflight Configurator:**
- Go to Setup tab
- Look at arming disable flags
- Resolve any issues listed

## Project Structure

```
FearlessDrone/
├── main.py                 # Main application entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── src/
│   ├── msp/              # MSP protocol implementation
│   │   ├── __init__.py
│   │   └── protocol.py   # MSP client and message handling
│   │
│   ├── web/              # Web server
│   │   ├── __init__.py
│   │   └── server.py     # Flask app with WebSocket
│   │
│   ├── autonomous/       # Autonomous flight controller
│   │   ├── __init__.py
│   │   └── controller.py # PID controllers, waypoint navigation
│   │
│   └── telemetry/        # Telemetry processing
│
├── templates/            # HTML templates
│   └── index.html        # Main control interface
│
├── static/               # Static web assets
│   ├── css/
│   │   └── style.css     # Stylesheet
│   └── js/
│       └── drone-control.js  # JavaScript control logic
│
└── docs/                 # Documentation
    ├── drone-parts-list.md
    ├── flight-controller-technical-specs.md
    └── frame-design-patterns.md
```

## API Reference

### REST API Endpoints

**POST /api/connect**
- Connect to flight controller
- Returns: `{success: bool, message: string}`

**POST /api/disconnect**
- Disconnect from flight controller

**GET /api/status**
- Get current drone status
- Returns: Status object with attitude, battery, etc.

**POST /api/arm**
- Arm the drone (enable motors)

**POST /api/disarm**
- Disarm the drone (disable motors)

**POST /api/mode/<mode>**
- Set flight mode
- Modes: manual, altitude_hold, position_hold, rtl

### WebSocket Events

**Client → Server:**
- `control` - Send control inputs {roll, pitch, yaw, throttle}
- `request_telemetry` - Request immediate telemetry update

**Server → Client:**
- `status` - Connection/arm status update
- `telemetry` - Real-time telemetry data
- `error` - Error messages

## Development

### Running Tests

```bash
# Test MSP connection
python -m src.msp.protocol

# Test autonomous controller
python -m src.autonomous.controller
```

### Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## Safety Warnings

⚠️ **IMPORTANT SAFETY INFORMATION** ⚠️

- **Always remove propellers** for initial testing and configuration
- **Never arm the drone** near people, animals, or property
- **Monitor battery voltage** - land before reaching critical voltage
- **Have a spotter** when flying FPV
- **Follow local regulations** for drone flight
- **Test failsafe** before each flight
- **Keep spare propellers** - they are consumable items
- **Use LiPo safety bag** for battery charging and storage
- **Never fly over people** or in restricted airspace

## License

This project is for educational purposes. Use at your own risk.

## Credits

Built with specifications from:
- `drone-parts-list.md` - Hardware specifications
- `flight-controller-technical-specs.md` - Flight controller details
- `frame-design-patterns.md` - Frame design guidelines

Protocols and standards:
- MSP (MultiWii Serial Protocol)
- Betaflight flight controller firmware
- DShot motor protocol

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review the technical specs in the `docs/` folder

---

**Happy Flying! 🚁**
