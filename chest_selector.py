"""Lets the user draw a box on the chest.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import os
import sys

import cv2

WINDOW_TITLE = "Drag a box on the chest, then press Enter"
WINDOW_WIDTH_PX = 1280  # starting window size, small enough for a laptop
WINDOW_HEIGHT_PX = 720  # keeps the 16:9 shape of a sideways phone video


def can_open_window():
    """Checks whether there is a screen to show a window on.

    Takes: nothing.
    Returns: True if a window can open, False if not.
    """
    # Ubuntu needs a screen to draw on
    if not sys.platform.startswith("linux"):
        return True

    return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))


def select_chest(first_frame):
    """Shows the first frame and lets the user drag a box on the chest.

    Takes: first_frame, the picture to draw on.
    Returns: (left, top, width, height) in pixels, or None if no box was drawn.
    """
    # Show the photo and let the user drag a box
    cv2.namedWindow(WINDOW_TITLE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_TITLE, WINDOW_WIDTH_PX, WINDOW_HEIGHT_PX)
    chest_box = cv2.selectROI(WINDOW_TITLE, first_frame)
    cv2.destroyAllWindows()

    # Make sure a box was really drawn
    left, top, width, height = chest_box
    if width == 0 or height == 0:
        return None

    return left, top, width, height
