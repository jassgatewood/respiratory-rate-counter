"""Draws the wave and the FFT as pictures.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import matplotlib

matplotlib.use("Agg")  # draw to files only, so no window is needed
import matplotlib.pyplot as plt
import numpy as np

TEAL = "#1f7a74"
RED = "#c93a3a"
GRAY = "#9fb8b4"

WAVEFORM_SIZE_INCHES = (12, 3.2)  # wide and short, like a monitor strip
FFT_SIZE_INCHES = (8, 3.6)
PICTURE_DOTS_PER_INCH = 150  # sharp enough for the website
BAR_WIDTH = 0.8  # breaths per minute; leaves a small gap between bars
SECONDS_PER_MINUTE = 60


def save_waveform_picture(clean_wave, breath_peaks, frames_per_second, path):
    """Draws the chest wave with a red mark on each breath.

    Takes: clean_wave, the filtered chest position, in pixels,
           breath_peaks, the frame number of each breath,
           frames_per_second of the wave, path to save to.
    Returns: nothing. It saves the picture.
    """
    seconds = np.arange(len(clean_wave)) / frames_per_second

    figure, axes = plt.subplots(figsize=WAVEFORM_SIZE_INCHES)
    axes.plot(seconds, clean_wave, color=TEAL)
    axes.plot(seconds[breath_peaks], clean_wave[breath_peaks], "v", color=RED)

    axes.set_title(f"{len(breath_peaks)} breaths in one minute")
    axes.set_xlabel("Seconds")
    axes.set_ylabel("Chest height (pixels)")
    axes.spines[["top", "right"]].set_visible(False)

    figure.tight_layout()
    figure.savefig(path, dpi=PICTURE_DOTS_PER_INCH)
    plt.close(figure)


def save_fft_picture(clean_wave, frames_per_second, lowest_rate, highest_rate, path):
    """Draws how strong each breathing speed is, with the winner in red.

    Takes: clean_wave, the filtered chest position, in pixels,
           frames_per_second of the wave,
           lowest_rate and highest_rate, in breaths per minute,
           path to save to.
    Returns: nothing. It saves the picture.
    """
    strengths = np.abs(np.fft.rfft(clean_wave)) ** 2
    speeds = (
        np.fft.rfftfreq(len(clean_wave), 1 / frames_per_second) * SECONDS_PER_MINUTE
    )

    in_range = (speeds >= lowest_rate) & (speeds <= highest_rate)
    strengths = strengths[in_range]
    speeds = speeds[in_range]
    winner = np.argmax(strengths)

    figure, axes = plt.subplots(figsize=FFT_SIZE_INCHES)
    bars = axes.bar(speeds, strengths, width=BAR_WIDTH, color=GRAY)
    bars[winner].set_color(RED)

    axes.set_title(f"Strongest speed: {speeds[winner]:.0f} breaths per minute")
    axes.set_xlabel("Breaths per minute")
    axes.set_ylabel("Strength")
    axes.set_yticks([])
    axes.spines[["top", "right"]].set_visible(False)

    figure.tight_layout()
    figure.savefig(path, dpi=PICTURE_DOTS_PER_INCH)
    plt.close(figure)
