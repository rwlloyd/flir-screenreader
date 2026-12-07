"""Estimate a pixel temperature from a rendered FLIR image's colour bar.

Calibrated for the supplied 640x480 example image. This estimates temperature
from displayed colours; it does not recover radiometric sensor data.
"""

import argparse
import tkinter as tk
from tkinter import filedialog

import cv2
import numpy as np

# Calibration for the supplied image (reference size 640x480).
REFERENCE_WIDTH = 640
REFERENCE_HEIGHT = 480
BAR_X1, BAR_X2 = 78, 83
BAR_Y1, BAR_Y2 = 64, 415
HOT_TEMP_C = 38.3
COLD_TEMP_C = 21.6


def choose_image():
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(
        title="Choose a FLIR image",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff"),
                   ("All files", "*.*")],
    )
    root.destroy()
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="?", help="image file; omit to choose one")
    args = parser.parse_args()
    image_path = args.image or choose_image()
    if not image_path:
        raise SystemExit("No image selected.")

    image = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"Could not open image: {image_path}")

    height, width = image.shape[:2]
    sx, sy = width / REFERENCE_WIDTH, height / REFERENCE_HEIGHT
    x1, x2 = round(BAR_X1 * sx), round(BAR_X2 * sx)
    y1, y2 = round(BAR_Y1 * sy), round(BAR_Y2 * sy)
    if x2 <= x1 or y2 <= y1 or x2 > width or y2 > height:
        raise SystemExit("Image size or colour-bar calibration is invalid.")

    palette = np.median(image[y1:y2 + 1, x1:x2], axis=1).astype(np.float32)
    palette_y = np.arange(y1, y2 + 1, dtype=np.float32)
    base = image.copy()
    window = "FLIR temperature estimate"  # keep ASCII: OpenCV/Qt fails on non-ASCII names

    def on_mouse(event, x, y, flags, userdata):
        if event != cv2.EVENT_MOUSEMOVE or x < 0 or y < 0 or x >= width or y >= height:
            return
        pixel = image[y, x].astype(np.float32)
        distances = np.sum((palette - pixel) ** 2, axis=1)
        nearest = int(np.argmin(distances))
        fraction = (palette_y[nearest] - y1) / max(1, y2 - y1)
        temperature = HOT_TEMP_C + fraction * (COLD_TEMP_C - HOT_TEMP_C)

        display = base.copy()
        cv2.drawMarker(display, (x, y), (255, 255, 255), cv2.MARKER_CROSS, 13, 1)
        label = f"x={x}, y={y}: approx. {temperature:.1f} C"
        cv2.rectangle(display, (5, 5), (min(width - 1, 335), 34), (20, 20, 20), -1)
        cv2.putText(display, label, (11, 26), cv2.FONT_HERSHEY_SIMPLEX,
                    0.58, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.imshow(window, display)

    # Create and show the window before registering the callback.
    cv2.namedWindow(window, cv2.WINDOW_AUTOSIZE)
    cv2.imshow(window, base)
    cv2.waitKey(1)
    cv2.setMouseCallback(window, on_mouse)

    print("Move the mouse over the image to see an estimated temperature. Press Q or Esc to quit.")
    while True:
        key = cv2.waitKey(20) & 0xFF
        if key in (ord("q"), 27):
            break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
