"""Every number the error budget and the converter model share.

The allocations and timing assumptions are provisional. Voltages
are differential and in volts, times in seconds. spec/error-budget.md is
generated from this file by budget.py.
"""

BITS = 10
VREF = 1.08  # VREF = VDD at the minimum supply, where the LSB and signal are smallest
FULL_SCALE = 2 * VREF  # differential input spans -VREF .. +VREF
LSB = FULL_SCALE / 2**BITS

# Converter targets (spec/target-spec.md, proposed)
FS = 10e6
SNDR_DB = 56.0  # near Nyquist, ENOB >= 9.0 bit
SFDR_DB = 66.0

# Test tone
TONE_DBFS = -1.0
AMPLITUDE = VREF * 10 ** (TONE_DBFS / 20)  # peak differential
RECORD = 4096
CYCLES = 2047  # odd, so coprime with RECORD; fin = CYCLES / RECORD * FS

# Sampling noise inputs
BOLTZMANN = 1.380649e-23
TEMP_MAX_K = 398.15
C_SIDE_MIN = 1e-12  # smallest array per side assumed (issue #3)
CLOCK_JITTER = 10e-12  # rms, zero-mean random aperture error independent of tone and converter

# Comparator pins to converter input (issue #3). Allocations here are at the
# converter input; a bound at the pins is the allocation divided by INPUT_REFERRAL.
C_IN_MAX = 100e-15  # comparator input capacitance per pin (requirement R9)
# DR-0003 segmented array, sim/cdac-settling record 20261228-235122-59bb08b
# (model capacitance; routing not counted).
C_TOP = 10.15312e-12  # cin_top_segmented: load at one comparator pin
ARRAY_TRANSFER = 0.851827  # atten_segmented: input to top plate, before C_IN
INPUT_REFERRAL = (C_TOP + C_IN_MAX) / (ARRAY_TRANSFER * C_TOP)
COMPARATOR_OFFSET = 15e-3  # |mean| + 3 sigma, share of the spec offset row

# Allocations, rms. Independent random terms combine as root-sum-square.
ALLOC_RANDOM = {
    "sampling (kT/C and clock jitter)": 0.25e-3,
    "comparator input-referred noise": 0.50e-3,
    "reference noise": 0.15e-3,
}
# Signal-dependent terms. They may be correlated, so their rms values add.
CDAC_KEY = "CDAC mismatch and reference settling"
ALLOC_DETERMINISTIC = {
    "sampling switch distortion (issue #5)": 0.25e-3,
    CDAC_KEY: 0.25e-3,
    "comparator residual error (kickback, reset memory)": 0.10e-3,
}
# DR-0005 drive5 at VREF = 1.0 V: worst 3.125 ns corner RMS rounded up.
# The proposed split still needs qualification at VREF = VDD (#28).
REFERENCE_SETTLING_ALLOWANCE = 0.0568e-3
MISMATCH_ALLOWANCE = ALLOC_DETERMINISTIC[CDAC_KEY] - REFERENCE_SETTLING_ALLOWANCE
COMPARATOR_NOISE_KEY = "comparator input-referred noise"
COMPARATOR_RESIDUAL_KEY = "comparator residual error (kickback, reset memory)"
SIBLING_NOISE = 1.0e-3  # sg13cmos5l-comparator draft at 6934c0f

# Bit-trial timing (issue #4)
CLOCKS_PER_SAMPLE = 16  # sg13g2-sar-adc PR #5 schedule: 4 sample + 10 bit + 2
T_BIT = 1 / (FS * CLOCKS_PER_SAMPLE)
T_STROBE = 3.125e-9  # comparator strobe after the launching edge (DR-0002)
# Latest cmp arrival with zero slow-corner setup slack at 6.25 ns: -0.156 ns at
# 5.575 ns, flow/records/20261228-dbcd809 (pinned 13-clock controller).
T_ARRIVAL_MAX = 5.575e-9 - 0.156e-9
T_WINDOW = T_ARRIVAL_MAX - T_STROBE  # decision plus CLK and output routing
