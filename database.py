import sqlite3

connection = sqlite3.connect("people_counting.db")
cursor = connection.cursor()

# ==========================================
# إنشاء جدول الأحداث إذا لم يكن موجودًا
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER,
    event TEXT,
    event_time TEXT
)
""")

connection.commit()


# ==========================================
# 1. إجمالي الدخول
# ==========================================

cursor.execute("""
SELECT COUNT(*)
FROM events
WHERE event = 'IN'
""")

total_in = cursor.fetchone()[0]


# ==========================================
# 2. إجمالي الخروج
# ==========================================

cursor.execute("""
SELECT COUNT(*)
FROM events
WHERE event = 'OUT'
""")

total_out = cursor.fetchone()[0]


# ==========================================
# 3. العدد الحالي داخل المتجر
# ==========================================

current_people = max(0, total_in - total_out)


# ==========================================
# 4. آخر شخص دخل
# ==========================================

cursor.execute("""
SELECT person_id, event_time
FROM events
WHERE event = 'IN'
ORDER BY id DESC
LIMIT 1
""")

last_in = cursor.fetchone()


# ==========================================
# 5. آخر شخص خرج
# ==========================================

cursor.execute("""
SELECT person_id, event_time
FROM events
WHERE event = 'OUT'
ORDER BY id DESC
LIMIT 1
""")

last_out = cursor.fetchone()


# ==========================================
# 6. عرض الملخص
# ==========================================

print("=" * 65)
print("                 SQL PEOPLE COUNTING")
print("=" * 65)

print(f"Total IN       : {total_in}")
print(f"Total OUT      : {total_out}")
print(f"Current People : {current_people}")

print("-" * 65)

if last_in:
    print(f"Last IN        : Person {last_in[0]}")
    print(f"IN Time        : {last_in[1]}")
else:
    print("Last IN        : No data")

print("-" * 65)

if last_out:
    print(f"Last OUT       : Person {last_out[0]}")
    print(f"OUT Time       : {last_out[1]}")
else:
    print("Last OUT       : No data")


# ==========================================
# 7. سجل جميع الأحداث
# ==========================================

print("=" * 65)
print("                    EVENT HISTORY")
print("-" * 65)

cursor.execute("""
SELECT person_id, event, event_time
FROM events
ORDER BY id ASC
""")

events = cursor.fetchall()

if events:

    for person_id, event, event_time in events:

        print(
            f"Person {person_id:<3} | "
            f"{event:<3} | "
            f"{event_time}"
        )

else:
    print("No events found.")


# ==========================================
# 8. التحليل حسب الساعة
# ==========================================

print("=" * 65)
print("                   HOURLY ANALYSIS")
print("-" * 65)

cursor.execute("""
SELECT
    substr(event_time, 12, 2) AS hour,
    SUM(CASE WHEN event = 'IN' THEN 1 ELSE 0 END) AS total_in,
    SUM(CASE WHEN event = 'OUT' THEN 1 ELSE 0 END) AS total_out
FROM events
GROUP BY hour
ORDER BY hour
""")

hourly_data = cursor.fetchall()

if hourly_data:

    for hour, hourly_in, hourly_out in hourly_data:

        print(
            f"{hour}:00 | "
            f"IN = {hourly_in} | "
            f"OUT = {hourly_out}"
        )

else:
    print("No hourly data found.")


# ==========================================
# 9. أكثر ساعة دخول
# ==========================================

print("=" * 65)
print("                BUSIEST HOUR")
print("-" * 65)

cursor.execute("""
SELECT
    substr(event_time, 12, 2) AS hour,
    COUNT(*) AS total_entries
FROM events
WHERE event = 'IN'
GROUP BY hour
ORDER BY total_entries DESC
LIMIT 1
""")

busiest_hour = cursor.fetchone()

if busiest_hour:

    print(
        f"Busiest Hour : {busiest_hour[0]}:00"
    )

    print(
        f"People IN    : {busiest_hour[1]}"
    )

else:
    print("No entry data found.")


# ==========================================
# 10. نسبة الخروج من إجمالي الدخول
# ==========================================

print("=" * 65)
print("                 EXIT RATE")
print("-" * 65)

if total_in > 0:

    exit_rate = (total_out / total_in) * 100

    print(f"Exit Rate : {exit_rate:.2f}%")

else:

    print("Exit Rate : 0.00%")


# ==========================================
# إغلاق قاعدة البيانات
# ==========================================

print("=" * 65)

connection.close()