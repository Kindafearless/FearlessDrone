#!/usr/bin/env python3
"""
FearlessDrone - Main Application
Web-based drone control system with autonomous capabilities
"""

import sys
import argparse
from src.web.server import DroneWebServer


def main():
    parser = argparse.ArgumentParser(description='FearlessDrone Control System')
    parser.add_argument('--msp-port', type=str, default='/dev/ttyUSB0',
                       help='Serial port for MSP communication (default: /dev/ttyUSB0)')
    parser.add_argument('--msp-baudrate', type=int, default=115200,
                       help='MSP serial baudrate (default: 115200)')
    parser.add_argument('--web-host', type=str, default='0.0.0.0',
                       help='Web server host (default: 0.0.0.0)')
    parser.add_argument('--web-port', type=int, default=5000,
                       help='Web server port (default: 5000)')
    parser.add_argument('--debug', action='store_true',
                       help='Enable debug mode')

    args = parser.parse_args()

    print("=" * 60)
    print(" FearlessDrone Control System")
    print("=" * 60)
    print(f" MSP Port:       {args.msp_port}")
    print(f" MSP Baudrate:   {args.msp_baudrate}")
    print(f" Web Interface:  http://{args.web_host}:{args.web_port}")
    print(f" Debug Mode:     {args.debug}")
    print("=" * 60)
    print()
    print("SAFETY REMINDERS:")
    print("  1. Remove propellers for initial testing")
    print("  2. Ensure throttle is at minimum before arming")
    print("  3. Have emergency stop ready (disarm button)")
    print("  4. Test in open area away from people")
    print("  5. Monitor battery voltage at all times")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()

    try:
        # Create and run web server
        server = DroneWebServer(
            msp_port=args.msp_port,
            msp_baudrate=args.msp_baudrate
        )

        server.run(
            host=args.web_host,
            port=args.web_port,
            debug=args.debug
        )

    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
        sys.exit(0)
    except Exception as e:
        print(f"\nERROR: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
