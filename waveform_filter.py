"""Cleans the wave so only breathing speeds are left.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

from scipy.signal import butter, sosfiltfilt

FILTER_STRENGTH = 2  # filter order: steep enough, without ringing
SECONDS_PER_MINUTE = 60


def filter_waveform(chest_height, frames_per_second, lowest_rate, highest_rate):
    """Keeps only movement between the lowest and highest breathing rates.

    Takes: chest_height, the chest position each frame, in pixels,
           frames_per_second of the wave,
           lowest_rate and highest_rate, in breaths per minute.
    Returns: the cleaned wave, in pixels, the same length as chest_height.
    """
    # Turn breaths per minute into breaths per second
    lowest_frequency = lowest_rate / SECONDS_PER_MINUTE
    highest_frequency = highest_rate / SECONDS_PER_MINUTE

    # Build the band-pass filter
    band_pass = butter(
        FILTER_STRENGTH,
        [lowest_frequency, highest_frequency],
        btype="bandpass",
        fs=frames_per_second,
        output="sos",
    )

    # Run it forward and backward so the peaks don't shift in time
    return sosfiltfilt(band_pass, chest_height)
