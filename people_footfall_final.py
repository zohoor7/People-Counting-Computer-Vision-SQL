from ultralytics import YOLO
import cv2
import sqlite3
from datetime import datetime
import numpy as np


# ============================================================
# 1. إعداد YOLO
# ============================================================

model = YOLO("yolov8n.pt")


# ============================================================
# 2. الاتصال بقاعدة البيانات
# ============================================================

connection = sqlite3.connect("people_counting.db")
cursor = connection.cursor()


# ============================================================
# 3. إنشاء جدول الأحداث إذا لم يكن موجودًا
# ============================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER,
    event TEXT,
    event_time TEXT
)
""")

connection.commit()


# ============================================================
# 4. فتح الفيديو
# ============================================================

cap = cv2.VideoCapture("people2.mp4")

if not cap.isOpened():
    print("ERROR: Cannot open people2.mp4")
    connection.close()
    exit()


# ============================================================
# 5. إعداد نافذة المشروع
# ============================================================

window_name = "People Counting - Computer Vision + SQL"

cv2.namedWindow(
    window_name,
    cv2.WINDOW_NORMAL
)

cv2.resizeWindow(
    window_name,
    1100,
    850
)


# ============================================================
# 6. إعداد خط الدخول والخروج
# ============================================================

line_x = 500

dragging = False


# ============================================================
# 7. العدادات
# ============================================================

in_count = 0
out_count = 0


# ============================================================
# 8. تتبع الأشخاص
# ============================================================

track_history = {}

counted_ids = set()


# ============================================================
# 9. عداد أحداث قاعدة البيانات
# ============================================================

database_events = 0


# ============================================================
# 10. دالة حفظ الحدث في SQL
# ============================================================

def save_event(person_id, event):

    global database_events

    event_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO events
        (person_id, event, event_time)
        VALUES (?, ?, ?)
        """,
        (
            int(person_id),
            event,
            event_time
        )
    )

    connection.commit()

    database_events += 1


# ============================================================
# 11. تحريك خط العبور بالماوس
# ============================================================

def mouse_callback(event, x, y, flags, param):

    global line_x
    global dragging

    if event == cv2.EVENT_LBUTTONDOWN:

        if abs(x - line_x) < 30:
            dragging = True

    elif event == cv2.EVENT_MOUSEMOVE:

        if dragging:
            line_x = max(
                0,
                min(x, 1000)
            )

    elif event == cv2.EVENT_LBUTTONUP:

        dragging = False


cv2.setMouseCallback(
    window_name,
    mouse_callback
)


# ============================================================
# 12. تشغيل الفيديو
# ============================================================

while True:

    ret, frame = cap.read()

    if not ret:
        break


    # ========================================================
    # YOLO + Tracking
    # ========================================================

    results = model.track(
        frame,
        classes=[0],
        persist=True,
        verbose=False
    )[0]


    # ========================================================
    # معالجة الأشخاص
    # ========================================================

    if results.boxes.id is not None:

        boxes = (
            results.boxes.xyxy
            .cpu()
            .numpy()
        )

        track_ids = (
            results.boxes.id
            .cpu()
            .numpy()
            .astype(int)
        )


        for box, track_id in zip(
            boxes,
            track_ids
        ):

            x1, y1, x2, y2 = map(
                int,
                box
            )


            # مركز الشخص

            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2


            # =================================================
            # حفظ الموقع السابق للشخص
            # =================================================

            if track_id not in track_history:

                track_history[track_id] = cx


            previous_x = track_history[
                track_id
            ]


            # =================================================
            # تحديد الدخول والخروج
            # =================================================

            if track_id not in counted_ids:

                # دخول

                if (
                    previous_x < line_x
                    and
                    cx >= line_x
                ):

                    in_count += 1

                    counted_ids.add(
                        track_id
                    )

                    save_event(
                        track_id,
                        "IN"
                    )


                # خروج

                elif (
                    previous_x > line_x
                    and
                    cx <= line_x
                ):

                    out_count += 1

                    counted_ids.add(
                        track_id
                    )

                    save_event(
                        track_id,
                        "OUT"
                    )


            # تحديث موقع الشخص

            track_history[
                track_id
            ] = cx


            # =================================================
            # رسم مربع حول الشخص
            # =================================================

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )


            # =================================================
            # عرض ID الشخص
            # =================================================

            cv2.putText(
                frame,
                f"ID {track_id}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )


    # ========================================================
    # العدد الحالي داخل المتجر
    # ========================================================

    current_count = max(
        0,
        in_count - out_count
    )


    # ========================================================
    # رسم خط العبور
    # ========================================================

    cv2.line(
        frame,
        (line_x, 0),
        (
            line_x,
            frame.shape[0]
        ),
        (0, 0, 255),
        3
    )


    # ========================================================
    # كتابة تعليمات الخط
    # ========================================================

    cv2.putText(
        frame,
        "Drag RED line with mouse",
        (30, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )


    # ========================================================
    # تجهيز حجم الفيديو
    # ========================================================

    frame_height, frame_width = (
        frame.shape[:2]
    )

    video_width = 1000

    video_height = int(
        frame_height
        *
        (
            video_width
            /
            frame_width
        )
    )


    frame_resized = cv2.resize(
        frame,
        (
            video_width,
            video_height
        )
    )


    # ========================================================
    # إنشاء Dashboard
    # ========================================================

    dashboard_height = (
        video_height + 250
    )


    dashboard = np.ones(
        (
            dashboard_height,
            1100,
            3
        ),
        dtype=np.uint8
    ) * 240


    # ========================================================
    # وضع الفيديو داخل Dashboard
    # ========================================================

    dashboard[
        20:20 + video_height,
        50:1050
    ] = frame_resized


    # ========================================================
    # لوحة الإحصائيات
    # ========================================================

    panel_y = video_height + 50


    # IN

    cv2.rectangle(
        dashboard,
        (50, panel_y),
        (370, panel_y + 130),
        (0, 180, 0),
        -1
    )


    # OUT

    cv2.rectangle(
        dashboard,
        (390, panel_y),
        (710, panel_y + 130),
        (0, 0, 180),
        -1
    )


    # CURRENT

    cv2.rectangle(
        dashboard,
        (730, panel_y),
        (1050, panel_y + 130),
        (180, 150, 0),
        -1
    )


    # ========================================================
    # IN
    # ========================================================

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
        (250, panel_y + 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.6,
        (255, 255, 255),
        4
    )


    # ========================================================
    # OUT
    # ========================================================

    cv2.putText(
        dashboard,
        "OUT",
        (420, panel_y + 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255, 255, 255),
        3
    )


    cv2.putText(
        dashboard,
        str(out_count),
        (590, panel_y + 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.6,
        (255, 255, 255),
        4
    )


    # ========================================================
    # CURRENT
    # ========================================================

    cv2.putText(
        dashboard,
        "CURRENT",
        (755, panel_y + 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        (255, 255, 255),
        3
    )


    cv2.putText(
        dashboard,
        str(current_count),
        (920, panel_y + 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.6,
        (255, 255, 255),
        4
    )


    # ========================================================
    # SQL DATABASE STATUS
    # ========================================================

    cv2.putText(
        dashboard,
        "SQL DATABASE: CONNECTED",
        (50, panel_y + 175),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 100, 0),
        2
    )


    cv2.putText(
        dashboard,
        f"Events Saved: {database_events}",
        (650, panel_y + 175),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 100, 0),
        2
    )


    # ========================================================
    # عرض Dashboard
    # ========================================================

    cv2.imshow(
        window_name,
        dashboard
    )


    # ========================================================
    # التحكم
    # ========================================================

    key = cv2.waitKey(1) & 0xFF


    # تحريك الخط إلى اليسار

    if key == ord("a"):

        line_x = max(
            0,
            line_x - 5
        )


    # تحريك الخط إلى اليمين

    elif key == ord("d"):

        line_x = min(
            frame_width,
            line_x + 5
        )


    # ESC للخروج

    elif key == 27:

        break


# ============================================================
# إنهاء البرنامج
# ============================================================

cap.release()

cv2.destroyAllWindows()

connection.close()


# ============================================================
# النتائج النهائية
# ============================================================

print()
print("=" * 60)
print("             FINAL PROJECT RESULTS")
print("=" * 60)

print(f"IN       : {in_count}")
print(f"OUT      : {out_count}")
print(f"CURRENT  : {current_count}")

print("-" * 60)

print(
    f"SQL EVENTS SAVED : {database_events}"
)

print("=" * 60)