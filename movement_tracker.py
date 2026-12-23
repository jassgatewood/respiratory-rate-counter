"""Follows patches of fur to measure how the chest moves.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import cv2
import numpy as np

MAXIMUM_PATCHES = 100  # most fur patches to follow at once
MINIMUM_PATCHES = 20  # fewer than this and the median can't be trusted
REFRESH_PATCHES = MAXIMUM_PATCHES / 2  # pick fresh patches below this many
PATCH_SIZE = (21, 21)  # pixels around each patch to match frame to frame
CORNER_QUALITY = 0.01  # keeps spots at least 1% as clear as the clearest one
PATCH_SPACING_PX = 10  # patches closer than this would track the same fur
MASK_ON = 255  # white in the mask means "look here"


def make_chest_mask(gray_frame, chest_box):
    """Makes a black picture with a white chest box, so only the box is used.

    Takes: gray_frame, a gray picture (for its size),
           chest_box, (left, top, width, height) in pixels.
    Returns: the mask, a picture the same size as gray_frame.
    """
    left, top, width, height = chest_box

    # Start all black, then make the chest box white
    chest_mask = np.zeros_like(gray_frame)
    chest_mask[top : top + height, left : left + width] = MASK_ON

    return chest_mask


def pick_fur_patches(gray_frame, chest_box):
    """Finds clear spots in the fur, inside the chest box only.

    Takes: gray_frame, a gray picture,
           chest_box, (left, top, width, height) in pixels.
    Returns: the spots' positions in pixels, or None if too few were found.
    """
    # Find clear spots, only inside the box
    fur_points = cv2.goodFeaturesToTrack(
        gray_frame,
        maxCorners=MAXIMUM_PATCHES,
        qualityLevel=CORNER_QUALITY,
        minDistance=PATCH_SPACING_PX,
        mask=make_chest_mask(gray_frame, chest_box),
    )

    # Too few spots means we can't trust it
    if fur_points is None or len(fur_points) < MINIMUM_PATCHES:
        return None

    return fur_points


def track_chest_movement(frames, chest_box):
    """Follows the fur from frame to frame and measures how far it moves up.

    Takes: frames, the pictures in order,
           chest_box, (left, top, width, height) in pixels.
    Returns: an array of how far the chest moved up each frame, in pixels,
             or None if the fur couldn't be followed.
    """
    previous_gray = None
    fur_points = None
    chest_moves = []

    for frame in frames:
        current_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # The first frame has nothing before it to compare to
        if previous_gray is None:
            fur_points = pick_fur_patches(current_gray, chest_box)
            if fur_points is None:
                return None
            previous_gray = current_gray
            continue

        # Find each patch of fur again in this frame
        new_points, was_found, match_error = cv2.calcOpticalFlowPyrLK(
            previous_gray, current_gray, fur_points, None, winSize=PATCH_SIZE
        )
        found = was_found.ravel() == 1
        if found.sum() < MINIMUM_PATCHES:
            return None

        # Rows count downward, so old minus new means the chest went up
        moved_up = fur_points[found, 0, 1] - new_points[found, 0, 1]
        chest_moves.append(np.median(moved_up))

        # Pick fresh patches once half of them are lost
        fur_points = new_points[found].reshape(-1, 1, 2)
        if len(fur_points) < REFRESH_PATCHES:
            fur_points = pick_fur_patches(current_gray, chest_box)
            if fur_points is None:
                return None

        # Remember this frame for next time
        previous_gray = current_gray

    return np.array(chest_moves)
