# Flight Controller Technical Specifications

## Document Purpose
This document provides comprehensive technical specifications for developing custom flight controller software for a 5-inch quadcopter drone. It includes hardware interfaces, sensor specifications, control algorithms, communication protocols, and safety systems.

---

## Table of Contents
1. [Hardware Platform](#hardware-platform)
2. [Sensor Specifications](#sensor-specifications)
3. [Motor Control System](#motor-control-system)
4. [Flight Control Algorithms](#flight-control-algorithms)
5. [Communication Protocols](#communication-protocols)
6. [Safety and Failsafe Systems](#safety-and-failsafe-systems)
7. [Configuration and Calibration](#configuration-and-calibration)
8. [Real-time Operating System Requirements](#real-time-operating-system-requirements)
9. [Data Logging and Telemetry](#data-logging-and-telemetry)
10. [Development and Testing Guidelines](#development-and-testing-guidelines)

---

## Hardware Platform

### Microcontroller Specifications

#### Recommended: STM32F405RGT6 (F4 Series)
- **Architecture:** ARM Cortex-M4F
- **Clock Speed:** 168 MHz
- **Flash Memory:** 1 MB
- **SRAM:** 192 KB
- **FPU:** Yes (single precision)
- **DMA Channels:** 16
- **Timers:** 14 (including 2x 32-bit)
- **Operating Voltage:** 3.3V
- **Package:** LQFP64

#### Alternative: STM32F722RET6 (F7 Series)
- **Architecture:** ARM Cortex-M7F
- **Clock Speed:** 216 MHz
- **Flash Memory:** 512 KB
- **SRAM:** 256 KB
- **FPU:** Yes (double precision capable)
- Higher performance, more expensive

#### Alternative: STM32H743 (H7 Series)
- **Architecture:** ARM Cortex-M7F
- **Clock Speed:** 480 MHz
- **Flash Memory:** 2 MB
- **SRAM:** 1 MB
- Top performance, highest cost

### Peripheral Requirements

#### UARTs (Universal Asynchronous Receiver/Transmitter)
**Minimum 4 UARTs required:**
1. **UART1:** Radio receiver (SBUS/CRSF/ELRS)
2. **UART2:** GPS module (optional, future)
3. **UART3:** Smart Audio (VTX control)
4. **UART4:** ESC telemetry
5. **UART5:** Debug/CLI (USB virtual COM)
6. **UART6:** Spare (peripherals)

**Configuration:**
- Baud rates: 9600 - 2,000,000 bps
- Data bits: 8
- Stop bits: 1 or 2
- Parity: None (typical) or Even
- DMA support required for high-speed protocols

#### SPI (Serial Peripheral Interface)
**Minimum 2 SPI buses required:**
1. **SPI1:** Gyroscope sensor (high speed)
   - Speed: Up to 21 MHz
   - Mode: 0 or 3 (depending on sensor)
   - CS (Chip Select): GPIO controlled
   
2. **SPI2:** OSD chip (MAX7456 or AT7456E)
   - Speed: 10 MHz maximum
   - Mode: 0
   
3. **SPI3:** SD card (blackbox logging, optional)
   - Speed: Up to 25 MHz
   - SDIO alternative available on some MCUs

#### I2C (Inter-Integrated Circuit)
**Minimum 1 I2C bus:**
1. **I2C1:** Barometer, magnetometer (optional sensors)
   - Speed: 400 kHz (fast mode)
   - Pull-up resistors: 4.7kΩ typical

#### Timers and PWM
**Motor output timers:**
- 4 channels minimum (one per motor)
- PWM frequency: 24-48 kHz (for DShot)
- DShot protocol support: DShot150, DShot300, DShot600, DShot1200
- Resolution: 16-bit preferred

**Additional timers:**
- LED control (WS2812B)
- Buzzer output (2-4 kHz PWM)
- PPM input (legacy, optional)

#### ADC (Analog to Digital Converter)
**Required channels:**
1. Battery voltage monitoring (ADC1)
   - Resolution: 12-bit minimum
   - Sample rate: 1 kHz
   - Voltage divider: Scale to 0-3.3V range
   
2. Current sensor (ADC2, optional)
   - Resolution: 12-bit
   - Sample rate: 1 kHz

#### USB Interface
- USB 2.0 Full Speed (12 Mbps)
- Virtual COM port for configuration
- DFU (Device Firmware Update) mode for flashing

### Power Supply

**Input voltage:** 5V regulated (from PDB or BEC)
**Current draw:** 300-500 mA typical
**Brownout detection:** Required, threshold ~4.5V
**Power management:**
- Separate analog and digital power domains if possible
- Decoupling capacitors on all power pins
- Ferrite beads for noise reduction

---

## Sensor Specifications

### Inertial Measurement Unit (IMU)

#### Recommended: BMI270 (Bosch)
**Gyroscope:**
- Range: ±2000 deg/s (configurable: ±125, ±250, ±500, ±1000, ±2000)
- Resolution: 16-bit
- Sample rate: 6400 Hz maximum (use 8 kHz for flight control)
- Noise density: 0.008 deg/s/√Hz
- Zero-rate offset: ±1 deg/s
- Temperature range: -40°C to +85°C

**Accelerometer:**
- Range: ±16g (configurable: ±2g, ±4g, ±8g, ±16g)
- Resolution: 16-bit
- Sample rate: 1600 Hz
- Noise density: 180 μg/√Hz

**Communication:**
- Interface: SPI (preferred) or I2C
- SPI speed: Up to 10 MHz
- Register-based configuration

**Mounting:**
- Orientation: Align with frame axes
- Vibration isolation: Soft-mount FC using rubber grommets
- Position: As close to center of gravity as possible

#### Alternative Sensors
1. **MPU6000** - older, proven, still widely used
2. **ICM-42688-P** - newer, excellent performance
3. **ICM-20602** - good mid-range option

### Optional Sensors

#### Barometer (Altitude)
**Recommended: BMP280 or BMP388**
- Pressure range: 300-1100 hPa
- Altitude resolution: ±0.5m
- Sample rate: 100 Hz
- Interface: I2C or SPI
- Use case: Altitude hold, return-to-home

#### Magnetometer (Compass)
**Recommended: QMC5883L or HMC5883L**
- Range: ±8 Gauss
- Resolution: 12-bit
- Sample rate: 100 Hz
- Interface: I2C
- **Warning:** Interference from motors/ESCs - mount away from current-carrying wires
- Use case: Heading hold, GPS navigation

#### GPS Module
**Recommended: U-blox M8N or M9N**
- Update rate: 5-10 Hz
- Accuracy: 2.5m CEP (with good signal)
- Interface: UART (38400 or 115200 baud)
- Protocol: NMEA or UBX binary
- Use case: Position hold, return-to-home, waypoint navigation

---

## Motor Control System

### Electronic Speed Controllers (ESC)

#### Communication Protocol: DShot
**DShot is a digital, bidirectional protocol that replaces analog PWM.**

**DShot Variants:**
- **DShot150:** 150 kbit/s - most compatible
- **DShot300:** 300 kbit/s - good balance
- **DShot600:** 600 kbit/s - standard for modern builds
- **DShot1200:** 1200 kbit/s - highest performance, requires good signal quality

**DShot Frame Format:**
- 16 bits per frame
- 11 bits: Throttle value (0-2047)
- 1 bit: Telemetry request
- 4 bits: CRC checksum

**Throttle Range:**
- 0: Motor stop
- 1-47: Reserved for special commands
- 48-2047: Throttle range (2000 steps)

**DShot Special Commands:**
- 0: Disarm
- 1-5: Beep patterns (motor identification)
- 6: ESC info request
- 7: Spin direction normal
- 8: Spin direction reversed
- 20: 3D mode off
- 21: 3D mode on
- And others...

**Bidirectional DShot (BLHeli_32):**
- ESC sends back RPM telemetry on same signal line
- Update rate: Every 4th DShot frame
- Data: eRPM (electrical RPM = actual RPM × pole pairs)
- Use case: RPM-based filtering, motor health monitoring

#### ESC Telemetry (Separate UART)
**Protocol: KISS or BLHeli ESC telemetry**
- Voltage
- Current per ESC
- Temperature
- eRPM
- Consumption (mAh)

**Configuration:**
- UART baud rate: 115200
- Update rate: 10-100 Hz
- Parse packet format specific to ESC firmware

### Motor Specifications

#### Typical 2207 Brushless Motor
- **KV rating:** 1800-2600 (determines RPM per volt)
- **Voltage:** 14.8V (4S) or 22.2V (6S)
- **Max current:** 30-40A
- **Propeller:** 5-inch (tri-blade or quad-blade)
- **Thrust:** 800-1200g per motor at full throttle

**Motor Mixing:**
For quadcopter (X configuration):

```
Motor Layout (view from top):
    Front
  1     2
     X
  4     3
    Rear

Throttle: All motors increase/decrease equally
Roll: Motors 1,4 decrease, Motors 2,3 increase (or vice versa)
Pitch: Motors 3,4 decrease, Motors 1,2 increase
Yaw: Motors 1,3 decrease (CCW), Motors 2,4 increase (CW)
```

**Motor Mixing Matrix:**
```
        Throttle  Roll  Pitch  Yaw
Motor1:    1.0   -1.0   +1.0  -1.0
Motor2:    1.0   +1.0   +1.0  +1.0
Motor3:    1.0   +1.0   -1.0  -1.0
Motor4:    1.0   -1.0   -1.0  +1.0
```

**Direction of Rotation:**
- Motors 1,3: Counter-clockwise (CCW)
- Motors 2,4: Clockwise (CW)

### Motor Output Calculations

**Basic algorithm:**
```c
// Input: desired_throttle, desired_roll, desired_pitch, desired_yaw
// All inputs normalized to -1.0 to +1.0 (except throttle: 0.0 to 1.0)

float motor1 = throttle - roll + pitch - yaw;
float motor2 = throttle + roll + pitch + yaw;
float motor3 = throttle + roll - pitch - yaw;
float motor4 = throttle - roll - pitch + yaw;

// Limit motor outputs to valid range [0.0, 1.0]
motor1 = constrain(motor1, 0.0, 1.0);
motor2 = constrain(motor2, 0.0, 1.0);
motor3 = constrain(motor3, 0.0, 1.0);
motor4 = constrain(motor4, 0.0, 1.0);

// Convert to DShot throttle value (48-2047)
uint16_t dshot_motor1 = 48 + (motor1 * 1999);
// Repeat for other motors...
```

---

## Flight Control Algorithms

### Control Loop Architecture

**Main Control Loop Frequency:**
- **Gyro sampling:** 8 kHz (BMI270 max rate)
- **PID loop rate:** 4-8 kHz (typically 8 kHz for modern FCs)
- **Motor output:** Same as PID loop (8 kHz with DShot600+)
- **Accelerometer:** 1 kHz
- **Attitude estimation:** 1 kHz (sensor fusion)

**Task Scheduler:**
```
Priority 1 (Highest):
- Gyro data acquisition (8 kHz)
- PID calculation (8 kHz)
- Motor output (8 kHz)

Priority 2:
- Accelerometer reading (1 kHz)
- Attitude estimation (1 kHz)

Priority 3:
- Radio RX parsing (100-1000 Hz depending on protocol)
- OSD updates (10-60 Hz)

Priority 4:
- Telemetry TX (10 Hz)
- Battery monitoring (10 Hz)
- LED updates (50 Hz)

Priority 5 (Lowest):
- CLI/USB communication (as needed)
- SD card logging (1-4 kHz for blackbox)
```

### PID Control System

#### Three-Axis PID Control
Separate PID controllers for Roll, Pitch, and Yaw axes.

**PID Equation:**
```
output = (Kp × error) + (Ki × integral) + (Kd × derivative)
```

**Components:**
- **P (Proportional):** Immediate response to error
  - Higher P = more responsive, but can cause oscillations
  
- **I (Integral):** Corrects steady-state error over time
  - Accumulates error over time
  - Prevents drift
  - Anti-windup required
  
- **D (Derivative):** Dampens oscillations, predicts future error
  - Smooths response
  - Reduces overshoot
  - Sensitive to noise (requires filtering)

#### Rate Mode PID (Acro Mode)
**Input:** Desired rotation rate (deg/s) from pilot
**Feedback:** Actual rotation rate from gyroscope (deg/s)
**Output:** Motor commands to achieve desired rate

**Typical PID Values (starting point):**
- **Roll/Pitch:**
  - Kp: 0.045 - 0.065
  - Ki: 0.070 - 0.100
  - Kd: 0.025 - 0.040
  
- **Yaw:**
  - Kp: 0.080 - 0.120
  - Ki: 0.080 - 0.120
  - Kd: 0.000 (often zero or very low)

**Implementation:**
```c
typedef struct {
    float Kp;
    float Ki;
    float Kd;
    float integral;
    float previous_error;
    float integral_limit; // Anti-windup
    float output_limit;
} PID_Controller;

float pid_update(PID_Controller *pid, float setpoint, float measurement, float dt) {
    // Calculate error
    float error = setpoint - measurement;
    
    // Proportional term
    float p_term = pid->Kp * error;
    
    // Integral term with anti-windup
    pid->integral += error * dt;
    pid->integral = constrain(pid->integral, -pid->integral_limit, pid->integral_limit);
    float i_term = pid->Ki * pid->integral;
    
    // Derivative term (on measurement to avoid derivative kick)
    float derivative = (measurement - pid->previous_error) / dt;
    float d_term = pid->Kd * derivative;
    pid->previous_error = measurement;
    
    // Calculate output
    float output = p_term + i_term - d_term; // Note: d_term is subtracted
    output = constrain(output, -pid->output_limit, pid->output_limit);
    
    return output;
}
```

#### Angle Mode PID (Self-Leveling)
**Two-stage cascade control:**

1. **Outer loop (Angle PID):**
   - Input: Desired angle from pilot
   - Feedback: Estimated angle from sensor fusion
   - Output: Desired rotation rate
   - Update rate: 1 kHz
   
2. **Inner loop (Rate PID):**
   - Input: Desired rotation rate from angle PID
   - Feedback: Gyroscope rate
   - Output: Motor commands
   - Update rate: 8 kHz

**Angle PID Values:**
- Kp: 5.0 - 8.0
- Ki: 0.0 (usually not needed)
- Kd: 0.0 (usually not needed)

### Filtering and Signal Processing

#### Gyroscope Filtering
**Required to remove motor vibration noise that can cause oscillations.**

**Filter Chain:**
1. **Notch Filters (Dynamic or Static):**
   - Target motor noise fundamental frequency
   - Typical: 100-300 Hz (depending on motor/prop combo)
   - Q factor: 1.5 - 3.0
   - Can use RPM-based dynamic filters if bidirectional DShot available
   
2. **Low-Pass Filter (LPF):**
   - Cutoff: 100-200 Hz (first LPF)
   - Cutoff: 150-300 Hz (second LPF, optional)
   - Type: Biquad or PT1 (first-order)
   
**Implementation (PT1 Low-Pass):**
```c
typedef struct {
    float cutoff_freq; // Hz
    float alpha;       // Filter coefficient
    float previous_output;
} LPF_PT1;

void lpf_pt1_init(LPF_PT1 *filter, float cutoff_freq, float sample_rate) {
    filter->cutoff_freq = cutoff_freq;
    float RC = 1.0 / (2.0 * M_PI * cutoff_freq);
    float dt = 1.0 / sample_rate;
    filter->alpha = dt / (RC + dt);
    filter->previous_output = 0.0;
}

float lpf_pt1_update(LPF_PT1 *filter, float input) {
    filter->previous_output = filter->previous_output + filter->alpha * (input - filter->previous_output);
    return filter->previous_output;
}
```

**Notch Filter (Biquad):**
```c
typedef struct {
    float b0, b1, b2; // Numerator coefficients
    float a1, a2;     // Denominator coefficients
    float x1, x2;     // Input history
    float y1, y2;     // Output history
} Biquad_Filter;

// Initialize notch filter
void biquad_notch_init(Biquad_Filter *filter, float freq, float sample_rate, float Q) {
    float omega = 2.0 * M_PI * freq / sample_rate;
    float sn = sin(omega);
    float cs = cos(omega);
    float alpha = sn / (2.0 * Q);
    
    float b0 = 1.0;
    float b1 = -2.0 * cs;
    float b2 = 1.0;
    float a0 = 1.0 + alpha;
    float a1 = -2.0 * cs;
    float a2 = 1.0 - alpha;
    
    // Normalize coefficients
    filter->b0 = b0 / a0;
    filter->b1 = b1 / a0;
    filter->b2 = b2 / a0;
    filter->a1 = a1 / a0;
    filter->a2 = a2 / a0;
    
    filter->x1 = filter->x2 = 0.0;
    filter->y1 = filter->y2 = 0.0;
}

float biquad_update(Biquad_Filter *filter, float input) {
    float output = filter->b0 * input + filter->b1 * filter->x1 + filter->b2 * filter->x2
                   - filter->a1 * filter->y1 - filter->a2 * filter->y2;
    
    // Shift history
    filter->x2 = filter->x1;
    filter->x1 = input;
    filter->y2 = filter->y1;
    filter->y1 = output;
    
    return output;
}
```

#### D-term Filtering
**Derivative term is very sensitive to noise - requires additional filtering:**
- Low-pass filter on D-term output
- Cutoff: 80-150 Hz typical
- Can use PT1 or biquad

### Sensor Fusion and Attitude Estimation

#### Complementary Filter (Simple, Recommended for Start)
**Combines gyroscope (short-term accurate) with accelerometer (long-term accurate).**

```c
typedef struct {
    float roll;  // radians
    float pitch; // radians
    float yaw;   // radians (if magnetometer available)
    float alpha; // Complementary filter coefficient (0.98 typical)
} Attitude;

void attitude_update(Attitude *att, float gyro_x, float gyro_y, float gyro_z,
                     float accel_x, float accel_y, float accel_z, float dt) {
    // Integrate gyroscope for short-term estimate
    float gyro_roll = att->roll + gyro_x * dt;
    float gyro_pitch = att->pitch + gyro_y * dt;
    
    // Calculate angles from accelerometer
    float accel_roll = atan2(accel_y, accel_z);
    float accel_pitch = atan2(-accel_x, sqrt(accel_y*accel_y + accel_z*accel_z));
    
    // Complementary filter: trust gyro in short term, accel in long term
    att->roll = att->alpha * gyro_roll + (1.0 - att->alpha) * accel_roll;
    att->pitch = att->alpha * gyro_pitch + (1.0 - att->alpha) * accel_pitch;
    
    // Yaw cannot be determined from accelerometer alone
    att->yaw += gyro_z * dt; // Integrate gyro, or use magnetometer
}
```

#### Madgwick or Mahony Filter (Advanced, Optional)
**Quaternion-based attitude estimation - more accurate, handles all orientations.**
- Avoids gimbal lock
- Smoother transitions
- More computationally intensive
- Reference: Madgwick, S. "An efficient orientation filter for IMU and MARG sensor arrays" (2010)

---

## Communication Protocols

### Radio Receiver Protocols

#### SBUS (Futaba)
**Configuration:**
- UART: Inverted signal (requires inverter or software inversion)
- Baud rate: 100,000 bps
- Data format: 8E2 (8 bits, even parity, 2 stop bits)
- Update rate: ~7 ms (140 Hz) or ~14 ms (70 Hz)

**Frame Format:**
- 25 bytes total
- Header: 0x0F
- 16 channels × 11 bits each (packed)
- Flags: Failsafe, frame lost
- Footer: 0x00

**Channel Range:**
- 172 - 1811 (0-2047 in 11-bit)
- Center: ~992

#### CRSF (TBS Crossfire / ExpressLRS)
**Configuration:**
- UART: Standard (not inverted)
- Baud rate: 420,000 bps (CRSF) or 416,000 bps (ELRS)
- Data format: 8N1
- Update rate: 50-500 Hz (depending on mode)

**Frame Format:**
- Variable length packets
- CRC protected
- Header, type, payload, CRC
- 16 channels, 11-bit each (range 172-1811)
- Includes telemetry uplink capability

**Advantages:**
- Low latency (4-6 ms end-to-end with ELRS)
- Long range (1-30+ km depending on power/frequency)
- Built-in telemetry

#### Implementation Example:
```c
typedef struct {
    uint16_t channels[16]; // RC channel values
    bool failsafe;
    bool frame_lost;
    uint32_t last_update_time; // Timestamp
} RC_Data;

// Parse SBUS frame (25 bytes)
void parse_sbus(RC_Data *rc, uint8_t *frame) {
    // Check header and footer
    if (frame[0] != 0x0F || frame[24] != 0x00) return;
    
    // Unpack 11-bit channels from byte array
    rc->channels[0]  = ((frame[1]    | frame[2]<<8)                 & 0x07FF);
    rc->channels[1]  = ((frame[2]>>3 | frame[3]<<5)                 & 0x07FF);
    rc->channels[2]  = ((frame[3]>>6 | frame[4]<<2 | frame[5]<<10)  & 0x07FF);
    // ... continue for all 16 channels
    
    // Flags
    rc->failsafe = frame[23] & 0x08;
    rc->frame_lost = frame[23] & 0x04;
    
    rc->last_update_time = get_time_ms();
}
```

### OSD (On-Screen Display)

#### MAX7456 / AT7456E OSD Chip
**Communication:**
- SPI interface
- Speed: 10 MHz max
- Mode: 0 (CPOL=0, CPHA=0)

**Features:**
- 16 rows × 30 columns character display
- Overlays on analog video signal
- Custom character set (256 chars)
- Supports NTSC and PAL

**OSD Elements to Display:**
- Flight mode (Angle, Acro, Horizon)
- Battery voltage and current
- mAh consumed
- Flight time
- Artificial horizon
- RSSI (signal strength)
- GPS coordinates and speed (if available)
- Warnings (low battery, failsafe, etc.)

**Implementation:**
```c
// Write character to OSD at row, column
void osd_write_char(uint8_t row, uint8_t col, uint8_t character) {
    uint16_t address = row * 30 + col;
    spi_write_register(MAX7456_DMM, address >> 8);   // Address high
    spi_write_register(MAX7456_DMAH, address & 0xFF); // Address low
    spi_write_register(MAX7456_DMDI, character);     // Data
}

// Update battery voltage on OSD
void osd_update_battery(float voltage) {
    char buffer[10];
    sprintf(buffer, "%4.2fV", voltage);
    
    for (int i = 0; i < strlen(buffer); i++) {
        osd_write_char(0, 20 + i, buffer[i]); // Row 0, column 20+
    }
}
```

### MSP (MultiWii Serial Protocol)

**Used for:**
- Communication with Betaflight Configurator
- CLI access over USB
- Telemetry to FPV goggles

**Frame Format:**
- Header: '$M<' (request) or '$M>' (response)
- Size: 1 byte (payload length)
- Command: 1 byte
- Payload: variable
- CRC: 1 byte

**Common Commands:**
- MSP_STATUS (101): Flight mode, arming status
- MSP_RAW_IMU (102): Gyro, accel, mag data
- MSP_ATTITUDE (108): Roll, pitch, yaw angles
- MSP_RC (105): RC channel values
- MSP_SET_PID (202): Set PID values

---

## Safety and Failsafe Systems

### Arming System

**Arming Requirements (all must be met):**
1. Radio signal present and valid
2. Throttle at minimum position
3. No gyro/accelerometer calibration in progress
4. No critical errors (sensor failure, low voltage)
5. Arm switch activated (or stick command)

**Disarming Triggers:**
1. Disarm switch/command from pilot
2. Failsafe activated
3. Crash detected (high G-force or loss of control)
4. Battery critically low
5. Gyro/sensor failure

**Implementation:**
```c
typedef enum {
    DISARMED,
    ARMING,
    ARMED
} Arm_State;

bool check_arming_conditions() {
    if (!rc_signal_valid()) return false;
    if (get_throttle() > THROTTLE_MIN + 50) return false;
    if (calibration_in_progress()) return false;
    if (critical_error_present()) return false;
    return true;
}

void update_arming_state() {
    static Arm_State state = DISARMED;
    
    switch (state) {
        case DISARMED:
            if (arm_switch_active() && check_arming_conditions()) {
                state = ARMING;
                start_arming_delay(); // 1 second delay
            }
            motors_stop();
            break;
            
        case ARMING:
            if (arming_delay_complete()) {
                state = ARMED;
                beep_armed();
            } else if (!arm_switch_active()) {
                state = DISARMED;
            }
            break;
            
        case ARMED:
            if (!arm_switch_active() || failsafe_active() || critical_error()) {
                state = DISARMED;
                beep_disarmed();
            }
            // Run flight control
            break;
    }
}
```

### Failsafe System

**Failsafe Triggers:**
1. Radio signal lost (no valid frames for >300 ms)
2. Low RSSI (signal strength below threshold)
3. Battery voltage critically low

**Failsafe Actions (configurable):**
1. **Drop:** Cut motors immediately (dangerous - only for racing)
2. **Land:** Descend at controlled rate (recommended for GPS-less)
3. **Return-to-Home (RTH):** Fly back to launch point (requires GPS)

**Implementation:**
```c
typedef enum {
    FAILSAFE_NONE,
    FAILSAFE_STAGE1, // Warning
    FAILSAFE_STAGE2  // Action
} Failsafe_State;

void update_failsafe() {
    static Failsafe_State state = FAILSAFE_NONE;
    static uint32_t signal_lost_time = 0;
    
    // Check for signal loss
    if (!rc_signal_valid()) {
        if (signal_lost_time == 0) {
            signal_lost_time = get_time_ms();
        }
        
        uint32_t elapsed = get_time_ms() - signal_lost_time;
        
        if (elapsed > 300) { // 300ms without signal
            state = FAILSAFE_STAGE2;
        } else if (elapsed > 100) {
            state = FAILSAFE_STAGE1;
        }
    } else {
        signal_lost_time = 0;
        state = FAILSAFE_NONE;
    }
    
    // Take action based on state
    switch (state) {
        case FAILSAFE_NONE:
            // Normal operation
            break;
            
        case FAILSAFE_STAGE1:
            // Warning - beep, flash LEDs
            set_led_pattern(LED_FAILSAFE_WARNING);
            break;
            
        case FAILSAFE_STAGE2:
            // Execute configured failsafe action
            execute_failsafe_land(); // or RTH if GPS available
            break;
    }
}

void execute_failsafe_land() {
    // Override pilot inputs
    set_roll_setpoint(0);
    set_pitch_setpoint(0);
    set_yaw_rate(0);
    
    // Descend at controlled rate
    set_throttle_override(DESCENT_THROTTLE); // ~30-40% throttle
    
    // Disarm when ground detected (if barometer available)
    if (altitude < 0.5) { // meters
        disarm();
    }
}
```

### Battery Monitoring

**Voltage Monitoring:**
- Measure cell voltage via ADC
- Calculate average cell voltage
- Warn at configurable thresholds

**Current Monitoring (optional):**
- Measure current via shunt resistor or hall-effect sensor
- Integrate current over time to calculate mAh consumed

**Voltage Thresholds (for LiPo):**
- Nominal: 3.7V per cell
- Warning: 3.5V per cell (beep, OSD warning)
- Critical: 3.3V per cell (initiate landing)
- Cutoff: 3.0V per cell (disarm to prevent damage)

```c
typedef struct {
    float voltage;        // Current voltage
    float current;        // Current draw (A)
    float mah_consumed;   // Total consumption (mAh)
    int cell_count;       // Number of cells (3S, 4S, 6S)
    bool warning;
    bool critical;
} Battery_Status;

void update_battery(Battery_Status *batt, float dt) {
    // Read ADC and convert to voltage
    uint16_t adc_value = read_adc(BATTERY_ADC_CHANNEL);
    batt->voltage = adc_value * ADC_TO_VOLTAGE_SCALE;
    
    // Calculate per-cell voltage
    float cell_voltage = batt->voltage / batt->cell_count;
    
    // Check thresholds
    if (cell_voltage < 3.3) {
        batt->critical = true;
        trigger_failsafe_land();
    } else if (cell_voltage < 3.5) {
        batt->warning = true;
        beep_battery_warning();
    }
    
    // Current monitoring (if available)
    if (CURRENT_SENSOR_ENABLED) {
        uint16_t current_adc = read_adc(CURRENT_ADC_CHANNEL);
        batt->current = current_adc * ADC_TO_CURRENT_SCALE;
        
        // Integrate current (mAh = mA * hours)
        batt->mah_consumed += (batt->current * 1000.0) * (dt / 3600.0);
    }
}
```

---

## Configuration and Calibration

### Gyroscope Calibration

**Purpose:** Determine zero-rate offset (bias) when drone is stationary.

**Procedure:**
1. Place drone on level, vibration-free surface
2. Sample gyroscope at high rate (8 kHz) for 2-5 seconds
3. Calculate average of each axis
4. Store as bias, subtract from future readings

```c
typedef struct {
    float bias_x;
    float bias_y;
    float bias_z;
    bool calibrated;
} Gyro_Calibration;

void calibrate_gyro(Gyro_Calibration *cal) {
    const int SAMPLES = 16000; // 2 seconds at 8kHz
    float sum_x = 0, sum_y = 0, sum_z = 0;
    
    for (int i = 0; i < SAMPLES; i++) {
        float x, y, z;
        gyro_read_raw(&x, &y, &z);
        
        sum_x += x;
        sum_y += y;
        sum_z += z;
        
        delay_us(125); // 8kHz
    }
    
    cal->bias_x = sum_x / SAMPLES;
    cal->bias_y = sum_y / SAMPLES;
    cal->bias_z = sum_z / SAMPLES;
    cal->calibrated = true;
}

void gyro_read_calibrated(float *x, float *y, float *z, Gyro_Calibration *cal) {
    gyro_read_raw(x, y, z);
    *x -= cal->bias_x;
    *y -= cal->bias_y;
    *z -= cal->bias_z;
}
```

### Accelerometer Calibration

**Purpose:** Correct for bias and scale factor errors.

**Procedure (6-point calibration):**
1. Place drone in 6 orientations (+X, -X, +Y, -Y, +Z, -Z facing up)
2. Record accelerometer readings for each
3. Calculate bias and scale factors
4. Expected: ±1g on axis perpendicular to gravity, 0g on others

```c
typedef struct {
    float bias_x, bias_y, bias_z;
    float scale_x, scale_y, scale_z;
    bool calibrated;
} Accel_Calibration;

void calibrate_accel(Accel_Calibration *cal) {
    // User places drone in 6 orientations, press button for each
    float readings[6][3]; // 6 orientations, 3 axes
    
    // ... collect readings ...
    
    // Calculate bias (average of opposite faces)
    cal->bias_x = (readings[0][0] + readings[1][0]) / 2.0;
    cal->bias_y = (readings[2][1] + readings[3][1]) / 2.0;
    cal->bias_z = (readings[4][2] + readings[5][2]) / 2.0;
    
    // Calculate scale (should read ±1g when perpendicular to gravity)
    cal->scale_x = 2.0 / (readings[0][0] - readings[1][0]);
    cal->scale_y = 2.0 / (readings[2][1] - readings[3][1]);
    cal->scale_z = 2.0 / (readings[4][2] - readings[5][2]);
    
    cal->calibrated = true;
}
```

### ESC Calibration

**Purpose:** Teach ESCs the throttle range of the flight controller.

**Procedure:**
1. Power up drone with throttle at maximum
2. Connect battery (ESCs enter calibration mode)
3. ESCs beep to confirm high throttle
4. Lower throttle to minimum
5. ESCs beep to confirm low throttle and save calibration

**Note:** Modern DShot ESCs usually don't require calibration.

---

## Real-time Operating System Requirements

### Option 1: Bare-Metal (No RTOS)
**Suitable for simpler implementations.**

**Main Loop Structure:**
```c
int main() {
    initialize_hardware();
    calibrate_sensors();
    
    while (1) {
        // Read sensors
        if (gyro_data_ready()) {
            read_gyro();
            run_pid_loop();
            update_motors();
        }
        
        if (accel_data_ready()) {
            read_accel();
            update_attitude();
        }
        
        if (rc_data_ready()) {
            parse_rc_input();
        }
        
        if (time_for_osd_update()) {
            update_osd();
        }
        
        // Lower priority tasks
        if (time_for_telemetry()) {
            send_telemetry();
        }
    }
}
```

### Option 2: RTOS (FreeRTOS or ChibiOS)
**Recommended for complex systems with many tasks.**

**Benefits:**
- Clean task separation
- Priority-based scheduling
- Easier to manage timing
- Better code organization

**Example Task Structure:**
```c
// High-priority task: PID loop (8 kHz)
void task_pid_loop(void *params) {
    TickType_t last_wake_time = xTaskGetTickCount();
    const TickType_t period = pdMS_TO_TICKS(0.125); // 8kHz = 0.125ms
    
    while (1) {
        read_gyro();
        run_pid();
        update_motors();
        
        vTaskDelayUntil(&last_wake_time, period);
    }
}

// Medium-priority task: Attitude estimation (1 kHz)
void task_attitude(void *params) {
    TickType_t last_wake_time = xTaskGetTickCount();
    const TickType_t period = pdMS_TO_TICKS(1); // 1kHz = 1ms
    
    while (1) {
        read_accel();
        update_attitude_estimate();
        
        vTaskDelayUntil(&last_wake_time, period);
    }
}

// Lower-priority tasks...
```

---

## Data Logging and Telemetry

### Blackbox Logging (SD Card)

**Purpose:** Record high-rate flight data for tuning and analysis.

**Logged Data:**
- Timestamp (μs)
- Gyro raw (x, y, z)
- Gyro filtered
- PID setpoints (roll, pitch, yaw rates)
- PID outputs
- Motor outputs (1-4)
- RC inputs
- Battery voltage/current
- Flight mode

**Log Rate:** 1-4 kHz (configurable)

**File Format:** Binary or CSV
- Binary: More efficient, faster writes
- CSV: Human-readable, larger files

**Implementation Considerations:**
- Use DMA for SD card writes to avoid blocking
- Buffer data in RAM, flush periodically
- Stop logging if SD write fails (prevent freeze)

### Real-time Telemetry

**Purpose:** Send live data to ground station or FPV goggles.

**Telemetry Data (sent at ~10 Hz):**
- GPS coordinates (lat, lon, alt)
- Battery voltage, current, mAh
- RSSI
- Flight mode
- Attitude (roll, pitch, yaw)
- Speed and heading
- Warnings/errors

**Protocols:**
- **Crossfire (CRSF):** Integrated into RC link
- **MAVLink:** Standard drone protocol, compatible with Mission Planner/QGroundControl
- **MSP:** For Betaflight OSD and configurator
- **FrSky S.Port/F.Port:** For FrSky radios

---

## Development and Testing Guidelines

### Development Environment

**Recommended Toolchain:**
- **IDE:** STM32CubeIDE, PlatformIO, or VSCode with extensions
- **Compiler:** ARM GCC
- **Debugger:** ST-Link V2/V3 (SWD interface)
- **Version Control:** Git

**Libraries:**
- **HAL:** STM32 Hardware Abstraction Layer (generated by CubeMX)
- **CMSIS-DSP:** Optimized math functions (filters, FFT, etc.)
- **FreeRTOS:** Real-time operating system (optional)

### Testing Phases

#### Phase 1: Bench Testing (No Props)
**Tests:**
1. Sensor readings validate (gyro, accel read reasonable values)
2. Radio receiver parses correctly
3. Motors respond to throttle (no props!)
4. Motor direction correct
5. OSD displays information
6. Arming/disarming works
7. Battery monitoring accurate

#### Phase 2: Hover Testing (With Props, Outdoors)
**Tests:**
1. Hover in angle mode (self-leveling)
2. Check for vibrations or oscillations
3. Monitor temperatures (FC, ESCs, motors)
4. Verify throttle curve (should hover ~50% throttle)
5. Test failsafe (turn off transmitter, verify landing)

#### Phase 3: Flight Testing
**Tests:**
1. Fly figure-8 patterns
2. Test rate mode (acro)
3. Aggressive maneuvers (rolls, flips)
4. Check motor temperatures after flight
5. Review blackbox logs for issues

#### Phase 4: Tuning
**Iterative process:**
1. Record blackbox log
2. Analyze in Betaflight Blackbox Explorer
3. Adjust PID gains or filters
4. Repeat

### Safety During Development

**Always:**
- Remove props for initial testing
- Test in open area away from people/property
- Have fire extinguisher nearby (LiPo fires possible)
- Wear safety glasses
- Use LiPo safety bag for charging
- Have failsafe configured and tested
- Start with conservative PID values

**Never:**
- Fly over people or animals
- Fly near airports
- Fly indoors (until extremely confident)
- Fly with loose wires or components
- Fly with damaged props
- Use damaged or puffy LiPo batteries

---

## Additional Resources

### Open Source Projects
- **Betaflight:** https://github.com/betaflight/betaflight
- **INAV:** https://github.com/iNavFlight/inav (GPS navigation)
- **EmuFlight:** https://github.com/emuflight/EmuFlight

### Learning Resources
- **Joshua Bardwell YouTube:** Excellent FPV tutorials
- **Betaflight Wiki:** https://betaflight.com/docs/wiki/
- **Oscar Liang Blog:** FPV guides and reviews

### Tools
- **Betaflight Configurator:** Configure and tune FC
- **Betaflight Blackbox Explorer:** Analyze flight logs
- **eCalc:** Motor/prop/battery calculator

---

## Appendix: Pin Mapping Example

### STM32F405 Example Pin Assignment

**SPI1 (Gyro):**
- PA5: SCK
- PA6: MISO
- PA7: MOSI
- PA4: CS (Chip Select)

**SPI2 (OSD):**
- PB13: SCK
- PB14: MISO
- PB15: MOSI
- PB12: CS

**UARTs:**
- PA9/PA10: UART1 (RX)
- PA2/PA3: UART2 (GPS)
- PB10/PB11: UART3 (VTX)
- PA0/PA1: UART4 (ESC Telemetry)

**Motors (DShot):**
- PB0: Motor 1 (Timer 3, Channel 3)
- PB1: Motor 2 (Timer 3, Channel 4)
- PA3: Motor 3 (Timer 2, Channel 4)
- PA2: Motor 4 (Timer 2, Channel 3)

**ADC:**
- PC0: Battery voltage
- PC1: Current sensor

**I2C1:**
- PB8: SCL
- PB9: SDA

**Other:**
- PC15: LED
- PC14: Buzzer
- PB2: Boot button (for entering DFU mode)

---

## Conclusion

This document provides the technical foundation for developing flight controller software. Start with basic sensor reading and motor control, then progressively add PID control, filtering, and advanced features.

**Recommended Development Path:**
1. Get sensors reading and logging data
2. Implement basic motor control (DShot)
3. Add simple PID for rate mode
4. Implement filtering
5. Add angle mode (self-leveling)
6. Integrate OSD and telemetry
7. Implement safety features (arming, failsafe)
8. Tune and optimize

Good luck with your drone project! Feel free to reference this document as you build your flight controller software with Claude Code.
