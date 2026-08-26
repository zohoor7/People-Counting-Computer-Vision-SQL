from ultralytics import YOLO
import cv2
import sqlite3
from datetime import datetime
import numpy as np

model = YOLO("yolov8n.pt")

connection = sqlite3.connect("people_counting.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER,
    event TEXT,
    event_time TEXT
)
""")

connection.commit()

cap = cv2.VideoCapture("people2.mp4")

window_name = "People Counting Dashboard"

cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1000, 800)

line_x = 500
dragging = False

in_count = 0
out_count = 0

track_history = {}
counted_ids = set()


def save_event(person_id, event):
    event_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        """
        INSERT INTO events (person_id, event, event_time)
        VALUES (?, ?, ?)
        """,
        (person_id, event, event_time)
    )

    connection.commit()


def mouse_callback(event, x, y, flags, param):
    global line_x, dragging

    if event == cv2.EVENT_LBUTTONDOWN:
        if abs(x - line_x) < 30:
            dragging = True

    elif event == cv2.EVENT_MOUSEMOVE:
        if dragging:
            line_x = max(0, min(x, 900))

    elif event == cv2.EVENT_LBUTTONUP:
        dragging = False


cv2.setMouseCallback(window_name, mouse_callback)

while True:
    ret, frame = cap.read()

    if not ret:
        break

    results = model.track(
        frame,
        classes=[0],
        persist=True,
        verbose=False
    )[0]

    if results.boxes.id is not None:

        boxes = results.boxes.xyxy.cpu().numpy()
        track_ids = results.boxes.id.cpu().numpy().astype(int)

        for box, track_id in zip(boxes, track_ids):

            x1, y1, x2, y2 = map(int, box)

            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2

            if track_id not in track_history:
                track_history[track_id] = cx

            previous_x = track_history[track_id]

            if track_id not in counted_ids:

                if previous_x < line_x and cx >= line_x:
                    in_count += 1
                    counted_ids.add(track_id)
                    save_event(int(track_id), "IN")

                elif previous_x > line_x and cx <= line_x:
                    out_count += 1
                    counted_ids.add(track_id)
                    save_event(int(track_id), "OUT")

            track_history[track_id] = cx

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"ID {track_id}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

    current_count = max(0, in_count - out_count)

    cv2.line(
        frame,
        (line_x, 0),
        (line_x, frame.shape[0]),
        (0, 0, 255),
        3
    )

    frame_height, frame_width = frame.shape[:2]

    video_width = 900

    video_height = int(
        frame_height * (video_width / frame_width)
    )

    frame_resized = cv2.resize(
        frame,
        (video_width, video_height)
    )

    dashboard_height = video_height + 220

    dashboard = np.ones(
        (dashboard_height, 1000, 3),
        dtype=np.uint8
    ) * 240

    dashboard[
        20:20 + video_height,
        50:950
    ] = frame_resized

    panel_y = video_height + 50

    cv2.rectangle(
        dashboard,
        (50, panel_y),
        (350, panel_y + 120),
        (0, 180, 0),
        -1
    )

    cv2.rectangle(
        dashboard,
        (350, panel_y),
        (650, panel_y + 120),
        (0, 0, 180),
        -1
    )

    cv2.rectangle(
        dashboard,
        (650, panel_y),
        (950, panel_y + 120),
        (180, 150, 0),
        -1
    )

    cv2.putText(
        dashboard,
        "IN",
        (80, panel_y + 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255, 255, 255),
        3
    )

    cv2.putText(
        dashboard,
        str(in_count),
        (220, panel_y + 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (255, 255, 255),
        4
    )

    cv2.putText(
        dashboard,
        "OUT",
        (380, panel_y + 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255, 255, 255),
        3
    )

    cv2.putText(
        dashboard,
        str(out_count),
        (520, panel_y + 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (255, 255, 255),
        4
    )

    cv2.putText(
        dashboard,
        "CURRENT",
        (680, panel_y + 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        (255, 255, 255),
        3
    )

    cv2.putText(
        dashboard,
        str(current_count),
        (820, panel_y + 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (255, 255, 255),
        4
    )

    cv2.imshow(window_name, dashboard)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("a"):
        line_x = max(0, line_x - 5)

    elif key == ord("d"):
        line_x = min(frame_width, line_x + 5)

    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()

connection.close()

print("IN:", in_count)
print("OUT:", out_count)
print("CURRENT:", current_count)