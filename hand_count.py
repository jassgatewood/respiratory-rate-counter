"""Plays the measured minute so the user can count before seeing the answer.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import time

import cv2

from chest_selector import can_open_window

WINDOW_TITLE = "Count each time the chest rises"
COUNTDOWN_SECONDS = 3  # time to get ready before the minute starts
MILLISECONDS_PER_SECOND = 1000
SHORTEST_WAIT_MS = 1  # waitKey(0) would wait forever, so never go below 1

# How the words on the video look
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
TEXT_PLACE_PX = (24, 60)  # left, top of the words, near the top-left corner
TEXT_SIZE = 1.6  # OpenCV font scale, big enough to read on a 4K frame
OUTLINE_THICKNESS_PX = 8  # thick black under-layer for the outline
TEXT_THICKNESS_PX = 3  # thinner white layer on top


def write_on_frame(frame, message):
    """Writes white words with a black outline in the top-left corner.

    Takes: frame, the picture to write on (changed in place),
           message, the words to write.
    Returns: nothing.
    """
    # A black outline keeps the words readable on any background
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(
        frame, message, TEXT_PLACE_PX, font, TEXT_SIZE, BLACK, OUTLINE_THICKNESS_PX
    )
    cv2.putText(
        frame, message, TEXT_PLACE_PX, font, TEXT_SIZE, WHITE, TEXT_THICKNESS_PX
    )


def play_video(count_video_path):
    """Plays the clip at normal speed with a countdown and a seconds timer.

    Takes: count_video_path, the video to play.
    Returns: nothing.
    """
    video = cv2.VideoCapture(str(count_video_path))
    frames_per_second = video.get(cv2.CAP_PROP_FPS)
    frame_was_read, frame = video.read()

    # 3, 2, 1
    for seconds_left in range(COUNTDOWN_SECONDS, 0, -1):
        countdown_frame = frame.copy()
        write_on_frame(countdown_frame, f"Starting in {seconds_left}")
        cv2.imshow(WINDOW_TITLE, countdown_frame)
        cv2.waitKey(MILLISECONDS_PER_SECOND)

    # Play at normal speed with a timer
    start_time = time.time()
    frame_number = 0
    while frame_was_read:
        video_seconds = frame_number / frames_per_second
        write_on_frame(frame, f"{int(video_seconds)} s")
        cv2.imshow(WINDOW_TITLE, frame)

        # Wait until this frame's real time, so slow computers don't slow the clip
        wait_seconds = start_time + video_seconds - time.time()
        wait_ms = int(wait_seconds * MILLISECONDS_PER_SECOND)
        cv2.waitKey(max(SHORTEST_WAIT_MS, wait_ms))

        frame_was_read, frame = video.read()
        frame_number += 1

    video.release()
    cv2.destroyAllWindows()


def ask_for_count():
    """Asks the user how many breaths they counted, until they type a number.

    Takes: nothing.
    Returns: the count, a whole number of breaths.
    """
    while True:
        answer = input("How many breaths did you count? ").strip()
        if answer.isdigit():
            return int(answer)
        print("Type a whole number.")


def get_hand_count(count_video_path):
    """Plays the clip, or says where it is, then asks for the hand count.

    Takes: count_video_path, the video to count from.
    Returns: the count, a whole number of breaths.
    """
    print("Your turn first. Count each time the chest rises.")

    if can_open_window():
        play_video(count_video_path)
    else:
        print("A video window could not open.")
        print("Open this file yourself and count:", count_video_path)

    return ask_for_count()
