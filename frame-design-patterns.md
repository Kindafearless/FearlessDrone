# Custom Drone Frame Design Patterns

## Overview
This document covers proven frame design patterns for a 5-inch FPV drone optimized for durability, ease of repair, and iterative development.

---

## Frame Architecture Types

### 1. True-X Configuration (RECOMMENDED)
**Description:** Arms extend from the center at 45-degree angles, motors form a perfect X shape when viewed from above.

**Advantages:**
- Equal thrust distribution
- Symmetrical flight characteristics
- Easy to tune in Betaflight
- Most common configuration - lots of proven designs to reference

**Disadvantages:**
- Slightly less efficient than stretched-X for forward flight
- Can have more prop wash in descents

**Recommended for:** Your first build - easiest to tune and most predictable

### 2. Stretched-X (Hybrid-X)
**Description:** Arms angled but with front/rear spacing greater than left/right spacing.

**Advantages:**
- Better forward flight efficiency
- Less prop wash from front props
- Better camera mounting options

**Disadvantages:**
- Slightly more complex to tune
- Flight characteristics are directional

**Recommended for:** Second iteration after you're comfortable with True-X

### 3. Deadcat Configuration
**Description:** Rear arms angled wider than front arms.

**Advantages:**
- Keeps rear props out of camera view
- Good for cinematic footage

**Disadvantages:**
- More complex frame design
- Directional flight characteristics
- Not recommended for first build

---

## Modular Frame Design Strategy

### Central Body Philosophy
Design a robust central structure that protects expensive electronics, with expendable arms.

**Key principle:** When you crash, you want to replace a $3 arm, not a $100 flight controller stack.

### Layer Stack Architecture

**Recommended 5-layer design:**

1. **Bottom Plate (3mm carbon or aluminum)**
   - Houses ESC
   - Battery mounting points
   - 80mm x 80mm minimum
   - Arm mounting points at corners or edges

2. **Mid Spacer Layer (20-25mm standoffs)**
   - Provides space for ESC and wiring
   - M3 nylon or aluminum standoffs

3. **Flight Controller Plate (middle)**
   - 40mm x 40mm or follows stack footprint
   - Optional: can mount FC directly to top plate instead
   - Rubber grommets for vibration isolation

4. **Top Spacer Layer (10-15mm standoffs)**
   - Space for FC, RX antenna routing
   - Access to USB port

5. **Top Plate (1.5-2mm carbon or 3D printed)**
   - Protects FC and components from above
   - Camera mounting
   - VTX and antenna mounting

### Arm Design Patterns

#### Pattern 1: Bolt-Through Arms (RECOMMENDED FOR FIRST BUILD)
**Design:**
- Arms sandwich between bottom and top plates
- 2x M3 bolts per arm through the stack
- Arms can be carbon fiber, aluminum, or 3D printed

**Advantages:**
- Very easy to replace damaged arms
- No special tools needed for field repairs
- Can carry spare arms to flying field
- Strong connection

**Disadvantages:**
- Slightly heavier than other methods
- Arms can rotate if bolts loosen (use threadlocker)

**Dimensions:**
- Arm length: 110-120mm from center to motor mount
- Arm width: 20-25mm at root, can taper to 15mm at tip
- Arm thickness: 4-5mm for carbon, 5-6mm for 3D printed
- Mounting: 2x M3 holes, 10-15mm apart

#### Pattern 2: Sandwich Mount Arms
**Design:**
- Arms slot into cutouts in bottom plate
- Top plate clamps arms down when stack is assembled
- Common on commercial frames

**Advantages:**
- Clean look
- Lightweight
- Very rigid

**Disadvantages:**
- Must disassemble stack to change arms
- Requires precision cutting
- More complex initial design

#### Pattern 3: Unibody Arms (Not Recommended Initially)
**Design:**
- Arms are part of the bottom plate, all one piece

**Advantages:**
- Maximum rigidity
- Lightest option

**Disadvantages:**
- Any arm damage means replacing entire bottom plate
- Not suitable for iterative learning

---

## Critical Frame Dimensions

### Motor-to-Motor Distance
**For 5-inch props: 220-240mm diagonal**
- 220mm: Tight, agile, less stable
- 230mm: Good all-around (RECOMMENDED)
- 240mm: More stable, slightly less agile

### Stack Mounting
**Standard FC/ESC stack mounting:**
- Hole pattern: 30.5mm x 30.5mm (most common)
- Alternative: 25.5mm x 25.5mm (some boards)
- Hole size: 3mm for M3 screws
- Always use M3 nylon or rubber standoffs for FC to reduce vibration

### Arm Angle (Uptilt)
**Recommended: 15-20 degrees**
- 0 degrees: Props level with body (not recommended)
- 10-15 degrees: Good for cruising
- 15-20 degrees: Best all-around (RECOMMENDED)
- 20-30 degrees: Racing oriented, more aggressive

**Why uptilt matters:**
- Increases stability in forward flight
- Improves efficiency
- Reduces prop wash hitting rear props

### Camera Angle
**Design for adjustable 0-45 degrees**
- Racing: 35-45 degrees
- Cruising/Cinematic: 15-25 degrees (RECOMMENDED FOR YOU)
- Straight down: 0 degrees (for surveying)

Mount camera to a 3D printed TPU mount that can slide or rotate.

### Prop Clearance
**Critical measurements:**
- Minimum 10mm clearance between prop tips and any frame parts
- Check clearance in CAD by sketching prop circles
- Remember props will flex in flight - add 5mm safety margin
- 5.1" props have a diameter of ~130mm

---

## Frame Weight Targets

### Target Weights (without electronics)
- **Racing/performance:** 80-120g
- **All-around (your build):** 100-150g
- **Durable/learning:** 120-180g

**Component weight breakdown:**
- Bottom plate (3mm carbon, 100x100mm): ~30g
- Top plate (1.5mm carbon, 80x80mm): ~15g
- 4x Arms (carbon, 110mm): ~40g
- Hardware (standoffs, screws): ~20g
- 3D printed parts (camera mount, etc.): ~20g
- **Total frame target: 125g**

---

## Detailed Frame Design Specifications

### Center Body Dimensions

**Bottom Plate:**
- Dimensions: 90mm x 90mm
- Material: 3mm carbon fiber or aluminum
- Mounting holes:
  - 4x corner holes for arms: M3, positioned for 230mm motor spacing
  - Stack mounting: 30.5mm x 30.5mm pattern, M3 holes
  - Battery strap slots: 2x slots, 25mm wide, positioned front-to-back

**Top Plate:**
- Dimensions: 75mm x 75mm (smaller than bottom to allow arm access)
- Material: 1.5mm carbon fiber or 3D printed PETG
- Features:
  - Stack mounting: 30.5mm x 30.5mm pattern
  - Camera mounting area at front
  - VTX antenna slot/hole at rear
  - USB access cutout for FC

### Arm Specifications

**Dimensions per arm:**
- Total length: 115mm
- Root width: 22mm
- Tip width: 18mm (can taper for weight savings)
- Thickness: 4mm carbon or 5mm 3D printed
- Motor mounting:
  - 19x19mm hole pattern at tip (or 16x16mm depending on motors)
  - M3 holes for motor mounting
  - Chamfer edges for prop clearance

**Mounting to body:**
- 2x M3 holes per arm
- Hole spacing: 12mm apart
- Distance from body center: 20mm

### Motor Mount Specifications

**Standard patterns:**
- 16x16mm: Older/lighter motors
- 19x19mm: Modern standard (RECOMMENDED)

**Design considerations:**
- 4x M3 mounting holes
- Small chamfer around holes for screw head clearance
- Ensure motor shaft centerline is at least 30mm from any frame parts

---

## Material Selection Guide

### Carbon Fiber
**Best for:** Bottom plate, arms, top plate (if you want max performance)

**Thickness guide:**
- 1.5mm: Top plates, side plates, non-structural
- 2mm: Good all-around for arms and plates
- 3mm: Bottom plate, high-stress areas
- 4mm: Arms if you're learning/crashing a lot

**Pros:**
- Excellent strength-to-weight ratio
- RF-friendly (won't block radio signals as much as aluminum)
- Professional look
- Stiff and responsive

**Cons:**
- Expensive ($30-50 for enough material)
- Conductive - can short electronics
- Generates fine dust when cutting (health hazard - use respirator)
- Can crack on impact
- Requires conformal coating or insulation around electronics

**Cutting methods:**
- CNC router: 1-2 flute carbide endmill, high RPM (>18,000), shallow depth of cut
- Manual: Dremel with cut-off wheel, very dusty
- Consider downcut endmill to minimize fraying

### Aluminum (6061-T6)
**Best for:** Bottom plate, sacrificial landing pads

**Thickness guide:**
- 3mm (1/8"): Excellent for bottom plate
- 1.5mm: Too flexible for most applications

**Pros:**
- Easy to machine on CNC
- Tough and impact-resistant
- Good heat dissipation
- Won't crack like carbon
- Easier to work with than carbon

**Cons:**
- Heavier than carbon (3x weight)
- Blocks RF signals - not good for middle of stack
- Can interfere with GPS/compass if used extensively
- Not ideal for arms (too heavy, can bend)

**Cutting methods:**
- CNC mill: 2-4 flute endmill, moderate RPM, flood coolant or mist
- Manual: Drill press, jigsaw with metal blade

### 3D Printed (PETG or PLA)
**Best for:** Prototyping entire frame, camera mounts, replaceable arms, bumpers

**Material choice:**
- **PETG:** Better impact resistance, more flexible, heat resistant
- **PLA:** Easier to print, more rigid, can be brittle
- **TPU:** Flexible, excellent for camera mounts and bumpers

**Pros:**
- Fastest iteration
- Cheap ($0.50-2 per arm)
- No special tools needed
- Great for prototyping before committing to carbon/aluminum
- Can print complex geometry (camera adjusters, ducting, etc.)

**Cons:**
- Heavier than carbon
- Less rigid
- Can crack with repeated stress
- Not as "professional" looking

**Print settings:**
- Layer height: 0.2mm
- Infill: 30-50% gyroid or honeycomb
- Walls: 3-4 perimeters
- Top/bottom: 4-5 layers
- Orientation: Print arms flat for maximum strength along length

---

## Crash Protection Features

### 1. Sacrificial Landing Gear
**Design:** 3D printed TPU feet or aluminum standoffs that extend below motors

**Purpose:** Take the impact instead of expensive motors or props

**Design specs:**
- Extend 5-10mm below motor bell
- 4 contact points (one near each motor)
- Easy to replace - bolt-on or snap-fit
- TPU durometer: 85A-95A

### 2. Motor Protection Bumpers
**Design:** TPU rings or arcs that extend around motor perimeter

**Purpose:** Protect motor bells from direct impacts

**Mount:** Snap onto motor mount or bolt through arm

### 3. Camera Cage
**Design:** TPU or PETG frame that surrounds camera

**Purpose:** Protect expensive camera lens

**Features:**
- Open front for visibility
- Side/top protection
- Easy camera angle adjustment
- Should sacrifice itself in crash rather than transfer force to camera

### 4. Breakaway VTX Antenna Mount
**Design:** Flexible or designed-to-break antenna mount

**Purpose:** Antenna pulls out instead of ripping traces off VTX

**Options:**
- Zip tie through TPU grommet (easiest)
- 3D printed flexible mount
- Hot glue (seriously - it works)

### 5. Conformal Coating
**Not a frame feature, but critical:**
- Apply conformal coating to all electronics
- Protects from dirt, moisture, and shorts from carbon dust
- Use MG Chemicals or similar
- Apply thin coats with brush or spray

---

## Assembly Order Recommendations

### 1. Mock Assembly First
- Fit all components into 3D printed prototype frame
- Verify:
  - All screws reach and thread properly
  - No interference between components
  - Wire routing paths are clear
  - Camera has full range of adjustment
  - Battery fits securely
  - USB port is accessible

### 2. Subassembly Strategy
- Build and test flight controller stack on bench before installing in frame
- Install motors to arms before attaching arms to body
- Pre-solder ESC to motor wires before final assembly

### 3. Frame Assembly Order
1. Install ESC to bottom plate
2. Route motor wires through arms
3. Attach motors to arms
4. Bolt arms to bottom plate
5. Connect motor wires to ESC
6. Install middle standoffs
7. Mount flight controller (with rubber dampeners)
8. Connect FC to ESC
9. Install top plate
10. Mount camera and VTX
11. Route and organize all wires
12. Secure with zip ties
13. Test all connections before prop installation

---

## CAD Design Tips for Fusion 360

### Parametric Design
Set up key dimensions as parameters so you can easily adjust:
- Motor-to-motor distance
- Arm length
- Arm width
- Stack mounting pattern
- Plate thickness

### Create Components
Organize your design:
- One component per physical part (bottom plate, each arm, top plate, etc.)
- Use assemblies to show full build
- Can export each component as separate DXF/STL

### Design for Manufacturing
- All holes should be 3.2mm for M3 screws (gives clearance)
- Tapped holes (if any): 2.5mm for M3 threads
- Minimum wall thickness: 2mm for carbon, 3mm for 3D printed
- Add fillets (1-2mm radius) to reduce stress concentrations
- Chamfer edges to prevent cuts during handling

### Export Settings
**For CNC:**
- DXF export for 2D parts (plates, arms)
- Include hole center marks
- Set units explicitly (mm)

**For 3D printing:**
- STL export
- High resolution (fine slider)
- Set units to mm
- Check normals are facing outward

---

## Recommended First Build Approach

### Phase 1: Full 3D Printed Prototype
**Goal:** Validate all dimensions and fitment
- Print entire frame in PETG
- Assemble with all electronics
- Verify everything fits and functions
- Test fly (yes, really - PETG arms can take 5-10 flights)

**Time:** 2-3 days of printing, 1 day assembly

### Phase 2: Hybrid Frame
**Goal:** Durable center, replaceable arms
- CNC carbon fiber or aluminum bottom plate
- Keep 3D printed arms (or cut carbon arms)
- 3D print top plate and camera mount
- Fly and crash this version

**Time:** 1 day CNC/cutting, 1 day assembly

### Phase 3: Final Iteration
**Goal:** Refined design based on lessons learned
- Incorporate any design changes from crashes/testing
- Full carbon or aluminum/carbon hybrid
- Optimized weight and strength
- This is your "production" frame

**Time:** Depends on changes needed

---

## Common Design Mistakes to Avoid

### 1. Not Enough Prop Clearance
- Always draw prop circles in CAD
- Remember props flex in flight
- Add 5mm safety margin beyond calculated clearance

### 2. Arm Too Thin at Root
- Root of arm sees highest stress
- Keep full width for at least 20mm from mounting point
- Taper only the outer portion

### 3. No Wire Routing Path
- Plan wire paths in CAD
- ESC to motors needs room
- FC to ESC power and signal
- Camera to VTX
- Leave space - wires are bulkier than you think

### 4. No Access to USB Port
- Flight controller USB port is used constantly for Betaflight
- Design top plate with cutout or removable section
- Alternative: use wireless Betaflight adapter

### 5. Battery Mounting as Afterthought
- Battery is the heaviest component (150-180g)
- Center of gravity should be at geometric center
- Design battery straps into frame, not added on later
- Battery should be easy to change in field

### 6. Carbon Fiber Touching Electronics
- Carbon is conductive and will short circuits
- Use standoffs
- Add insulating tape/3D printed spacers
- Apply conformal coating to PCBs

### 7. Oversized/Overweight Frame
- Every gram matters on a drone
- Use thickness only where needed
- Lighten non-critical areas
- Target 100-150g frame weight

### 8. No Mounting Point for GPS/Receiver
- Think ahead about future upgrades
- Add mounting holes/pads for GPS mast
- Space for receiver antenna routing

---

## Testing and Validation

### Bench Testing
Before first flight:
- Verify all motors spin correct direction
- Check motor temperatures after 10-second test
- Confirm radio control response
- Test failsafe behavior
- Verify OSD displays correctly
- Check battery voltage reading accuracy

### First Flight Procedure
1. Maiden flight in angle/stabilize mode (self-leveling)
2. Hover at 1-2m height for 30 seconds
3. Fly gentle figure-8 pattern
4. Land and check:
   - Motor temperatures (should be warm, not hot)
   - Screw tightness
   - Battery voltage
   - Any vibrations or unusual sounds

### Iterative Tuning
- Default Betaflight PIDs are usually close
- Adjust based on flight behavior:
  - Oscillations → reduce P gain
  - Sluggish → increase P gain
  - Overshoot → reduce D gain
- Document all changes

---

## Resources and References

### Frame Design Inspiration
- **RotorBuilds.com** - thousands of build logs
- **Thingiverse** - free 3D printed frame designs
- **GrabCAD** - CAD files for reference
- **YouTube:** Joshua Bardwell, Mr. Steele, Kabab FPV

### Design Calculators
- **eCalc** - motor/prop/battery calculator: https://www.ecalc.ch/xcoptercalc.php
- **Prop thrust calculator** - estimate flight time and performance

### Communities
- **r/Multicopter** - Reddit community
- **IntoPFV Forums** - helpful community
- **Betaflight Discord** - for software help

---

## Next Steps

1. **Review this document and the parts list**
2. **Start Fusion 360 design** - begin with 3D printed prototype
3. **Order electronics** - long lead items first (FPV system, FC, motors)
4. **3D print prototype frame** - validate design
5. **Assemble and bench test** - verify electronics before flight
6. **First flight** - iterate and improve
7. **CNC final frame** - once you're happy with the design

---

## Questions to Consider for Your Design

1. **Which FPV system?** (determines camera/VTX mounting requirements)
2. **4S or 6S battery?** (determines size/weight/mounting)
3. **Aggressive or smooth flying style?** (affects arm angle, weight priority)
4. **Primary use:** Racing, freestyle, or aerial photo/video? (affects camera angle, prop choice)
5. **Available manufacturing:** CNC access, 3D printer capabilities?

Once you answer these, I can help you create more specific CAD dimensions and a build strategy.
