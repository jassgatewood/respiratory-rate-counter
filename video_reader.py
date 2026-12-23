"""Opens the video and hands back its frames.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import cv2

LARGEST_SIDE_PX = 1920  # frames wider than 1080p are shrunk, to save time
SHRINK_FACTOR = 0.5  # halves each side, so 4K becomes 1080p
TARGET_FRAMES_PER_SECOND = 30  # plenty for breathing; 60 fps uses every 2nd frame
FIRST_FRAME_SECONDS = 1  # read only a moment of video to get one frame


def get_video_details(video_path):
    """Opens the video and reads its speed and length.

    Takes: video_path, the video file.
    Returns: (frames_per_second, video_seconds), or (None, None) if it won't open.
    """
    # Try to open the video
    video = cv2.VideoCapture(video_path)
    if not video.isOpened():
        return None, None

    # Ask the video about itself
    frames_per_second = video.get(cv2.CAP_PROP_FPS)
    total_frames = video.get(cv2.CAP_PROP_FRAME_COUNT)
    video.release()

    # Make sure the numbers are real
    if frames_per_second <= 0 or total_frames <= 0:
        return None, None

    return frames_per_second, total_frames / frames_per_second


def get_frame_step(frames_per_second):
    """Works out how many frames to step over so about 30 per second are used.

    Takes: frames_per_second of the video.
    Returns: the step, a whole number (1 means use every frame).
    """
    # A 60 fps video gives 2, so every 2nd frame is used
    return max(1, round(frames_per_second / TARGET_FRAMES_PER_SECOND))


def shrink_if_large(frame):
    """Halves a frame's size if it is bigger than 1080p.

    Takes: frame, one picture.
    Returns: the same picture, shrunk if it was large.
    """
    height, width = frame.shape[:2]

    if max(height, width) > LARGEST_SIDE_PX:
        frame = cv2.resize(
            frame,
            None,
            fx=SHRINK_FACTOR,
            fy=SHRINK_FACTOR,
            interpolation=cv2.INTER_AREA,
        )

    return frame


def read_frames(video_path, settle_seconds, measure_seconds):
    """Hands back one frame at a time, only from the measured minute.

    Takes: video_path, the video file,
           settle_seconds to skip at the start,
           measure_seconds to read after that.
    Returns: a generator of frames (pictures), shrunk if large.
    """
    video = cv2.VideoCapture(video_path)
    frames_per_second = video.get(cv2.CAP_PROP_FPS)
    frame_step = get_frame_step(frames_per_second)

    # Skip the settling time
    start_frame = int(settle_seconds * frames_per_second)
    frames_to_read = int(measure_seconds * frames_per_second)
    video.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    for frame_number in range(frames_to_read):

        # grab() moves ahead one frame without doing the slow work
        if not video.grab():
            break

        # Skip the extra frames in a 60 fps video
        if frame_number % frame_step != 0:
            continue

        frame_was_read, frame = video.retrieve()
        if not frame_was_read:
            break

        yield shrink_if_large(frame)

    video.release()


def get_first_frame(video_path, settle_seconds):
    """Reads the first frame after the settling time, for drawing the box.

    Takes: video_path, the video file,
           settle_seconds to skip at the start.
    Returns: one frame (picture), or None if nothing could be read.
    """
    for frame in read_frames(video_path, settle_seconds, FIRST_FRAME_SECONDS):
        return frame

    return None
