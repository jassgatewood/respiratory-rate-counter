"""Saves a picture or video of every step.

Respiratory Rate Counter
Author:  Jass Gatewood, CVT
Contact: jass.gatewood@gmail.com
Website: jassgatewood.com
Created: December 2026
"""

import cv2
import numpy as np

from waveform_plot import save_fft_picture, save_waveform_picture

# Sizes of the saved videos
SMALL_WIDTH_PX = 960  # the counting video is shrunk to this width
WAVE_HEIGHT_PX = 160  # dark strip under the video where the wave is drawn
VIDEO_CODEC = "mp4v"  # plays in most video players

# The chest box picture
BOX_LINE_PX = 6  # thick enough to see on a 1080p frame

# The zoomed-in fur picture
CLOSE_UP_SIZE_PX = 25  # side of the square cut out around one fur patch
CLOSE_UP_ZOOM = 16  # each pixel becomes a 16 x 16 block, so single pixels show
CLOSE_UP_CANDIDATES = 40  # fur spots to try before keeping the clearest one
CORNER_QUALITY = 0.01  # same as movement_tracker.py
PATCH_SPACING_PX = 10  # same as movement_tracker.py
PATCH_SIZE = (21, 21)  # same as movement_tracker.py
PIXEL_CENTRE = 0.5  # moves a mark from a pixel's corner to its middle
MARK_RADIUS_PX = 14  # circle around the fur patch
MARK_LINE_PX = 3  # line width of the circle and arrow
ARROW_TIP_SHARE = 0.3  # arrow head length, as a share of the arrow
GAP_WIDTH_PX = 24  # white gap between the before and after squares
WHITE_LEVEL = 255  # the brightest value a pixel can have

# The breath count video
WAVE_MARGIN_PX = 10  # space at the left and right ends of the wave
WAVE_BOTTOM_PX = 140  # lowest point of the wave, below the top of the strip
WAVE_SWING_PX = 110  # how tall the wave is drawn, from lowest to highest
WAVE_LINE_PX = 2
PEAK_DOT_RADIUS_PX = 4  # red dot on each breath
COUNT_PLACE_PX = (24, 110)  # left, bottom of the breath count number
COUNT_SIZE = 4  # OpenCV font scale for the count
COUNT_OUTLINE_PX = 18  # dark under-layer so the count reads on any fur
COUNT_LINE_PX = 8  # white layer on top

# Colors are blue, green, red
ORANGE = (77, 122, 255)
GREEN = (127, 209, 52)
RED = (94, 107, 255)
WHITE = (255, 255, 255)
DARK = (26, 23, 19)


def to_close_up_place(column, row, square_left, square_top):
    """Turns a spot in the full chest photo into a spot in the zoomed square.

    Takes: column and row of the spot in the chest photo, in pixels,
           square_left and square_top, where the square was cut, in pixels.
    Returns: (column, row) in the zoomed square, in pixels.
    """
    zoomed_column = (column - square_left + PIXEL_CENTRE) * CLOSE_UP_ZOOM
    zoomed_row = (row - square_top + PIXEL_CENTRE) * CLOSE_UP_ZOOM
    return int(zoomed_column), int(zoomed_row)


class ResultsSaver:
    """Keeps what each picture needs and saves them into one folder."""

    def __init__(self, folder, chest_box, frames_per_second):
        """Makes the results folder.

        Takes: folder, where to save,
               chest_box, (left, top, width, height) in pixels,
               frames_per_second of the measured frames.
        """
        self.folder = folder
        self.folder.mkdir(parents=True, exist_ok=True)
        self.count_video_path = self.folder / "count_yourself.mp4"

        self.chest_box = chest_box
        self.frames_per_second = frames_per_second
        self.chest_photos = []

    def save_chest_box(self, first_frame):
        """Saves the first frame with the chest box drawn on it.

        Takes: first_frame, the picture.
        Returns: nothing. It saves chest_box.png.
        """
        left, top, width, height = self.chest_box
        picture = first_frame.copy()
        cv2.rectangle(
            picture, (left, top), (left + width, top + height), ORANGE, BOX_LINE_PX
        )
        cv2.imwrite(str(self.folder / "chest_box.png"), picture)

    def make_video(self, path, width, height):
        """Opens a new video file to write frames into.

        Takes: path of the file, width and height in pixels.
        Returns: the OpenCV video writer.
        """
        return cv2.VideoWriter(
            str(path),
            cv2.VideoWriter_fourcc(*VIDEO_CODEC),
            self.frames_per_second,
            (width, height),
        )

    def watch(self, frames):
        """Passes each frame along, and keeps what the pictures need.

        Takes: frames, the measured pictures in order.
        Returns: a generator of the same frames, unchanged. While it runs it
                 writes count_yourself.mp4 and keeps a gray chest photo per frame.
        """
        left, top, width, height = self.chest_box
        small_video = None

        for frame in frames:

            # Shrink the frame for the counting video
            small_height = round(frame.shape[0] * SMALL_WIDTH_PX / frame.shape[1])
            small_height += small_height % 2  # video sizes must be even
            if small_video is None:
                small_video = self.make_video(
                    self.count_video_path, SMALL_WIDTH_PX, small_height
                )
            small_video.write(
                cv2.resize(
                    frame,
                    (SMALL_WIDTH_PX, small_height),
                    interpolation=cv2.INTER_AREA,
                )
            )

            # Keep a gray copy of the chest for the zoomed-in picture
            chest_photo = frame[top : top + height, left : left + width]
            self.chest_photos.append(cv2.cvtColor(chest_photo, cv2.COLOR_BGR2GRAY))
            yield frame

        if small_video is not None:
            small_video.release()

    def save_waveform(self, clean_wave, breath_peaks):
        """Saves the waveform picture and its numbers.

        Takes: clean_wave, the filtered chest position, in pixels,
               breath_peaks, the frame number of each breath.
        Returns: nothing. It saves waveform.png and waveform.csv.
        """
        save_waveform_picture(
            clean_wave,
            breath_peaks,
            self.frames_per_second,
            self.folder / "waveform.png",
        )

        # Save the numbers too
        is_peak = np.zeros(len(clean_wave), dtype=int)
        is_peak[breath_peaks] = 1
        seconds = np.arange(len(clean_wave)) / self.frames_per_second
        np.savetxt(
            self.folder / "waveform.csv",
            np.column_stack([seconds, clean_wave, is_peak]),
            delimiter=",",
            fmt=["%.3f", "%.3f", "%d"],
            comments="",
            header="seconds,chest_height_pixels,breath_peak",
        )

    def save_fft(self, clean_wave, lowest_rate, highest_rate):
        """Saves the FFT bar chart.

        Takes: clean_wave, the filtered chest position, in pixels,
               lowest_rate and highest_rate, in breaths per minute.
        Returns: nothing. It saves fft.png.
        """
        save_fft_picture(
            clean_wave,
            self.frames_per_second,
            lowest_rate,
            highest_rate,
            self.folder / "fft.png",
        )

    def save_pixel_change(self, clean_wave, breath_peaks):
        """Shows one patch of fur before and after the chest rises.

        Takes: clean_wave, the filtered chest position, in pixels,
               breath_peaks, the frame number of each breath.
        Returns: nothing. It saves pixel_change.png.
        """
        # Use one whole rise: from the low point up to the next peak
        middle = len(breath_peaks) // 2
        last_peak, this_peak = breath_peaks[middle - 1], breath_peaks[middle]
        low_point = last_peak + np.argmin(clean_wave[last_peak:this_peak])
        before = self.chest_photos[low_point]
        after = self.chest_photos[this_peak]

        # Pick the clearest patch that is not at the edge of the box
        edge = CLOSE_UP_SIZE_PX
        mask = np.zeros_like(before)
        mask[edge:-edge, edge:-edge] = WHITE_LEVEL
        corners = cv2.goodFeaturesToTrack(
            before, CLOSE_UP_CANDIDATES, CORNER_QUALITY, PATCH_SPACING_PX, mask=mask
        )
        if corners is None:
            return

        # Find those patches again after the rise
        moved, was_found, match_error = cv2.calcOpticalFlowPyrLK(
            before, after, corners, None, winSize=PATCH_SIZE
        )
        found = was_found.ravel() == 1
        if not found.any():
            return
        match_error = np.where(found, match_error.ravel(), np.inf)
        best = np.argmin(match_error)
        old_column, old_row = corners[best, 0]
        new_column, new_row = moved[best, 0]

        # Cut the same square out of both photos and zoom in
        half = CLOSE_UP_SIZE_PX // 2
        top, left = int(old_row) - half, int(old_column) - half
        panels = []
        for photo in (before, after):
            square = photo[top : top + CLOSE_UP_SIZE_PX, left : left + CLOSE_UP_SIZE_PX]
            large = cv2.resize(
                square,
                None,
                fx=CLOSE_UP_ZOOM,
                fy=CLOSE_UP_ZOOM,
                interpolation=cv2.INTER_NEAREST,
            )
            panels.append(cv2.cvtColor(large, cv2.COLOR_GRAY2BGR))

        # Circle the fur in both, and draw an arrow showing how it moved
        old_place = to_close_up_place(old_column, old_row, left, top)
        new_place = to_close_up_place(new_column, new_row, left, top)
        cv2.circle(panels[0], old_place, MARK_RADIUS_PX, ORANGE, MARK_LINE_PX)
        cv2.circle(panels[1], new_place, MARK_RADIUS_PX, ORANGE, MARK_LINE_PX)
        cv2.arrowedLine(
            panels[1],
            old_place,
            new_place,
            GREEN,
            MARK_LINE_PX,
            tipLength=ARROW_TIP_SHARE,
        )

        # Put the two squares side by side with a white gap
        gap = np.full(
            (panels[0].shape[0], GAP_WIDTH_PX, 3), WHITE_LEVEL, dtype=np.uint8
        )
        cv2.imwrite(
            str(self.folder / "pixel_change.png"),
            np.hstack([panels[0], gap, panels[1]]),
        )

    def save_breath_video(self, clean_wave, breath_peaks):
        """Makes the same minute, with the wave moving and the count going up.

        Takes: clean_wave, the filtered chest position, in pixels,
               breath_peaks, the frame number of each breath.
        Returns: nothing. It saves breath_count.mp4.
        """
        video = cv2.VideoCapture(str(self.count_video_path))
        width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))
        breath_video = self.make_video(
            self.folder / "breath_count.mp4", width, height + WAVE_HEIGHT_PX
        )

        # Work out where every point of the wave goes
        columns = np.linspace(WAVE_MARGIN_PX, width - WAVE_MARGIN_PX, len(clean_wave))
        swing = clean_wave.max() - clean_wave.min()
        rows = (
            height
            + WAVE_BOTTOM_PX
            - WAVE_SWING_PX * (clean_wave - clean_wave.min()) / swing
        )
        points = np.column_stack([columns, rows]).astype(np.int32)

        for frame_number in range(len(clean_wave)):
            frame_was_read, frame = video.read()
            if not frame_was_read:
                break

            # Video on top, dark strip with the wave so far underneath
            picture = np.full((height + WAVE_HEIGHT_PX, width, 3), DARK, dtype=np.uint8)
            picture[:height] = frame
            cv2.polylines(
                picture,
                [points[: frame_number + 1]],
                False,
                GREEN,
                WAVE_LINE_PX,
                cv2.LINE_AA,
            )

            # Mark each breath so far and show the running count
            peaks_so_far = breath_peaks[breath_peaks <= frame_number]
            for peak in peaks_so_far:
                peak_place = tuple(int(place) for place in points[peak])
                cv2.circle(
                    picture,
                    peak_place,
                    PEAK_DOT_RADIUS_PX,
                    RED,
                    cv2.FILLED,
                    cv2.LINE_AA,
                )
            count_text = str(len(peaks_so_far))
            font = cv2.FONT_HERSHEY_SIMPLEX
            cv2.putText(
                picture,
                count_text,
                COUNT_PLACE_PX,
                font,
                COUNT_SIZE,
                DARK,
                COUNT_OUTLINE_PX,
                cv2.LINE_AA,
            )
            cv2.putText(
                picture,
                count_text,
                COUNT_PLACE_PX,
                font,
                COUNT_SIZE,
                WHITE,
                COUNT_LINE_PX,
                cv2.LINE_AA,
            )
            breath_video.write(picture)

        video.release()
        breath_video.release()
