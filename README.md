# TaskNest — Offline Desktop To-Do Application

A lightweight, offline desktop to-do application built with **Python 3**, **PySide6 (Qt)**, and **SQLite**. It stores tasks locally in `tasknest.db` with no sign-up or internet connection required.

**Author:** Abdul Rehman Altaf (ID: 22300555)

## Features
- **Task Management:** Add, edit, delete, and mark tasks as complete.
- **Due Dates & Priority:** Assign Low, Medium, or High priority along with deadlines.
- **Categories:** Organize tasks under *Work*, *Personal*, or *Study*.
- **Search & Filter:** Filter by *All*, *Today*, *Upcoming*, *Completed*, or category, and search by title.
- **Dark / Light Mode:** Switch between dark and light themes.
- **Reminders & Export:** Desktop tray reminders for tasks due today and one-click CSV export.

## Setup & Run
```bash
pip install -r requirements.txt
python main.py
```

## Build Standalone Executable (`.exe`)
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name TaskNest main.py
```
