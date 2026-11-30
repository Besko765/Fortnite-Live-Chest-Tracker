# Chester – Fortnite Chest Tracker

A lightweight Python application that monitors a small region of the screen in real time during Fortnite gameplay and automatically counts opened chests.

External stat trackers do not accurately track chests opened per session, and reading game memory violates Anti-Cheat policies. Chester operates 100% passively by reading XP notifications directly from the screen.

## How It Works
* **Screen Capture (`mss`):** Captures only a small region of interest (`300x150 px`) in RAM with zero FPS impact.
* **Image Filtering (`OpenCV`):** Isolates white notification text (`SKRZYNIA`) from the game background.
* **CPU Optimization:** Triggers OCR (`EasyOCR`) only when a threshold of white pixels is detected in the frame.
* **Data Persistence (`JSON`):** Automatically saves session statistics (chests opened, session duration, chests per minute) to `stats.json` on exit.

## Tech Stack
* Python
* OpenCV & NumPy
* EasyOCR
* mss

## Setup & Usage

1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/chester.git](https://github.com/YOUR_USERNAME/chester.git)
   cd chester
