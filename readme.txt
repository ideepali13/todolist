
**Slide 1: Title Slide**
*   **Title:** Advanced Productivity Tracker: Task Manager & Habit Builder
*   **Subtitle:** A Python-based GUI Application using PySide6
*   **Presented by:** [Your Name]
*   **Project Guide/Context:** [College Name / Internship Name]

**Slide 2: Introduction & Problem Statement**
*   **The Problem:** Managing daily tasks and building habits is difficult without centralized tracking. Paper lists get lost; simple apps lack data visualization.
*   **The Solution:** A desktop application that combines Task Management, Habit Tracking, and Visual Analytics into one interface.
*   **Goal:** To build a persistent, user-friendly tool using Python.

**Slide 3: Technology Stack**
*   **Language:** Python 3.10+
*   **GUI Framework:** PySide6 (Qt for Python) - chosen for modern widgets and robustness.
*   **Visualization:** Matplotlib - used for dynamic Pie Charts and Bar Graphs.
*   **Data Storage:** JSON (JavaScript Object Notation) - for lightweight, human-readable local data persistence.

**Slide 4: System Architecture (MVC Pattern)**
*   *Include a simple diagram or text explaining:*
    *   **Backend (`data_model.py`):** Handles logic (Task/Habit classes), calculations, and file I/O.
    *   **Frontend (`todo_app.py`):** Handles UI components, Layouts, and User Interaction.
    *   **Separation of Concerns:** Keeps the code clean and maintainable.

**Slide 5: Core Features**
*   **CRUD Operations:** Create, Read, Update, and Delete tasks.
*   **Smart Filtering:** Filter by Status (Pending/Complete) or Priority (High/Med/Low).
*   **Scheduling:** Date Picker for deadlines and Recurrence logic (Daily/Weekly/Monthly).
*   **Persistence:** Data is automatically saved and loaded; nothing is lost on close.

**Slide 6: Feature Spotlight - Habit Tracking**
*   Dedicated tab for building positive habits.
*   **Daily Check-ins:** Simple button click to log progress.
*   **Streak Logic:** Backend algorithm calculates consecutive days.
*   **Visual History:** Bar chart showing performance over the last 7 days.

**Slide 7: Feature Spotlight - Analytics Dashboard**
*   **Dual Visualization:**
    1.  **Completion Rate:** Pie chart showing Completed vs. Pending.
    2.  **Priority Breakdown:** Pie chart showing High vs. Medium vs. Low tasks.
*   **Real-time Updates:** Charts redraw instantly when data changes.

**Slide 8: UI/UX & Theming**
*   **Custom QSS (Qt Style Sheets):** CSS-like styling for a modern look.
*   **Theme Switcher:** One-click toggle between **Dark Mode** (Navy/Blue) and **Light Mode** (Cream/Peach).
*   **Visual Cues:**
    *   Red text for Overdue tasks.
    *   Purple text for Recurring tasks.
    *   Strikethrough for Completed items.

**Slide 9: Challenges & Solutions**
*   *Challenge:* Integrating Matplotlib with PySide6.
    *   *Solution:* Used `FigureCanvasQTAgg` to embed plots as widgets.
*   *Challenge:* Managing High-DPI scaling.
    *   *Solution:* Configured Qt environment variables for crisp rendering.
*   *Challenge:* Handling Recurrence.
    *   *Solution:* Logic to check "Last Completed Date" vs. "Today" on app startup.

**Slide 10: Future Scope**
*   Cloud Synchronization (Firebase/SQL).
*   Push Notifications for due dates.
*   Export reports to PDF/Excel.
*   Gamification elements (XP/Levels).

**Slide 11: Conclusion**
*   Successfully built a robust desktop application.
*   Demonstrated mastery of Object-Oriented Programming (OOP) in Python.
*   Created a tool that solves real-world productivity issues.

**Slide 12: Thank You / Q&A**
*   "Thank you for listening."
*   "Any Questions?"









### **Title Page**
*   **Project Name:** Advanced Productivity Tracker
*   **Submitted by:** [Your Name]
*   **Date:** [Date]

### **1. Abstract**
This project aims to develop a comprehensive desktop application for personal productivity using Python. The application, "Productivity Tracker," integrates a To-Do List with priority management, scheduling, and a Habit Tracker with streak calculation. Built using the PySide6 framework for the GUI and Matplotlib for data visualization, the application features a modern, responsive interface with Dark/Light theme switching. It ensures data persistence using JSON, allowing users to track their progress over time reliably.

### **2. Introduction**
In the modern fast-paced environment, task management is crucial. While many mobile apps exist, robust desktop solutions that combine tasks, habits, and analytics are often expensive or overly complex. This project bridges that gap by creating a lightweight, Python-based tool that offers professional features like recurring tasks, advanced filtering, and visual dashboards in a user-friendly package.

### **3. System Requirements**
*   **Operating System:** Windows 10/11, macOS, or Linux.
*   **Software Requirements:**
    *   Python 3.10 or higher.
    *   Libraries: `PySide6`, `matplotlib`.
*   **Hardware:** Minimal requirements (runs on any standard PC/Laptop).

### **4. System Design & Implementation**
The project follows a modular structure:

**4.1. Data Model (`data_model.py`)**
This file acts as the backend. It contains:
*   `Task` Class: Stores attributes like ID, description, priority, due date, and recurrence info.
*   `Habit` Class: Stores habit logs and creation dates.
*   `TaskManager` & `HabitManager`: Handle the business logic (Adding, Deleting, Sorting, Calculating Streaks, JSON Serialization).

**4.2. User Interface (`todo_app.py`)**
This file handles the frontend. It uses:
*   `QTabWidget`: To separate Tasks and Habits.
*   `QListWidget`: To display items with custom coloring (Red for high priority, etc.).
*   `Matplotlib Canvas`: Embedded widgets to render real-time charts.
*   `QSS Styling`: Custom CSS applied to widgets for the Blue/Peach gradient themes.

### **5. Key Features**
1.  **Task Management:** Users can add tasks with priorities (High/Med/Low) and due dates.
2.  **Smart Recurrence:** Tasks can be set to repeat Daily, Weekly, or Monthly. The system automatically regenerates them based on the last completion date.
3.  **Habit Tracking:** A separate module to track daily habits. It visualizes consistency using a bar chart of the last 7 days.
4.  **Dual Dashboard:** Visualizes completion rates and priority distribution to help users make informed decisions.
5.  **Data Persistence:** Uses `productivity_data.json` to save state instantly.

### **6. Testing & Results**
*   **Unit Testing:** Verified that the `get_streak()` algorithm correctly calculates streaks across months.
*   **UI Testing:** Verified that switching themes updates all widgets, including the chart backgrounds, without restarting the app.
*   **Data Integrity:** Confirmed that closing the app and reopening it restores all tasks and habit logs accurately.

### **7. Conclusion**
The Advanced Productivity Tracker successfully demonstrates the power of Python for GUI development. By leveraging PySide6 and Matplotlib, the application provides a professional user experience. The inclusion of recurring tasks and visual analytics distinguishes it from basic to-do lists, making it a viable tool for daily use.

### **8. References**
*   Python Documentation (python.org)
*   Qt for Python (PySide6) Documentation
*   Matplotlib User Guide

---

### 💡 Tips for your Demo/Presentation

1.  **Run the App Live:** Don't just show screenshots. Open the app, add a task, check a habit, and show the chart updating instantly.
2.  **Show the Theme Switch:** Judges/Teachers love UI polish. Click the "Theme (Ctrl+T)" button to show off the Blue/Peach gradients.
3.  **Mention the JSON file:** Open the `productivity_data.json` file in Notepad during the demo to prove that data is actually being saved. It shows you understand backend file handling.
