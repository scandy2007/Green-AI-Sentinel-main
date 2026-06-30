# config.py
# Configuration, constants, and math policies for GREEN SENTINEL AI

# Fallback CPU Power constants (Watts)
CPU_BASE_W = 45.0
CPU_SCALING_FACTOR = 0.5

# Optimization Power Scaling Profiles
DISTILLATION_SCALE = 0.85
HARDWARE_DIMMER_SCALE = 0.75

# Emission computation metrics
CARBON_MULTIPLIER = 1.25

def calculate_fallback_baseline(cpu_percent):
    """
    Calculates the fallback baseline power usage (in Watts) based on CPU percentage
    when hardware sensor metrics fail to fetch.
    """
    val = cpu_percent if cpu_percent is not None else 0.0
    return CPU_BASE_W + (val * CPU_SCALING_FACTOR)
