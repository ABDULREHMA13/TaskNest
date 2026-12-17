import sys
from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDateEdit,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStyle,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import database as db

PRIORITY_MAP = {1: "Low", 2: "Medium", 3: "High"}
PRIORITY_REVERSE = {"Low": 1, "Medium": 2, "High": 3}

DARK_STYLE = """
QWidget { background-color: #1e1e2e; color: #cdd6f4; font-family: 'Segoe UI', Arial; font-size: 13px; }
QLineEdit, QComboBox, QDateEdit { background-color: #313244; border: 1px solid #45475a; border-radius: 6px; padding: 6px; }
QPushButton { background-color: #89b4fa; color: #11111b; font-weight: bold; border-radius: 6px; padding: 7px 14px; }
QPushButton:hover { background-color: #b4befe; }
QPushButton#deleteBtn { background-color: #f38ba8; color: #11111b; }
QTableWidget { background-color: #181825; gridline-color: #313244; border: 1px solid #45475a; }
QHeaderView::section { background-color: #313244; color: #cdd6f4; padding: 6px; border: none; font-weight: bold; }
"""

LIGHT_STYLE = """
QWidget { background-color: #f5f7fa; color: #1f2937; font-family: 'Segoe UI', Arial; font-size: 13px; }
QLineEdit, QComboBox, QDateEdit { background-color: #ffffff; border: 1px solid #d1d5db; border-radius: 6px; padding: 6px; }
QPushButton { background-color: #2563eb; color: #ffffff; font-weight: bold; border-radius: 6px; padding: 7px 14px; }
QPushButton:hover { background-color: #1d4ed8; }
QPushButton#deleteBtn { background-color: #dc2626; color: #ffffff; }
QTableWidget { background-color: #ffffff; gridline-color: #e5e7eb; border: 1px solid #d1d5db; }
QHeaderView::section { background-color: #e5e7eb; color: #111827; padding: 6px; border: none; font-weight: bold; }
"""


class TaskNestApp(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("TaskNest — Offline Desktop To-Do App")
        self.resize(920, 580)
        self.dark_mode = True
        self.selected_task_id: int | None = None

        db.init_db()
        self._init_tray()
        self._build_ui()
        self.apply_theme()
        self.refresh_tasks()
        self.check_due_reminders()

    def _init_tray(self) -> None:
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.style().standardIcon(QStyle.SP_FileDialogInfoView))
        self.tray.show()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Header
        header_layout = QHBoxLayout()
        title_lbl = QLabel("<h2>TaskNest</h2>")
        author_lbl = QLabel("Abdul Rehman Altaf | ID: 22300555")
        author_lbl.setStyleSheet("color: #6b7280;")
        self.theme_btn = QPushButton("Light Mode")
        self.theme_btn.clicked.connect(self.toggle_theme)
        self.export_btn = QPushButton("Export CSV")
        self.export_btn.clicked.connect(self.handle_export)

        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        header_layout.addWidget(author_lbl)
        header_layout.addSpacing(12)
        header_layout.addWidget(self.export_btn)
        header_layout.addWidget(self.theme_btn)
        layout.addLayout(header_layout)

        # Input Form
        form_layout = QHBoxLayout()
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter task title...")
        self.category_box = QComboBox()
        self.category_box.addItems(["Work", "Personal", "Study"])
        self.priority_box = QComboBox()
        self.priority_box.addItems(["Low", "Medium", "High"])
        self.priority_box.setCurrentText("Medium")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())

        self.save_btn = QPushButton("Add Task")
        self.save_btn.clicked.connect(self.handle_save)

        form_layout.addWidget(self.title_input, 3)
        form_layout.addWidget(self.category_box, 1)
        form_layout.addWidget(self.priority_box, 1)
        form_layout.addWidget(self.date_input, 1)
        form_layout.addWidget(self.save_btn)
        layout.addLayout(form_layout)

        # Search & Filter Bar
        filter_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search tasks...")
        self.search_input.textChanged.connect(self.refresh_tasks)

        self.filter_box = QComboBox()
        self.filter_box.addItems(["All", "Today", "Upcoming", "Completed", "Work", "Personal", "Study"])
        self.filter_box.currentTextChanged.connect(self.refresh_tasks)

        self.done_btn = QPushButton("Toggle Complete")
        self.done_btn.clicked.connect(self.handle_toggle_done)
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.handle_delete)

        filter_layout.addWidget(self.search_input, 2)
        filter_layout.addWidget(QLabel("Filter:"))
        filter_layout.addWidget(self.filter_box, 1)
        filter_layout.addStretch()
        filter_layout.addWidget(self.done_btn)
        filter_layout.addWidget(self.delete_btn)
        layout.addLayout(filter_layout)

        # Task Table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Category", "Priority", "Due Date", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.load_selected_task)
        layout.addWidget(self.table)

    def apply_theme(self) -> None:
        self.setStyleSheet(DARK_STYLE if self.dark_mode else LIGHT_STYLE)
        self.theme_btn.setText("Light Mode" if self.dark_mode else "Dark Mode")

    def toggle_theme(self) -> None:
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def refresh_tasks(self) -> None:
        rows = db.fetch_tasks(self.filter_box.currentText(), self.search_input.text())
        self.table.setRowCount(0)
        for row_idx, row in enumerate(rows):
            self.table.insertRow(row_idx)
            status_text = "Done" if row["is_done"] else "Pending"
            values = [
                str(row["id"]),
                row["title"],
                row["category"],
                PRIORITY_MAP.get(row["priority"], "Medium"),
                row["due_date"] or "",
                status_text,
            ]
            for col_idx, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter if col_idx != 1 else Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(row_idx, col_idx, item)

    def load_selected_task(self) -> None:
        selected = self.table.selectedItems()
        if not selected:
            self.selected_task_id = None
            self.save_btn.setText("Add Task")
            return
        row = self.table.currentRow()
        self.selected_task_id = int(self.table.item(row, 0).text())
        self.title_input.setText(self.table.item(row, 1).text())
        self.category_box.setCurrentText(self.table.item(row, 2).text())
        self.priority_box.setCurrentText(self.table.item(row, 3).text())
        date_str = self.table.item(row, 4).text()
        if date_str:
            self.date_input.setDate(QDate.fromString(date_str, "yyyy-MM-dd"))
        self.save_btn.setText("Update Task")

    def handle_save(self) -> None:
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Input Required", "Please enter a task title.")
            return
        category = self.category_box.currentText()
        priority = PRIORITY_REVERSE[self.priority_box.currentText()]
        due_date = self.date_input.date().toString("yyyy-MM-dd")

        if self.selected_task_id is None:
            db.add_task(title, category, priority, due_date)
        else:
            db.update_task(self.selected_task_id, title, category, priority, due_date)
            self.selected_task_id = None
            self.save_btn.setText("Add Task")

        self.title_input.clear()
        self.refresh_tasks()

    def handle_toggle_done(self) -> None:
        if self.selected_task_id is None:
            QMessageBox.information(self, "Select Task", "Please select a task first.")
            return
        row = self.table.currentRow()
        is_currently_done = self.table.item(row, 5).text() == "Done"
        db.toggle_task_done(self.selected_task_id, not is_currently_done)
        self.refresh_tasks()

    def handle_delete(self) -> None:
        if self.selected_task_id is None:
            QMessageBox.information(self, "Select Task", "Please select a task to delete.")
            return
        db.delete_task(self.selected_task_id)
        self.selected_task_id = None
        self.title_input.clear()
        self.save_btn.setText("Add Task")
        self.refresh_tasks()

    def handle_export(self) -> None:
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Tasks to CSV", "tasknest_backup.csv", "CSV Files (*.csv)"
        )
        if filepath:
            db.export_to_csv(filepath)
            QMessageBox.information(self, "Export Complete", f"Tasks exported to:\n{filepath}")

    def check_due_reminders(self) -> None:
        today_tasks = db.fetch_tasks("Today")
        if today_tasks:
            self.tray.showMessage(
                "TaskNest Reminder",
                f"You have {len(today_tasks)} task(s) due today!",
                QSystemTrayIcon.Information,
                4000,
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TaskNestApp()
    window.show()
    sys.exit(app.exec())
