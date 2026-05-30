import cv2
from cvzone.HandTrackingModule import HandDetector

# -------------------------------
# 1. SETUP: Camera + Detector
# -------------------------------

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# mediapipe-based hand detector from cvzone
detector = HandDetector(maxHands=1, detectionCon=0.8)

# -------------------------------
# 2. MENU DATA (with prices)
# -------------------------------

menu = [
    {
        "category": "Starters",
        "items": ["French Fries", "Garlic Bread", "Nachos"],
        "prices": [80, 90, 120]
    },
    {
        "category": "Main Course",
        "items": ["Veg Pizza", "Cheese Burger", "Pasta"],
        "prices": [200, 150, 180]
    },
    {
        "category": "Drinks",
        "items": ["Coke", "Lemonade", "Cold Coffee"],
        "prices": [40, 50, 70]
    }
]

current_category = 0
current_item_index = None

# order will store dicts: {"name": ..., "price": ...}
order = []

gesture_cooldown = 0        # small delay between actions
cooldown_frames = 12
last_action_text = ""

# For gesture stability
same_gesture_frames = 0
last_gesture = None
min_hold_frames = 6   # must hold same gesture for these many frames


# -------------------------------
# 3. HELPER: Draw UI
# -------------------------------

def draw_interface(img, fingers, current_category, current_item_index, order, last_action_text):
    h, w, _ = img.shape

    # Right-side panel
    cv2.rectangle(img, (700, 0), (w, h), (30, 30, 30), -1)

    category = menu[current_category]["category"]
    items = menu[current_category]["items"]
    prices = menu[current_category]["prices"]

    cv2.putText(img, "HAND GESTURE FOOD ORDERING", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

    cv2.putText(img, f"Category: {category}", (720, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Instructions
    cv2.putText(img, "Gestures:", (720, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    cv2.putText(img, "FIST         -> Prev Category", (720, 125),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    cv2.putText(img, "OPEN PALM    -> Next Category", (720, 145),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    cv2.putText(img, "1 / 2 / 3     -> Select Item", (720, 165),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    cv2.putText(img, "THUMBS UP    -> Add to Order", (720, 185),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    cv2.putText(img, "Keyboard:", (720, 215),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    cv2.putText(img, "P = Show Bill / Payment", (720, 235),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    cv2.putText(img, "C = Clear Order", (720, 255),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    # Show finger pattern for debugging
    if fingers is not None:
        cv2.putText(img, f"Fingers: {fingers}", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Items list boxes (with price)
    start_y = 290
    box_h = 70

    for i, item in enumerate(items):
        y1 = start_y + i * (box_h + 15)
        y2 = y1 + box_h
        x1 = 720
        x2 = w - 20

        if current_item_index == i:
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), -1)
            color = (0, 0, 0)
        else:
            cv2.rectangle(img, (x1, y1), (x2, y2), (80, 80, 80), -1)
            color = (255, 255, 255)

        text_line = f"{i+1}. {item} - Rs {prices[i]}"
        cv2.putText(img, text_line, (x1 + 15, y1 + 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # Order panel
    cv2.rectangle(img, (20, h - 230), (500, h - 20), (0, 0, 0), -1)
    cv2.putText(img, "Your Order:", (30, h - 200),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    total_amount = sum(item["price"] for item in order)

    if order:
        y = h - 170
        for item in order[-5:]:  # show last 5 items
            line = f"- {item['name']}  Rs {item['price']}"
            cv2.putText(img, line, (35, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y += 25
    else:
        cv2.putText(img, "(No items yet)", (35, h - 170),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1)

    # Total amount (always visible)
    cv2.putText(img, f"Total: Rs {total_amount}", (30, h - 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    # Last action / bill message
    if last_action_text:
        cv2.putText(img, last_action_text, (520, h - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 255), 2)

    return img


# -------------------------------
# 4. MAIN LOOP
# -------------------------------

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)

    hands, img = detector.findHands(img)  # with drawing

    fingers = None

    # Cooldown
    if gesture_cooldown > 0:
        gesture_cooldown -= 1

    if hands:
        hand = hands[0]
        fingers = detector.fingersUp(hand)  # [thumb, index, middle, ring, pinky]

        # ---------------------------
        # GESTURE STABILISATION
        # ---------------------------
        current_gesture = tuple(fingers)

        if current_gesture == last_gesture:
            same_gesture_frames += 1
        else:
            same_gesture_frames = 1
            last_gesture = current_gesture

        stable = same_gesture_frames >= min_hold_frames

        # ---------------------------
        # ONLY act if:
        # - we are not in cooldown
        # - gesture is stable (held for few frames)
        # ---------------------------
        if gesture_cooldown == 0 and stable:

            # 1. FIST -> previous category
            if fingers == [0, 0, 0, 0, 0]:
                current_category = (current_category - 1) % len(menu)
                current_item_index = None
                last_action_text = "Previous Category"
                gesture_cooldown = cooldown_frames

            # 2. OPEN PALM (all up) -> next category
            elif fingers == [1, 1, 1, 1, 1]:
                current_category = (current_category + 1) % len(menu)
                current_item_index = None
                last_action_text = "Next Category"
                gesture_cooldown = cooldown_frames

            # 3. 1 finger (index) -> select item 1
            elif fingers == [0, 1, 0, 0, 0]:
                current_item_index = 0
                last_action_text = "Selected Item 1"
                gesture_cooldown = cooldown_frames

            # 4. 2 fingers (index + middle) -> select item 2
            elif fingers == [0, 1, 1, 0, 0]:
                current_item_index = 1
                last_action_text = "Selected Item 2"
                gesture_cooldown = cooldown_frames

            # 5. 3 fingers (index + middle + ring) -> select item 3
            elif fingers == [0, 1, 1, 1, 0]:
                current_item_index = 2
                last_action_text = "Selected Item 3"
                gesture_cooldown = cooldown_frames

            # 6. THUMBS UP -> Add to order (flexible)
            # thumb up AND at most 1 other finger slightly up
            elif fingers[0] == 1 and sum(fingers[1:]) <= 1:
                if current_item_index is not None:
                    items = menu[current_category]["items"]
                    prices = menu[current_category]["prices"]
                    food_name = items[current_item_index]
                    food_price = prices[current_item_index]
                    order.append({"name": food_name, "price": food_price})
                    last_action_text = f"Added: {food_name}"
                else:
                    last_action_text = "No item selected!"
                gesture_cooldown = cooldown_frames

    # Draw UI
    img = draw_interface(img, fingers, current_category, current_item_index, order, last_action_text)

    # Handle keyboard for billing / clearing
    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC
        break
    elif key in (ord('c'), ord('C')):
        order.clear()
        last_action_text = "Order cleared"
    elif key in (ord('p'), ord('P')):
        total_amount = sum(item["price"] for item in order)
        if total_amount > 0:
            last_action_text = f"Bill Amount: Rs {total_amount}"
            # you can also clear the cart after payment if you want:
            # order.clear()
        else:
            last_action_text = "No items to pay!"

    cv2.imshow("Hand Gesture Food Ordering (mediapipe + cvzone)", img)

cap.release()
cv2.destroyAllWindows()
