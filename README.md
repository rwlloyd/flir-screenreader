# FLIR screenreader

Estimates per-pixel temperature from a *rendered* FLIR thermal image by matching
pixel colours to the on-screen colour bar. No radiometric data is used, so results
are approximate (affected by compression, overlays, palette changes and
auto-rescaling).

## Usage

```
pip install -r requirements.txt
python3 flir_hover_temperature.py flir-test.jpg
```

Omit the filename to pick a file. Move the mouse over the image to see the
estimated temperature; press Q or Esc to quit.

## Calibration

Constants at the top of `flir_hover_temperature.py` are set for the 640x480
example (`flir-test.jpg`): colour bar position (`BAR_*`) and scale endpoints
(`HOT_TEMP_C` = 38.3, `COLD_TEMP_C` = 21.6). Other camera layouts, palettes or
scale ranges need these updated.

## Notes

- Window titles must be ASCII: with OpenCV's Qt backend a non-ASCII title makes
  `cv2.setMouseCallback` fail with `NULL window handler`.
- Overlays (text, icons, menu box) are not on the bar and give meaningless values.

## Roadmap

1. Video support with per-frame scale detection (OCR of the top/bottom labels).
2. Web interface for live camera connection (camera appears as V4L2/UVC).
3. Record video with per-frame temperature data (JSON/CSV sidecar).
4. Check whether the camera model offers true radiometric output.
