Hand Gesture Food Ordering
==========================

Actionable steps
1. Install dependencies.
2. Run the application with a webcam.
3. Use the gestures or keyboard to build and pay the order.

**Overview**
- **Purpose:** A simple demo that lets users browse a restaurant menu and add items to an order using hand gestures detected from the webcam.
- **Core tech:** OpenCV for camera I/O and UI, `cvzone`'s `HandDetector` (MediaPipe under the hood) for hand/gesture detection.
- **Main file:** [main.py](main.py)

**Prerequisites**
- **Python:** 3.11+ recommended.
- **Camera:** A working webcam accessible as device 0.

**Install**
Install the required Python packages (use a virtualenv if preferred):

```bash
pip install opencv-python mediapipe cvzone
```

**Run**
Start the app:

```bash
python main.py
```

Press `ESC` to quit.

**Quick Usage**
- **Browse categories:** make a fist for previous, open palm for next.
- **Select items:** show 1, 2 or 3 fingers to highlight item 1/2/3.
- **Add to order:** show thumbs-up (thumb up and at most one other finger).
- **Keyboard shortcuts:** `P` to show bill, `C` to clear order.

**Workflow (internal flow)**
- **Capture:** frame grabbed from webcam via OpenCV.
- **Hand detection:** `detector.findHands(img)` returns detected hand(s) and annotated image.
- **Finger state:** `detector.fingersUp(hand)` returns a list like `[thumb, index, middle, ring, pinky]` with 1 or 0 values.
- **Stabilisation:** the code requires a gesture to be held for `min_hold_frames` frames to be considered stable. This avoids accidental triggers.
- **Cooldown:** after an action, `gesture_cooldown` prevents repeated triggers for `cooldown_frames` frames.
- **Actions:** when a stable gesture is detected and not in cooldown, the program updates `current_category`, `current_item_index`, or appends to `order`.
- **UI drawing:** `draw_interface()` composes the right-side menu panel, order summary, and instruction text.

**Gesture mapping**
- **FIST (all zeros):** Previous category.
- **OPEN PALM (all ones):** Next category.
- **1 finger [0,1,0,0,0]:** Select item 1.
- **2 fingers [0,1,1,0,0]:** Select item 2.
- **3 fingers [0,1,1,1,0]:** Select item 3.
- **THUMBS UP:** Add currently selected item to `order`.

**Key variables**
- **`menu`**: list of categories with `items` and `prices`.
- **`current_category`**: index of the active menu category.
- **`current_item_index`**: selected item within the current category (0..2 or `None`).
- **`order`**: list of selected items, each a dict `{"name":..., "price":...}`.
- **`same_gesture_frames`, `last_gesture`, `min_hold_frames`**: gesture stability mechanism.
- **`gesture_cooldown`, `cooldown_frames`**: debounce between actions.

**Troubleshooting**
- **No camera / wrong device:** if your webcam is not device 0, edit the `cv2.VideoCapture(0)` index in [main.py](main.py).
- **Poor detection:** ensure good lighting and the hand is in the camera frame. Move hand slowly to allow stabilisation.
- **Dependency errors:** reinstall packages; on some platforms `mediapipe` requires a compatible Python wheel.

**Extending / Next steps**
- **Persist orders:** save to disk or a DB for analytics.
- **Payment flow:** integrate a mock payment screen and clear the cart after successful payment.
- **UI polish:** replace OpenCV-drawn UI with a lightweight GUI (Tkinter/Qt) or overlay web UI.
- **Multiple hands / multi-item selection:** extend `maxHands` and order UX to support quantity selection.

**Files**
- [main.py](main.py): primary application.

---
