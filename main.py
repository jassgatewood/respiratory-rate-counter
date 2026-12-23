"""Runs every step, from the video to the breathing rate.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026

Measures a resting dog's respiratory rate from a video.
Run it with:  python main.py videos/billie_02.mp4
"""

import argparse
import sys
from pathlib import Path

import numpy as np

from breath_counter import answers_agree, chest_is_moving, count_breaths
from breathing_rate import find_breathing_rate, find_rate_by_hand
from chest_selector import can_open_window, select_chest
from hand_count import get_hand_count
from movement_tracker import track_chest_movement
from results_saver import ResultsSaver
from video_reader import get_first_frame, get_frame_step, get_video_details, read_frames
from waveform_filter import filter_waveform

# Video length
SETTLE_SECONDS = 15  # cut from the start so the dog and camera can settle
MEASURE_SECONDS = 60  # the minute that is measured
MINIMUM_SECONDS = SETTLE_SECONDS + MEASURE_SECONDS  # shortest usable video
MAXIMUM_SECONDS = 95  # longer videos are refused, to keep runs short

# Breathing range, in breaths per minute
LOWEST_RATE = 6  # leaves room for slow sleeping breathers
HIGHEST_RATE = 120  # fast, shallow breathing, but below most panting
CHECK_BY_HAND_RATE = 10  # rates under this get a "check by hand" message

# Breaths the two methods can differ by
ALLOWED_DIFFERENCE = 5

# Exit code that tells the terminal the program stopped on purpose
NO_READING_EXIT_CODE = 1


def refuse(message):
    """Prints why there is no reading and stops the program.

    Takes: message, the reason and what to fix (text).
    Returns: nothing. It exits.
    """
    print("No reading.", message)
    sys.exit(NO_READING_EXIT_CODE)


def read_command():
    """Reads the video name and optional box from the terminal.

    Takes: nothing.
    Returns: the parsed command, with .video (path) and .box (text or None).
    """
    command = argparse.ArgumentParser(description="Counts breaths in a video.")
    command.add_argument("video", help="the video file")
    command.add_argument("--box", help="left,top,width,height to skip drawing")
    return command.parse_args()


def check_video(frames_per_second, video_seconds):
    """Refuses videos that won't open or are the wrong length.

    Takes: frames_per_second (or None if the video wouldn't open),
           video_seconds, the length in seconds.
    Returns: nothing. It exits if the video can't be used.
    """
    if frames_per_second is None:
        refuse("The video would not open.")
    if video_seconds < MINIMUM_SECONDS:
        refuse("Video too short. Record about 85 seconds.")
    if video_seconds > MAXIMUM_SECONDS:
        refuse("Video too long. Keep it under 95 seconds.")


def get_chest_box(first_frame, typed_box):
    """Gets the chest box, either from the terminal or by drawing it.

    Takes: first_frame, the picture to draw on,
           typed_box, "left,top,width,height" in pixels, or None.
    Returns: (left, top, width, height) in pixels, or None if none was drawn.
    """
    if typed_box:
        return tuple(int(number) for number in typed_box.split(","))

    if not can_open_window():
        refuse(
            "A window can't open here. Type the box instead: "
            "--box left,top,width,height"
        )

    return select_chest(first_frame)


def main():
    """Runs every step, from opening the video to saving the pictures.

    Takes: nothing. It reads the terminal command.
    Returns: nothing. It prints the answers and saves files in results/.
    """
    command = read_command()

    # Open the video and check it
    frames_per_second, video_seconds = get_video_details(command.video)
    check_video(frames_per_second, video_seconds)
    used_frames_per_second = frames_per_second / get_frame_step(frames_per_second)

    # Draw the box on the chest
    first_frame = get_first_frame(command.video, SETTLE_SECONDS)
    if first_frame is None:
        refuse("Could not read a frame from the video.")
    chest_box = get_chest_box(first_frame, command.box)
    if chest_box is None:
        refuse("No box was drawn on the chest.")

    # Follow the fur, and keep a small copy of the video for counting
    results = ResultsSaver(
        Path("results") / Path(command.video).stem, chest_box, used_frames_per_second
    )
    results.save_chest_box(first_frame)

    print("Following the fur. A 4K video takes a few minutes.")
    frames = read_frames(command.video, SETTLE_SECONDS, MEASURE_SECONDS)
    chest_moves = track_chest_movement(results.watch(frames), chest_box)
    if chest_moves is None:
        refuse("Can't see the chest clearly. Add light.")

    # Build the wave and clean it
    chest_height = np.cumsum(chest_moves)
    clean_wave = filter_waveform(
        chest_height, used_frames_per_second, LOWEST_RATE, HIGHEST_RATE
    )

    # A still chest means no reading, not a rate
    if not chest_is_moving(clean_wave):
        refuse(
            "Almost no chest movement found. Check the patient, " "then check the box."
        )

    # Find the rate two ways and compare
    breath_peaks = count_breaths(clean_wave, used_frames_per_second, HIGHEST_RATE)
    breath_count = len(breath_peaks)
    fft_rate = find_breathing_rate(
        clean_wave, used_frames_per_second, LOWEST_RATE, HIGHEST_RATE
    )

    results.save_waveform(clean_wave, breath_peaks)
    if fft_rate is None:
        refuse("No clear breathing pattern found.")
    if not answers_agree(breath_count, fft_rate, ALLOWED_DIFFERENCE):
        refuse("The two counts don't agree. Try another video.")

    # Count by eye before seeing the answer
    hand_count = get_hand_count(results.count_video_path)

    # Show every answer
    rate_by_hand = find_rate_by_hand(
        clean_wave, used_frames_per_second, LOWEST_RATE, HIGHEST_RATE
    )
    print()
    print("Your count:      ", hand_count)
    print("Program:         ", breath_count, "breaths per minute")
    print("FFT check:       ", round(fft_rate))
    print("FFT done by loop:", rate_by_hand)
    if breath_count < CHECK_BY_HAND_RATE:
        print("Rate is under 10. Check by hand.")

    # Save the pictures that show the steps
    results.save_fft(clean_wave, LOWEST_RATE, HIGHEST_RATE)
    results.save_pixel_change(clean_wave, breath_peaks)
    results.save_breath_video(clean_wave, breath_peaks)
    print("Pictures and videos saved in", results.folder)


if __name__ == "__main__":
    main()
