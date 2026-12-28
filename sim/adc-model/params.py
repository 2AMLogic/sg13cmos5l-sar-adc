"""Every number the error budget and the converter model share.

All values are provisional until the issue named beside them closes. Voltages
are differential and in volts, times in seconds. spec/error-budget.md is
generated from this file by budget.py.
"""

BITS = 10
VREF = 1.0  # chosen; below the 1.08 V minimum supply (spec row: VREF <= VDD)
FULL_SCALE = 2 * VREF  # differential input spans -VREF .. +VREF
LSB = FULL_SCALE / 2**BITS

# Converter targets (README draft, issue #1)
FS = 10e6
SNDR_DB = 56.0  # near Nyquist, ENOB >= 9.0 bit
SFDR_DB = 66.0

# Test tone
TONE_DBFS = -0.5
AMPLITUDE = VREF * 10 ** (TONE_DBFS / 20)  # peak differential
RECORD = 4096
CYCLES = 2039  # odd, so coprime with RECORD; fin = CYCLES / RECORD * FS

# Sampling noise inputs
BOLTZMANN = 1.380649e-23
TEMP_MAX_K = 398.15
C_SIDE_MIN = 1e-12  # smallest array per side assumed (issue #3)
CLOCK_JITTER = 10e-12  # rms, external sampling clock, assumed (issues #4, #5)

# Allocations, rms. Independent random terms combine as root-sum-square.
ALLOC_RANDOM = {
    "sampling (kT/C and clock jitter)": 0.25e-3,
    "comparator input-referred noise": 0.50e-3,
    "reference noise": 0.15e-3,
}
# Signal-dependent terms. They may be correlated, so their rms values add.
ALLOC_DETERMINISTIC = {
    "sampling switch distortion (issue #5)": 0.25e-3,
    "CDAC mismatch and reference settling (issue #3)": 0.25e-3,
    "comparator residual error (kickback, reset memory)": 0.10e-3,
}
COMPARATOR_NOISE_KEY = "comparator input-referred noise"
SIBLING_NOISE = 1.0e-3  # sg13cmos5l-comparator draft at 6934c0f

# Bit-trial timing (issue #4)
CLOCKS_PER_SAMPLE = 16  # sg13g2-sar-adc PR #5 schedule: 4 sample + 10 bit + 2
T_BIT = 1 / (FS * CLOCKS_PER_SAMPLE)
T_LOGIC = 0.5e-9  # controller and switch drivers, assumed
T_SETTLE = 3.0e-9  # CDAC settling, assumed (issues #3, #5)
T_CAPTURE = 0.3e-9  # decision capture setup and skew, assumed
T_WINDOW = T_BIT - T_LOGIC - T_SETTLE - T_CAPTURE
