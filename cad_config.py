"""README dimensions in mm. Axes: joints +Y, arm plane XZ, base plane Z=0."""
import math

L1 = 100.0
L2 = 90.0
SHOULDER_Z = 65.0
SHOULDER_ANGLE = 35.0
ELBOW_ANGLE = -20.0
SHOULDER_CENTER = 46.8892244804  # GT2-160 pitch length
ELBOW_CENTER = 81.3615593936  # GT2-228 pitch length, proximal motor
ELBOW_MOTOR_Z = -22.0
TENSION_TRAVEL = 4.0
PITCH = 2.0
BELT_WIDTH = 6.0
SMALL_TEETH = 16
LARGE_TEETH = 48
PIVOT_BORE = 5.5       # 5 mm hardware + 0.25 mm radial clearance
M3_CLEAR = 3.4
PULLEY_PCD = 20.0     # README leaves this PCD unspecified
TOOL_DIAMETER = 26.0
TOOL_PCD = 18.0
TOOL_PILOT = 6.0

# Installed axial intervals. Clamped stacks contact; moving stacks retain endplay.
SHOULDER_STACK = {
    'left_tower': (-26.0, -20.0), 'left_spacer': (-19.05, -18.55),
    'hub': (-18.5, -6.5), 'coupling_spacer': (-6.5, 0.0),
    'pulley': (0.0, 9.0), 'carrier_flange': (9.5, 12.5), 'right_spacer': (12.6, 20.0),
    'right_tower': (20.0, 26.0),
}
ELBOW_STACK = {
    'left_fork': (-12.5, -6.5), 'left_spacer': (-5.6, -5.1),
    'hub': (-5.0, 3.0), 'pulley': (4.5, 13.5),
    'carrier_flange': (14.0, 17.0), 'right_fork': (17.5, 23.5),
}

def belt_length(c):
    r = SMALL_TEETH * PITCH / (2 * math.pi)
    R = LARGE_TEETH * PITCH / (2 * math.pi)
    a = math.asin((R-r)/c)
    return 2*math.sqrt(c*c-(R-r)**2) + math.pi*(R+r) + 2*a*(R-r)

def center_for_belt(length):
    lo, hi = 25., 100.
    for _ in range(60):
        mid = (lo+hi)/2
        if belt_length(mid) < length: lo = mid
        else: hi = mid
    return (lo+hi)/2
