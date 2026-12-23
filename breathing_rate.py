"""Finds the breathing rate two ways: with the FFT, and with a loop.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import math

import numpy as np

NEARBY_RATES = 8  # breaths per minute either side of the winner that count as its group
SMALLEST_SHARE = 0.5  # the group must hold at least half of all the movement
SECONDS_PER_MINUTE = 60


def find_breathing_rate(clean_wave, frames_per_second, lowest_rate, highest_rate):
    """Finds the strongest breathing speed with NumPy's FFT.

    Takes: clean_wave, the filtered chest position, in pixels,
           frames_per_second of the wave,
           lowest_rate and highest_rate, in breaths per minute.
    Returns: the rate in breaths per minute, or None if no speed stands out.
    """
    # How strong is each speed?
    strengths = np.abs(np.fft.rfft(clean_wave)) ** 2
    speeds = (
        np.fft.rfftfreq(len(clean_wave), 1 / frames_per_second) * SECONDS_PER_MINUTE
    )

    # Keep only breathing speeds
    in_range = (speeds >= lowest_rate) & (speeds <= highest_rate)
    strengths = strengths[in_range]
    speeds = speeds[in_range]

    # Find the tallest bar
    best_rate = speeds[np.argmax(strengths)]

    # How much of the movement belongs to the group around it?
    in_group = np.abs(speeds - best_rate) <= NEARBY_RATES
    group_share = strengths[in_group].sum() / strengths.sum()

    # No clear group means no clear breathing
    if group_share < SMALLEST_SHARE:
        return None

    return best_rate


def score_speed(clean_wave, frames_per_second, breaths_per_minute):
    """Guesses a speed, multiplies it by the real wave, and adds it all up.

    Takes: clean_wave, the filtered chest position, in pixels,
           frames_per_second of the wave,
           breaths_per_minute, the speed to test.
    Returns: the score; bigger means the wave matches that speed better.
    """
    sine_total = 0
    cosine_total = 0

    # Go through every reading
    for frame_number, chest_height in enumerate(clean_wave):
        seconds = frame_number / frames_per_second
        angle = 2 * math.pi * (breaths_per_minute / SECONDS_PER_MINUTE) * seconds

        # Multiply the dog by the guess and add it to the total
        sine_total += chest_height * math.sin(angle)
        cosine_total += chest_height * math.cos(angle)

    # Combine both totals into one score
    return math.sqrt(sine_total**2 + cosine_total**2)


def find_rate_by_hand(clean_wave, frames_per_second, lowest_rate, highest_rate):
    """The same idea as the FFT, written out with loops.

    Takes: clean_wave, the filtered chest position, in pixels,
           frames_per_second of the wave,
           lowest_rate and highest_rate, in breaths per minute.
    Returns: the best-scoring rate, a whole number of breaths per minute.
    """
    best_rate = 0
    best_score = 0

    # Try every speed and keep the best match
    for rate in range(lowest_rate, highest_rate + 1):
        score = score_speed(clean_wave, frames_per_second, rate)

        if score > best_score:
            best_score = score
            best_rate = rate

    return best_rate
