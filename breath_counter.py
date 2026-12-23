"""Counts breaths by finding the top of each wave, and checks the answer.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import numpy as np
from scipy.signal import find_peaks

PEAK_SIZE = 0.5  # a breath must stand out by half the wave's usual swing
SMALLEST_SWING = 0.15  # pixels; video noise on a still floor is about 0.05
SECONDS_PER_MINUTE = 60


def chest_is_moving(clean_wave):
    """Checks that the chest moves more than video noise would.

    Takes: clean_wave, the filtered chest position, in pixels.
    Returns: True if it moves enough to count, False if not.
    """
    # Video noise on a still floor swings about 0.05 pixels
    return np.std(clean_wave) >= SMALLEST_SWING


def count_breaths(clean_wave, frames_per_second, highest_rate):
    """Finds the top of every breath in the wave.

    Takes: clean_wave, the filtered chest position, in pixels,
           frames_per_second of the wave,
           highest_rate, in breaths per minute.
    Returns: the frame number of each breath's peak.
    """
    # Fewest frames allowed between two breaths
    shortest_gap = frames_per_second * SECONDS_PER_MINUTE / highest_rate

    # A real breath has to stand out this much
    smallest_peak = PEAK_SIZE * np.std(clean_wave)

    # Find the top of every breath
    breath_peaks, peak_details = find_peaks(
        clean_wave, distance=shortest_gap, prominence=smallest_peak
    )

    return breath_peaks


def answers_agree(breath_count, fft_rate, allowed_difference):
    """Checks that the peak count and the FFT are close enough.

    Takes: breath_count and fft_rate, in breaths per minute,
           allowed_difference, in breaths.
    Returns: True if they agree, False if not.
    """
    difference = abs(breath_count - fft_rate)

    return difference <= allowed_difference
