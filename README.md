# 👥 Smart People Counting System Using Computer Vision and SQL

> **Author:** Zohoor Awaji, who designed and built the code end to end.
>
> **Status:** This repository began as an academic course project. It is now the working prototype behind **Sitr**, a privacy-first video analytics startup I am developing. The system stores no images or faces, only temporary tracking IDs and timestamps.

---

![Sitr prototype: live people counting with faces blurred](demo.png)

## 📌 Project Overview

**Smart People Counting System** is an academic project designed to detect, track, and count people entering and leaving a store.

The system combines **Computer Vision** and **SQL Database** technology to monitor people movement, calculate the number of people currently inside the store, and store movement events for further analysis.

The project uses a recorded video of people entering and leaving a store as the input source.

---

## 🎯 Project Objectives

The main objectives of this project are:

- 👤 Detect people in a video.
- 🆔 Assign a temporary tracking ID to each detected person.
- 🚪 Determine whether a person enters or leaves the store.
- 👥 Calculate the current number of people inside the store.
- 🗄️ Store entry and exit events in an SQL database.
- 📊 Analyze the collected data using SQL queries.
- 📺 Display the results through a simple dashboard.

---

## 🧠 Technologies Used

| Technology | Purpose |
|---|---|
| 🐍 **Python** | Main programming language |
| 👁️ **Computer Vision** | Video and image processing |
| 🤖 **YOLOv8** | Person detection and tracking |
| 📦 **Ultralytics** | YOLO implementation |
| 🎥 **OpenCV** | Video processing and dashboard |
| 🗄️ **SQLite** | Database storage |
| 🔎 **SQL** | Data analysis and queries |
| 🔢 **NumPy** | Numerical and image array processing |

---

## 🔄 System Workflow

The system works through the following pipeline:

```text
🎥 Video
   │
   ▼
👁️ Computer Vision
   │
   ▼
🤖 YOLOv8 Object Detection
   │
   ▼
👤 Person Detection
   │
   ▼
🆔 Person Tracking
   │
   ▼
🚪 IN / OUT Detection
   │
   ▼
🗄️ SQLite Database
   │
   ▼
🔎 SQL Analysis
   │
   ▼
📊 Dashboard
```

---

## 👁️ Computer Vision

**Computer Vision** is used to analyze the video and detect people.

The project uses **YOLOv8** to detect people in each video frame.

The system focuses on the **person** class and ignores other objects.

---

## 🤖 YOLOv8

**YOLO** stands for:

> **You Only Look Once**

YOLO is an object detection model that can identify objects in images and video frames.

In this project, **YOLOv8 Nano (`yolov8n.pt`)** is used because it is lightweight and suitable for this academic prototype.

---

## 🆔 Person Tracking

After detecting people, the system tracks them across video frames.

Each detected person receives a temporary tracking ID, for example:

```text
ID 1
ID 2
ID 5
ID 6
ID 7
```

The tracking ID allows the system to follow the same detected person while processing the video.

> ⚠️ The tracking ID is a temporary ID generated during the video-processing session. It does not represent the real identity of a person.

---

## 🚪 IN / OUT Detection

A virtual counting line is placed at the store entrance.

When a tracked person crosses the line in one direction, the system records:

```text
IN
```

When a tracked person crosses the line in the opposite direction, the system records:

```text
OUT
```

The system then calculates the current number of people inside the store.

### Current Occupancy Formula

```text
CURRENT PEOPLE = TOTAL IN - TOTAL OUT
```

For example:

```text
IN       = 4
OUT      = 1
CURRENT  = 3
```

Therefore:

> **3 people remain inside the store.**

---

## 🗄️ SQL Database

The project uses **SQLite** as the SQL database.

Each detected movement event is stored in the database.

The event contains:

| Field | Description |
|---|---|
| `person_id` | Temporary tracking ID |
| `event` | `IN` or `OUT` |
| `event_time` | Date and time of the event |

### Example

```text
Person 1 | IN  | 2026-08-26 17:22:36
Person 2 | IN  | 2026-08-26 17:22:47
Person 5 | IN  | 2026-08-26 17:23:45
Person 6 | IN  | 2026-08-26 17:23:53
Person 7 | OUT | 2026-08-26 17:24:25
```

---

## 🔎 SQL Data Analysis

The stored events can be analyzed using SQL queries.

The system calculates:

- 👥 Total number of entries.
- 🚪 Total number of exits.
- 🏪 Current number of people inside.
- 📋 Event history.
- 🕐 Hourly activity.
- 🔥 Busiest hour.
- 📈 Exit rate.

---

## 📊 Dashboard

The project includes a simple dashboard displaying the main statistics.

Example:

```text
┌─────────────────────────────────────────────┐
│                                             │
│              PEOPLE COUNTING                │
│                                             │
│        👤 Person Detection                  │
│                                             │
├──────────────┬──────────────┬───────────────┤
│     IN       │     OUT      │    CURRENT    │
│              │              │               │
│      4       │      1       │       3       │
└──────────────┴──────────────┴───────────────┘
```

The dashboard also displays:

- Detected people.
- Temporary tracking IDs.
- Counting line.
- IN count.
- OUT count.
- Current occupancy.
- SQL database connection status.
- Number of saved events.

---

## 🧪 Test Results

The system was successfully tested using the store entrance video:

```text
people2.mp4
```

### Example Test Result

```text
============================================================
             FINAL PROJECT RESULTS
============================================================

IN       : 4
OUT      : 1
CURRENT  : 3

SQL EVENTS SAVED : 5
```

### Interpretation

- 👥 **4 people entered the store.**
- 🚪 **1 person exited the store.**
- 🏪 **3 people remained inside.**
- 🗄️ **5 movement events were saved in the SQL database.**

---

## 📈 SQL Analysis Example

The SQL analysis produces results such as:

```text
=================================================================
                 SQL PEOPLE COUNTING
=================================================================

Total IN       : 4
Total OUT      : 1
Current People : 3

-----------------------------------------------------------------
                    EVENT HISTORY
-----------------------------------------------------------------

Person 1   | IN  | 2026-08-26 17:22:36
Person 2   | IN  | 2026-08-26 17:22:47
Person 5   | IN  | 2026-08-26 17:23:45
Person 6   | IN  | 2026-08-26 17:23:53
Person 7   | OUT | 2026-08-26 17:24:25
```

The system can also perform:

```text
HOURLY ANALYSIS
BUSIEST HOUR
EXIT RATE
```

---

## 📁 Project Structure

```text
People-Counting-Computer-Vision-SQL/
│
├── 📄 README.md
│
├── 🐍 people_footfall_final.py
│
├── 🐍 people_footfall_count_sql.py
│
├── 🐍 database.py
│
├── 🤖 yolov8n.pt
│
├── 📄 requirements.txt
│
└── 🖼️ demo.png
```

### Main Files

#### `people_footfall_final.py`

The main final application.

It combines:

```text
YOLO
+
Computer Vision
+
Person Tracking
+
IN / OUT Counting
+
SQLite
+
Dashboard
```

---

#### `people_footfall_count_sql.py`

A previous working version of the project that combines people counting with SQL database storage.

It is kept as a backup version.

---

#### `database.py`

This file reads the stored events from the SQLite database and performs SQL-based analysis.

It calculates:

- Total IN.
- Total OUT.
- Current people.
- Event history.
- Hourly analysis.
- Busiest hour.
- Exit rate.

---

#### `yolov8n.pt`

The YOLOv8 Nano model used for person detection and tracking.

---

#### `people2.mp4` (not included)

The recorded store-entrance video used for testing. It is not included in this repository because of its file size. You can use any store-entrance video instead.

---

#### `requirements.txt`

The Python libraries needed to run the project.

---

#### `demo.png`

A screenshot of the running dashboard, with faces blurred.

---

## ⚙️ Installation

Make sure Python is installed on your computer.

Install the required Python libraries:

```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run the Project

### Step 1 — Place the video

Place a store-entrance video in the same project folder and name it as below (or change the file name in `people_footfall_final.py`):

```text
people2.mp4
```

### Step 2 — Run the main application

```bash
python people_footfall_final.py
```

The application will open the people-counting dashboard.

### Step 3 — Analyze the SQL database

After processing the video, run:

```bash
python database.py
```

This will display the stored events and SQL analysis.

---

## 🖱️ Dashboard Controls

The counting line can be adjusted during the video.

### Keyboard

```text
A → Move the counting line left
D → Move the counting line right
ESC → Exit the application
```

### Mouse

The red counting line can also be dragged with the mouse.

---

## 🏗️ Project Architecture

```text
                 ┌─────────────────┐
                 │   people2.mp4   │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │    OpenCV       │
                 │ Video Processing│
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │     YOLOv8      │
                 │ Person Detection│
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │ Person Tracking │
                 │   Temporary ID  │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │   IN / OUT      │
                 │    Detection    │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │ SQLite Database │
                 │     Events      │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │   SQL Analysis  │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │    Dashboard    │
                 └─────────────────┘
```

---

## 🎓 Academic Purpose

This project demonstrates the integration of:

- **Computer Vision**
- **Object Detection**
- **Object Tracking**
- **Python Programming**
- **SQL Database**
- **Data Analysis**

The project is designed as an educational academic prototype.

---

## ⚠️ Important Note

This project is an educational and academic prototype.

The system uses a recorded video for demonstration and testing.

The tracking IDs are temporary IDs generated by the tracking system and do not represent real-world personal identities.

The counting results depend on video quality, camera angle, visibility, and the position of the counting line.

---

## 👩‍💻 Project Skills Demonstrated

This project demonstrates practical experience with:

```text
Python
Computer Vision
YOLOv8
Object Detection
Object Tracking
OpenCV
SQLite
SQL Queries
Data Analysis
Dashboard Development
```

---

## 🚀 Future Improvements

Possible future improvements include:

- 🎥 Real-time camera input.
- 📊 Advanced visualization and charts.
- 📅 Daily and weekly reports.
- 📈 More detailed store analytics.
- 🏪 Multiple entrance and exit lines.
- ☁️ Cloud database integration.
- 🌐 Web-based dashboard.
- 🔔 Real-time occupancy alerts.

---

## 👩‍💻 Author

**Zohoor Awaji** designed and built this project end to end:

- Computer Vision
- Python Development
- SQL Database
- Data Analysis
- Project Presentation

The project was first submitted as an academic course project.

---

## 📜 Disclaimer

This project was developed for educational and academic purposes to demonstrate the integration of Computer Vision and SQL technologies.

---

# ⭐ Conclusion

The project demonstrates how **Computer Vision** can be combined with **SQL** to build a smart people-counting system capable of detecting, tracking, counting, storing, and analyzing people movement inside a store.

```text
Computer Vision
       +
YOLOv8
       +
Person Tracking
       +
SQL
       =
Smart People Counting System
```
