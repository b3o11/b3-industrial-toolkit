"""Generic manufacturing KPIs; ratios returned as percentages."""
import math
from fractions import Fraction

def ratio(numerator, denominator):
    if not all(math.isfinite(x) for x in (numerator, denominator)) or numerator < 0 or denominator <= 0:
        raise ValueError('Expected finite nonnegative numerator and positive denominator')
    result = numerator / denominator
    if not math.isfinite(result):
        raise ValueError('Ratio overflow')
    return result

def fraction(n, d):
    value = ratio(n, d)
    if n > d:
        raise ValueError('Numerator exceeds denominator')
    return value

def material_yield(output, input_mass):
    return 100 * fraction(output, input_mass)

def rejection_rate(rejected, total):
    return 100 * fraction(rejected, total)

def productivity(output, hours):
    return ratio(output, hours)

def oee(planned_minutes, run_minutes, ideal_cycle_minutes, total, good):
    fraction(run_minutes, planned_minutes)
    if not math.isfinite(ideal_cycle_minutes) or ideal_cycle_minutes <= 0:
        raise ValueError('Ideal cycle must be positive and finite')
    if not math.isfinite(total) or total < 0:
        raise ValueError("Total must be finite and nonnegative")
    if total == 0:
        if good != 0:
            raise ValueError('Good count exceeds total')
        return 0.0
    fraction(good, total)
    # Compare decimal inputs exactly at the 100% performance boundary.
    cycle = Fraction(str(ideal_cycle_minutes))
    if cycle * Fraction(str(total)) > Fraction(str(run_minutes)):
        raise ValueError('Numerator exceeds denominator')
    # Availability * performance * quality cancels run time and total.
    return float(100 * cycle * Fraction(str(good)) / Fraction(str(planned_minutes)))
