# Quick Start Guide

Get your FearlessDrone up and running in 5 minutes!

## Prerequisites

- Python 3.8 or higher installed
- Flight controller with Betaflight firmware
- USB cable to connect flight controller to computer

## Step 1: Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install packages
pip install -r requirements.txt
```

## Step 2: Connect Flight Controller

1. Connect flight controller to your computer via USB
2. Find the serial port:
   ```bash
   ls /dev/tty*  # Linux/Mac - look for /dev/ttyUSB0 or /dev/ttyACM0
   # Windows: Check Device Manager for COM port
   ```
3. Update `config.py` with your serial port

## Step 3: Start the Server

```bash
python main.py
```

You should see:
```
FearlessDrone Control System
MSP Port:       /dev/ttyUSB0
Web Interface:  http://0.0.0.0:5000
```

## Step 4: Open Web Interface

1. Open browser and go to: http://localhost:5000
2. Click **"Connect to Drone"**
3. You should see telemetry data updating in real-time

## Step 5: Bench Test (No Props!)

**⚠️ REMOVE PROPELLERS FOR SAFETY ⚠️**

1. Ensure throttle slider is at 0%
2. Click **"ARM"** button
3. Slowly move throttle slider up
4. You should see motors spin up
5. Move throttle back to 0% and click **"DISARM"**

## Next Steps

- Read the full [README.md](README.md) for detailed instructions
- Review safety warnings before first flight
- Configure autonomous modes in Betaflight
- Install GPS module for position-based features

## Troubleshooting

**Can't connect to flight controller?**
- Check serial port in `config.py`
- Verify Betaflight has MSP enabled on USB VCP
- Check USB cable and connection

**Web interface not loading?**
- Ensure server is running (`python main.py`)
- Try http://127.0.0.1:5000 instead
- Check firewall settings

**Motors won't arm?**
- Throttle must be at 0%
- Check Betaflight arming disable flags
- Calibrate accelerometer in Betaflight

## Safety Reminder

- Always test without propellers first
- Never arm near people or animals
- Monitor battery voltage
- Have emergency stop ready (DISARM button)

**Happy Flying! 🚁**
