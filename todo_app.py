import sys
import uuid
import json
import os
from datetime import datetime, date, timedelta
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QListWidget, QListWidgetItem,
    QLineEdit, QComboBox, QPushButton, QHBoxLayout, QMessageBox, QGroupBox,
    QGridLayout, QSizePolicy, QTabWidget, QDateEdit, QCheckBox, QAbstractItemView
)
from PySide6.QtGui import QFont, QColor, QPalette, QBrush, QKeySequence
from PySide6.QtCore import Qt, QCoreApplication, QDate

# Matplotlib Imports for Dashboard Visualization
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# IMPORT THE BACKEND LOGIC and the custom role constant
from data_model import TaskManager, HabitManager, TASK_OBJECT_ROLE 

DATA_FILE = "productivity_data.json"

# --- Matplotlib Custom Canvas Class (Unchanged) ---
class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi) 
        self.axes = fig.add_subplot(111)
        super(MplCanvas, self).__init__(fig)
        self.setParent(parent)


# --- Theme Palettes (Unchanged) ---
DARK_MODE_PALETTE = {
    'Window': QColor("#192A56"), 'WindowText': QColor("#FFFFFF"),
    'Base': QColor("#273C75"), 'AlternateBase': QColor("#1C305E"), 
    'ToolTipBase': QColor("#FFFFFF"), 'ToolTipText': QColor("#FFFFFF"),
    'Text': QColor("#FFFFFF"), 'Button': QColor("#354C8C"),
    'ButtonText': QColor("#FFFFFF"), 'Highlight': QColor("#4DC6FA"), 
    'HighlightedText': QColor("#FFFFFF"), 'ChartBackground': '#273C75'
}

LIGHT_MODE_PALETTE = {
    'Window': QColor("#FDF6E3"), 'WindowText': QColor("#3D3D3D"),
    'Base': QColor("#FFFFFF"), 'AlternateBase': QColor("#FAE3D9"), 
    'ToolTipBase': QColor("#000000"), 'ToolTipText': QColor("#000000"),
    'Text': QColor("#000000"), 'Button': QColor("#FFB48A"),
    'ButtonText': QColor("#3D3D3D"), 'Highlight': QColor("#FF9F64"), 
    'HighlightedText': QColor("#FFFFFF"), 'ChartBackground': '#FFFFFF'
}


class ToDoApp(QWidget):
    def __init__(self):
        super().__init__()
        
        self.task_manager = TaskManager() 
        self.habit_manager = HabitManager()
        self.current_theme = 'Light' 
        
        self.load_data()
        self.task_manager.check_and_regenerate_recurring_tasks() 
        self.initialize_ui()

    # --- Persistence Methods (Unchanged) ---

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r') as f:
                    data = json.load(f)
                    if 'tasks' in data:
                        self.task_manager = TaskManager.from_dict(data['tasks'])
                    if 'habits' in data:
                        self.habit_manager = HabitManager.from_dict(data['habits'])
            except json.JSONDecodeError:
                print("Error loading JSON data. Starting with empty managers.")
            except Exception as e:
                print(f"An unexpected error occurred during loading: {e}")

    def save_data(self):
        data = {
            'tasks': self.task_manager.to_dict(),
            'habits': self.habit_manager.to_dict()
        }
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving data: {e}")

    def closeEvent(self, event):
        self.save_data()
        event.accept()

    # --- UI Initialization ---

    def initialize_ui(self):
        self.setWindowTitle("Task Manager & Habit Tracker")
        self.setGeometry(100, 100, 1000, 800)
        
        main_layout = QVBoxLayout(self)
        
        # --- Top Bar (Title and Theme Switch) ---
        top_bar_layout = QHBoxLayout()
        
        welcome_label = QLabel("Advanced Productivity Tracker")
        welcome_label.setObjectName("welcome_label") 
        welcome_label.setFont(QFont("Arial", 20, QFont.Bold))
        welcome_label.setStyleSheet("margin: 10px 0 20px 0; text-align: center;")
        top_bar_layout.addWidget(welcome_label)
        
        self.theme_button = QPushButton("Theme (Ctrl+T)")
        self.theme_button.setFixedWidth(150)
        self.theme_button.clicked.connect(self._toggle_theme)
        self.theme_button.setShortcut(QKeySequence("Ctrl+T")) 
        top_bar_layout.addWidget(self.theme_button)
        
        main_layout.addLayout(top_bar_layout)
        
        # --- Tab Widget ---
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont("Arial", 12))
        main_layout.addWidget(self.tab_widget)

        # Build all major UI components
        self.setup_task_dashboard_tab()
        self.setup_habit_tab()
        
        # Default Data (if empty)
        if not self.task_manager.tasks:
            self.task_manager.add_task("Pay Bills (Recurring)", "High", date.today(), True, 'Monthly')
            self.task_manager.add_task("Finalize Project Report", "Medium", date.today())
            self.task_manager.mark_complete(self.task_manager.get_all_tasks()[0].id)
            self.habit_manager.add_habit("Read 30 minutes")
            self.habit_manager.add_habit("Exercise")
            self.habit_manager.check_in(self.habit_manager.habits[0].id) # Check in default habit today
            self.habit_manager.check_in(self.habit_manager.habits[0].id, date.today() - timedelta(days=1)) # Day 1 streak


        # Populate and Draw (using default theme)
        self.populate_task_list()
        self.draw_dashboard()
        self.populate_habit_list()
        
        self.apply_theme(self.current_theme) 


    # --- Theme Logic (Unchanged) ---

    def apply_theme(self, theme_name):
        palette_data = DARK_MODE_PALETTE if theme_name == 'Dark' else LIGHT_MODE_PALETTE
        
        # 1. Apply QPalette
        palette = QApplication.palette()
        for role, color in palette_data.items():
            if role in ['ChartBackground']: continue
            role_enum = getattr(QPalette, role)
            palette.setColor(role_enum, color)
        
        QApplication.setPalette(palette)
        
        # 2. Define Gradient Colors for QSS
        bg_start = palette_data['Window'].name()
        bg_end = palette_data['Base'].name()
        tab_bg = palette_data['AlternateBase'].name()
        highlight_color = palette_data['Highlight'].name()
        text_color = palette_data['Text'].name()

        # 3. Apply QSS with Gradient
        self.setStyleSheet(f"""
            QWidget {{ 
                /* Gradient for the main window background */
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 {bg_start}, stop:1 {bg_end});
            }}
            
            QLabel#welcome_label {{ color: {text_color}; }}
            
            QTabWidget::pane {{ 
                border: 1px solid {highlight_color}; 
                border-radius: 5px; 
                background: {bg_end};
            }}
            QTabBar::tab {{
                background: {tab_bg}; 
                border: 1px solid #7F8C8D;
                border-bottom-color: {tab_bg};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                padding: 10px 15px;
                min-width: 100px;
            }}
            QTabBar::tab:selected {{
                background: {highlight_color};
                color: {DARK_MODE_PALETTE['ButtonText'].name()}; 
                border-color: {highlight_color};
            }}
            
            QListWidget {{
                border: 1px solid #7F8C8D;
                border-radius: 8px;
                padding: 5px;
                background-color: {bg_end};
            }}
            
            QPushButton {{
                border-radius: 8px;
                font-weight: bold;
                padding: 5px;
            }}
            
            QGroupBox {{
                border: 2px solid {highlight_color}; 
                border-radius: 10px; 
                margin-top: 10px;
                padding-top: 15px;
                font-weight: bold;
                background: {bg_end}; /* Ensure group boxes are solid color */
            }}
        """)


        # 4. Update chart background and redraw
        if hasattr(self, 'completion_canvas'):
            self.completion_canvas.figure.patch.set_facecolor(palette_data['ChartBackground'])
            self.priority_canvas.figure.patch.set_facecolor(palette_data['ChartBackground'])
            if hasattr(self, 'habit_canvas'):
                 self.habit_canvas.figure.patch.set_facecolor(palette_data['ChartBackground'])
            self.draw_dashboard()
        
        self.current_theme = theme_name

    def _toggle_theme(self):
        if self.current_theme == 'Light':
            self.apply_theme('Dark')
            self.theme_button.setText("Theme (Ctrl+T) [Dark]")
        else:
            self.apply_theme('Light')
            self.theme_button.setText("Theme (Ctrl+T) [Light]")


    # ====================================================================
    # Task & Dashboard Tab Setup (Dual Chart Logic)
    # ====================================================================

    def setup_task_dashboard_tab(self):
        task_tab = QWidget()
        task_layout = QVBoxLayout(task_tab)
        task_layout.setContentsMargins(15, 15, 15, 15)
        
        self.setup_task_input_and_filters(task_layout)

        content_layout = QHBoxLayout()
        
        self.setup_task_dashboard_charts(content_layout) # Renamed to differentiate
        
        list_control_widget = QWidget()
        list_vbox = QVBoxLayout(list_control_widget)
        
        self.task_list_widget = QListWidget()
        self.task_list_widget.setFont(QFont("Arial", 14))
        list_vbox.addWidget(self.task_list_widget)
        self.setup_control_buttons(list_vbox)
        
        content_layout.addWidget(list_control_widget, 1)
        
        task_layout.addLayout(content_layout)
        self.tab_widget.addTab(task_tab, "Tasks & Dashboard")

    # Renamed/Modified setup_dashboard
    def setup_task_dashboard_charts(self, parent_layout):
        dashboard_group = QGroupBox("Task Analytics")
        
        dashboard_grid = QGridLayout()
        
        self.completion_canvas = MplCanvas(self, width=2.5, height=2.5)
        dashboard_grid.addWidget(self.completion_canvas, 0, 0)
        
        self.priority_canvas = MplCanvas(self, width=2.5, height=2.5)
        dashboard_grid.addWidget(self.priority_canvas, 0, 1)
        
        dashboard_group.setLayout(dashboard_grid)
        parent_layout.addWidget(dashboard_group, 1)


    # --- Dual Dashboard Draw Logic ---
    def draw_dashboard(self):
        stats = self.task_manager.get_statistics()
        label_color = DARK_MODE_PALETTE['Text'] if self.current_theme == 'Dark' else LIGHT_MODE_PALETTE['Text']

        # --- Chart 1: Completion Rate ---
        self.completion_canvas.axes.cla() 
        labels = ['Completed', 'Pending']
        sizes = [stats['completed'], stats['pending']]
        
        if stats['total'] > 0:
            self.completion_canvas.axes.pie(
                sizes, labels=labels, autopct='%1.1f%%', startangle=90,
                colors=['#2ECC71', '#E74C3C'], wedgeprops={'linewidth': 1, 'edgecolor': 'white'},
                textprops={'color': label_color.name()} 
            )
            self.completion_canvas.axes.axis('equal')
            completion_rate = (stats['completed'] / stats['total']) * 100
            self.completion_canvas.axes.set_title(
                f"Completion: {completion_rate:.1f}%", fontsize=10, fontweight='bold', color=label_color.name()
            )
        else:
            self.completion_canvas.axes.text(0.5, 0.5, 'No Data', 
                                             horizontalalignment='center', verticalalignment='center', 
                                             transform=self.completion_canvas.axes.transAxes, color=label_color.name())
            
        self.completion_canvas.draw()
        
        # --- Chart 2: Priority Breakdown (Pending Tasks Only) ---
        self.priority_canvas.axes.cla() 
        p_counts = stats['priority_counts']
        p_labels = [f'{p} ({p_counts[p]})' for p in p_counts if p_counts[p] > 0]
        p_sizes = [p_counts[p] for p in p_counts if p_counts[p] > 0]
        p_colors = ['#E74C3C', '#F1C40F', '#2ECC71'] 
        
        if sum(p_sizes) > 0:
            self.priority_canvas.axes.pie(
                p_sizes, labels=p_labels, autopct='%1.1f%%', startangle=90,
                colors=p_colors, wedgeprops={'linewidth': 1, 'edgecolor': 'white'},
                textprops={'color': label_color.name()} 
            )
            self.priority_canvas.axes.axis('equal')
            self.priority_canvas.axes.set_title(
                "Pending by Priority", fontsize=10, fontweight='bold', color=label_color.name()
            )
        else:
            self.priority_canvas.axes.text(0.5, 0.5, 'No Pending Tasks!', 
                                           horizontalalignment='center', verticalalignment='center', 
                                           transform=self.priority_canvas.axes.transAxes, color=label_color.name())
            
        self.priority_canvas.draw()
    
    # --- Habit Dashboard Draw Logic (NEW) ---
    def draw_habit_dashboard(self):
        stats = self.habit_manager.get_all_habit_completion_history()
        self.habit_canvas.axes.cla()
        
        label_color = DARK_MODE_PALETTE['Text'] if self.current_theme == 'Dark' else LIGHT_MODE_PALETTE['Text']
        
        if stats['dates']:
            # Calculate total completion per day
            daily_completion = [sum(stats['history'][habit_name][i] for habit_name in stats['history'])
                                for i in range(len(stats['dates']))]
            
            # Map daily completion count to a normalized value (e.g., if max is 2, normalize 1 to 0.5)
            max_habits = len(stats['history'])
            
            # Use Bar Chart to show recent progress
            self.habit_canvas.axes.bar(
                stats['dates_short'], daily_completion, color='#1ABC9C' # Teal for habits
            )
            
            self.habit_canvas.axes.set_ylim(0, max_habits + 0.5)
            self.habit_canvas.axes.tick_params(axis='x', rotation=45, colors=label_color.name())
            self.habit_canvas.axes.tick_params(axis='y', colors=label_color.name())
            self.habit_canvas.axes.set_title(
                f"Habit Completion (Last {len(stats['dates'])} Days)", 
                fontsize=10, fontweight='bold', color=label_color.name()
            )
            self.habit_canvas.axes.set_ylabel("Habits Completed", color=label_color.name())
            
        else:
            self.habit_canvas.axes.text(0.5, 0.5, 'No Habit Data!', 
                                        horizontalalignment='center', verticalalignment='center', 
                                        transform=self.habit_canvas.axes.transAxes, color=label_color.name())

        self.habit_canvas.draw()
    
    # --- Other Methods (Unchanged Logic) ---
    # ... (setup_task_input_and_filters, _toggle_recurrence_input, setup_control_buttons, get_priority_color) ...

    def setup_task_input_and_filters(self, parent_layout):
        
        input_and_filter_group = QGroupBox("Task Management")
        
        grid_layout = QGridLayout()

        # --- Row 0: Input Description, Priority, and Date Picker ---
        
        self.task_description_input = QLineEdit()
        self.task_description_input.setPlaceholderText("Enter task description...")
        grid_layout.addWidget(self.task_description_input, 0, 0, 1, 1) 

        self.task_priority_combo = QComboBox()
        self.task_priority_combo.addItems(["High", "Medium", "Low"])
        grid_layout.addWidget(self.task_priority_combo, 0, 1)

        self.task_due_date_input = QDateEdit()
        self.task_due_date_input.setCalendarPopup(True) 
        self.task_due_date_input.setMinimumDate(QDate.currentDate())
        self.task_due_date_input.setDate(QDate.currentDate())
        grid_layout.addWidget(self.task_due_date_input, 0, 2)

        add_button = QPushButton("Add Task (Ctrl+A)")
        add_button.setStyleSheet(
            """QPushButton { background-color: #2ECC71; color: white; border-radius: 8px; }
               QPushButton:hover { background-color: #27AE60; }"""
        )
        add_button.clicked.connect(self.add_task_handler)
        add_button.setShortcut(QKeySequence("Ctrl+A"))
        grid_layout.addWidget(add_button, 0, 3)
        
        # --- Row 1: Recurrence Controls ---
        
        self.is_recurring_checkbox = QCheckBox("Recurring Task?")
        self.is_recurring_checkbox.setStyleSheet("margin-left: 5px; font-weight: bold;")
        self.is_recurring_checkbox.stateChanged.connect(self._toggle_recurrence_input)
        grid_layout.addWidget(self.is_recurring_checkbox, 1, 0)
        
        self.recurrence_frequency_combo = QComboBox()
        self.recurrence_frequency_combo.addItems(["Daily", "Weekly", "Monthly"])
        grid_layout.addWidget(self.recurrence_frequency_combo, 1, 1)
        
        self.recurrence_frequency_combo.hide()
        
        # --- Row 2: Filters ---
        
        grid_layout.addWidget(QLabel("Filter Status:"), 2, 0)
        self.status_filter_combo = QComboBox()
        self.status_filter_combo.addItems(["All", "Pending", "Complete"])
        self.status_filter_combo.currentIndexChanged.connect(self.populate_task_list)
        grid_layout.addWidget(self.status_filter_combo, 2, 1)
        
        grid_layout.addWidget(QLabel("Filter Priority:"), 2, 2)
        self.priority_filter_combo = QComboBox()
        self.priority_filter_combo.addItems(["All", "High", "Medium", "Low"])
        grid_layout.addWidget(self.priority_filter_combo, 2, 3)

        input_and_filter_group.setLayout(grid_layout)
        parent_layout.addWidget(input_and_filter_group)
        
    def _toggle_recurrence_input(self, state):
        if state == Qt.Checked:
            self.recurrence_frequency_combo.show()
        else:
            self.recurrence_frequency_combo.hide()


    def setup_control_buttons(self, parent_layout):
        button_layout = QHBoxLayout()
        button_layout.addStretch(1) 

        complete_button = QPushButton("Complete (Ctrl+C)")
        complete_button.setStyleSheet(
            """QPushButton { background-color: #3498DB; color: white; border-radius: 8px; }
               QPushButton:hover { background-color: #2980B9; }"""
        )
        complete_button.clicked.connect(self.mark_complete_handler)
        complete_button.setShortcut(QKeySequence("Ctrl+C")) 
        button_layout.addWidget(complete_button)

        delete_button = QPushButton("Delete (Ctrl+D)")
        delete_button.setStyleSheet(
            """QPushButton { background-color: #E74C3C; color: white; border-radius: 8px; }
               QPushButton:hover { background-color: #C0392B; }"""
        )
        delete_button.clicked.connect(self.delete_task_handler)
        delete_button.setShortcut(QKeySequence("Ctrl+D"))
        button_layout.addWidget(delete_button)
        
        parent_layout.addLayout(button_layout)
        
    def get_priority_color(self, priority):
        if priority == "High": return QColor("#E74C3C") 
        elif priority == "Medium": return QColor("#F1C40F") 
        else: return QColor("#2ECC71") 

    def populate_task_list(self):
        self.task_list_widget.clear() 
        
        status_filter = self.status_filter_combo.currentText()
        priority_filter = self.priority_filter_combo.currentText()
        
        sorted_tasks = self.task_manager.get_all_tasks(
            status_filter=status_filter,
            priority_filter=priority_filter
        )
        
        today = date.today()

        for task in sorted_tasks:
            recurrence_tag = f" [R-{task.recurrence_frequency[0]}]" if task.is_recurring else ""
            item_text = f"[{task.status.upper()}] ({task.priority}) {task.description}{recurrence_tag}"
            
            item = QListWidgetItem(item_text)
            base_font = QFont("Arial", 14) 
            
            # --- Apply Styling and Highlighting ---
            
            if task.status == "Complete":
                item.setForeground(QColor("#7F8C8D")) 
                base_font.setStrikeOut(True)
            elif task.due_date and task.due_date < today:
                item.setForeground(QColor("#C0392B")) 
                base_font.setWeight(QFont.Bold)
            elif task.is_recurring:
                item.setForeground(QColor("#8E44AD")) 
                base_font.setWeight(QFont.Bold)
            else:
                item.setForeground(self.get_priority_color(task.priority))


            item.setFont(base_font)
            
            if task.due_date:
                item_text += f" (Due: {task.due_date.strftime('%b %d')})"
            
            item.setData(TASK_OBJECT_ROLE, task)
            self.task_list_widget.addItem(item)
    
    # --- Task Handlers (Unchanged) ---

    def get_selected_task(self):
        selected_items = self.task_list_widget.selectedItems()
        if not selected_items: return None
        return selected_items[0].data(TASK_OBJECT_ROLE) 

    def add_task_handler(self):
        description = self.task_description_input.text().strip()
        priority = self.task_priority_combo.currentText()
        is_recurring = self.is_recurring_checkbox.isChecked()
        recurrence_frequency = self.recurrence_frequency_combo.currentText() if is_recurring else None
        
        due_date_qdate = self.task_due_date_input.date()
        due_date_py = date(due_date_qdate.year(), due_date_qdate.month(), due_date_qdate.day())
        
        if not description:
            QMessageBox.warning(self, "Input Error", "Please enter a description for the task.")
            return

        self.task_manager.add_task(
            description, priority, due_date_py, is_recurring, recurrence_frequency
        )
        
        self.task_description_input.clear()
        self.is_recurring_checkbox.setChecked(False)
        self.populate_task_list()
        self.draw_dashboard() 

    def mark_complete_handler(self):
        task_to_complete = self.get_selected_task()
        if not task_to_complete:
            QMessageBox.warning(self, "Selection Error", "Please select a task to mark as complete.")
            return
        
        if task_to_complete.status == "Complete" and not task_to_complete.is_recurring:
            QMessageBox.information(self, "Status", f"Task '{task_to_complete.description}' is already complete.")
            return

        self.task_manager.mark_complete(task_to_complete.id) 
        self.populate_task_list()
        self.draw_dashboard() 
        QMessageBox.information(self, "Success", "Task marked complete!")

    def delete_task_handler(self):
        task_to_delete = self.get_selected_task()
        if not task_to_delete:
            QMessageBox.warning(self, "Selection Error", "Please select a task to delete.")
            return

        reply = QMessageBox.question(self, 'Confirm Deletion', 
                                     f"Are you sure you want to delete the task: '{task_to_delete.description}'?", 
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            self.task_manager.delete_task(task_to_delete.id)
            self.populate_task_list()
            self.draw_dashboard() 
            QMessageBox.information(self, "Success", "Task deleted successfully.")
            
    # ====================================================================
    # Dashboard Drawing (Task & Habit)
    # ====================================================================
    
    def setup_habit_dashboard_charts(self, parent_layout):
        dashboard_group = QGroupBox("Habit Consistency (Last 7 Days)")
        
        # Grid for the single bar chart
        dashboard_grid = QGridLayout()
        self.habit_canvas = MplCanvas(self, width=5, height=4)
        dashboard_grid.addWidget(self.habit_canvas, 0, 0)
        
        dashboard_group.setLayout(dashboard_grid)
        parent_layout.addWidget(dashboard_group, 1)

    def draw_dashboard(self):
        stats = self.task_manager.get_statistics()
        label_color = DARK_MODE_PALETTE['Text'] if self.current_theme == 'Dark' else LIGHT_MODE_PALETTE['Text']

        # --- Chart 1: Completion Rate ---
        self.completion_canvas.axes.cla() 
        labels = ['Completed', 'Pending']
        sizes = [stats['completed'], stats['pending']]
        
        if stats['total'] > 0:
            self.completion_canvas.axes.pie(
                sizes, labels=labels, autopct='%1.1f%%', startangle=90,
                colors=['#2ECC71', '#E74C3C'], wedgeprops={'linewidth': 1, 'edgecolor': 'white'},
                textprops={'color': label_color.name()} 
            )
            self.completion_canvas.axes.axis('equal')
            completion_rate = (stats['completed'] / stats['total']) * 100
            self.completion_canvas.axes.set_title(
                f"Completion: {completion_rate:.1f}%", fontsize=10, fontweight='bold', color=label_color.name()
            )
        else:
            self.completion_canvas.axes.text(0.5, 0.5, 'No Data', 
                                             horizontalalignment='center', verticalalignment='center', 
                                             transform=self.completion_canvas.axes.transAxes, color=label_color.name())
            
        self.completion_canvas.draw()
        
        # --- Chart 2: Priority Breakdown (Pending Tasks Only) ---
        self.priority_canvas.axes.cla() 
        p_counts = stats['priority_counts']
        p_labels = [f'{p} ({p_counts[p]})' for p in p_counts if p_counts[p] > 0]
        p_sizes = [p_counts[p] for p in p_counts if p_counts[p] > 0]
        p_colors = ['#E74C3C', '#F1C40F', '#2ECC71'] 
        
        if sum(p_sizes) > 0:
            self.priority_canvas.axes.pie(
                p_sizes, labels=p_labels, autopct='%1.1f%%', startangle=90,
                colors=p_colors, wedgeprops={'linewidth': 1, 'edgecolor': 'white'},
                textprops={'color': label_color.name()} 
            )
            self.priority_canvas.axes.axis('equal')
            self.priority_canvas.axes.set_title(
                "Pending by Priority", fontsize=10, fontweight='bold', color=label_color.name()
            )
        else:
            self.priority_canvas.axes.text(0.5, 0.5, 'No Pending Tasks!', 
                                           horizontalalignment='center', verticalalignment='center', 
                                           transform=self.priority_canvas.axes.transAxes, color=label_color.name())
            
        self.priority_canvas.draw()
        
        # Call habit dashboard draw method
        self.draw_habit_dashboard()

    def draw_habit_dashboard(self):
        stats = self.habit_manager.get_all_habit_completion_history()
        self.habit_canvas.axes.cla()
        
        label_color = DARK_MODE_PALETTE['Text'] if self.current_theme == 'Dark' else LIGHT_MODE_PALETTE['Text']
        
        if stats['dates']:
            # Calculate total completion per day
            daily_completion = [sum(stats['history'][habit_name][i] for habit_name in stats['history'])
                                for i in range(len(stats['dates']))]
            
            max_habits = len(stats['history'])

            self.habit_canvas.axes.bar(
                stats['dates_short'], daily_completion, color='#1ABC9C'
            )
            
            self.habit_canvas.axes.set_ylim(0, max_habits + 0.5)
            self.habit_canvas.axes.tick_params(axis='x', rotation=45, colors=label_color.name())
            self.habit_canvas.axes.tick_params(axis='y', colors=label_color.name())
            self.habit_canvas.axes.set_title(
                f"Habit Completion (Last {len(stats['dates'])} Days)", 
                fontsize=10, fontweight='bold', color=label_color.name()
            )
            self.habit_canvas.axes.set_ylabel("Habits Completed", color=label_color.name())
            
            # Ensure background of Matplotlib area respects theme
            self.habit_canvas.figure.patch.set_facecolor(DARK_MODE_PALETTE['ChartBackground'] if self.current_theme == 'Dark' else LIGHT_MODE_PALETTE['ChartBackground'])
            
        else:
            self.habit_canvas.axes.text(0.5, 0.5, 'No Habit Data!', 
                                        horizontalalignment='center', verticalalignment='center', 
                                        transform=self.habit_canvas.axes.transAxes, color=label_color.name())

        self.habit_canvas.draw()
    
    # ====================================================================
    # Habit Tracker Tab Setup
    # ====================================================================

    def setup_habit_tab(self):
        habit_tab = QWidget()
        habit_layout = QHBoxLayout(habit_tab) # Use QHBoxLayout to put list and chart side-by-side
        habit_layout.setContentsMargins(15, 15, 15, 15)
        
        # --- Left Side: Input and List ---
        list_input_vbox = QVBoxLayout()
        
        # Input Group
        habit_input_group = QGroupBox("Add New Habit")
        habit_input_layout = QHBoxLayout()
        
        self.habit_description_input = QLineEdit()
        self.habit_description_input.setPlaceholderText("e.g., Drink 8 glasses of water")
        habit_input_layout.addWidget(self.habit_description_input, 4)

        add_habit_button = QPushButton("Add Habit")
        add_habit_button.setStyleSheet(
            """QPushButton { background-color: #9B59B6; color: white; border-radius: 8px; }
               QPushButton:hover { background-color: #8E44AD; }"""
        )
        add_habit_button.clicked.connect(self.add_habit_handler)
        habit_input_layout.addWidget(add_habit_button, 1)
        
        habit_input_group.setLayout(habit_input_layout)
        list_input_vbox.addWidget(habit_input_group)
        
        # List and Control
        self.habit_list_widget = QListWidget()
        self.habit_list_widget.setFont(QFont("Arial", 14))
        # Ensure that selection changes trigger dashboard redraw
        self.habit_list_widget.setSelectionMode(QAbstractItemView.SingleSelection)
        self.habit_list_widget.selectionModel().selectionChanged.connect(self.draw_habit_dashboard)
        list_input_vbox.addWidget(self.habit_list_widget)

        habit_control_layout = QHBoxLayout()
        habit_control_layout.addStretch(1)

        check_in_button = QPushButton("Check In (Today)")
        check_in_button.setStyleSheet(
            """QPushButton { background-color: #1ABC9C; color: white; border-radius: 8px; }
               QPushButton:hover { background-color: #16A085; }"""
        )
        check_in_button.clicked.connect(self.habit_check_in_handler)
        habit_control_layout.addWidget(check_in_button)

        list_input_vbox.addLayout(habit_control_layout)
        
        # Add list and input to the main tab layout
        habit_layout.addLayout(list_input_vbox, 1)
        
        # --- Right Side: Habit Dashboard ---
        self.setup_habit_dashboard_charts(habit_layout)

        self.tab_widget.addTab(habit_tab, "Habit Tracker")

    # --- Habit Tracker Handlers (Unchanged Logic) ---

    def add_habit_handler(self):
        description = self.habit_description_input.text().strip()
        if not description:
            QMessageBox.warning(self, "Input Error", "Please enter a description for the habit.")
            return

        self.habit_manager.add_habit(description)
        self.habit_description_input.clear()
        self.populate_habit_list()
        self.draw_habit_dashboard()
        self.save_data()

    def habit_check_in_handler(self):
        selected_items = self.habit_list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a habit to check in.")
            return

        habit_to_check = selected_items[0].data(TASK_OBJECT_ROLE)
        
        if self.habit_manager.check_in(habit_to_check.id):
            QMessageBox.information(self, "Success", f"Habit '{habit_to_check.description}' logged for today!")
            self.populate_habit_list()
            self.draw_habit_dashboard()
            self.save_data()
        else:
             QMessageBox.information(self, "Status", f"Habit '{habit_to_check.description}' was already logged today.")


    def populate_habit_list(self):
        self.habit_list_widget.clear()
        
        habits_data = self.habit_manager.get_all_habits_with_status()
        
        for data in habits_data:
            item_text = f"✅ {data['description']} (🔥 {data['streak']} day streak)"
            item = QListWidgetItem(item_text)
            
            item.setFont(QFont("Arial", 14))
            
            if data['is_completed_today']:
                item.setForeground(QColor("#16A085"))
            else:
                item.setForeground(QColor("#7F8C8D"))
                
            item.setData(TASK_OBJECT_ROLE, data['object']) 
            self.habit_list_widget.addItem(item)


if __name__ == "__main__":
    # Fix DPI issue and set Qt backend
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = os.path.dirname(QCoreApplication.libraryPaths()[0])
    os.environ['QT_AUTO_SCREEN_SCALE_FACTOR'] = '1'
    plt.switch_backend('QtAgg') 
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion") 

    main_window = ToDoApp()
    main_window.show()
    
    sys.exit(app.exec())