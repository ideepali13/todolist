import uuid
import json
import os
from datetime import datetime, date, timedelta

# Define a custom integer role for PySide6 to store the object
TASK_OBJECT_ROLE = 1001

# --- Task Classes ---

class Task:
    """Represents a single To-Do Task with priority and due date."""
    def __init__(self, description, priority="Medium", due_date=None, 
                 is_recurring=False, recurrence_frequency=None, last_completed_date=None):
        
        self.id = uuid.uuid4() 
        self.description = description
        self.status = "Pending"
        self.priority = priority
        self.is_recurring = is_recurring
        self.recurrence_frequency = recurrence_frequency # 'Daily', 'Weekly', 'Monthly'
        self.last_completed_date = last_completed_date 

        if due_date and isinstance(due_date, str):
            try:
                self.due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
            except ValueError:
                self.due_date = None
        elif isinstance(due_date, date):
            self.due_date = due_date
        else:
            self.due_date = None
        
        self.created_at = datetime.now()

    def to_dict(self):
        return {
            'id': str(self.id),
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat(),
            'is_recurring': self.is_recurring,
            'recurrence_frequency': self.recurrence_frequency,
            'last_completed_date': self.last_completed_date.isoformat() if self.last_completed_date else None,
        }

    @classmethod
    def from_dict(cls, data):
        due_date = date.fromisoformat(data['due_date']) if data['due_date'] else None
        last_completed_date = date.fromisoformat(data['last_completed_date']) if data.get('last_completed_date') else None
        
        task = cls(
            data['description'], 
            data['priority'], 
            due_date,
            is_recurring=data.get('is_recurring', False),
            recurrence_frequency=data.get('recurrence_frequency'),
            last_completed_date=last_completed_date
        )
        task.id = uuid.UUID(data['id'])
        task.status = data['status']
        task.created_at = datetime.fromisoformat(data['created_at'])
        return task


class TaskManager:
    """Manages the collection of Task objects, including statistics and filtering."""
    def __init__(self):
        self.tasks = []
        
    # --- CRUD Methods ---
    
    def add_task(self, description, priority="Medium", due_date=None, 
                 is_recurring=False, recurrence_frequency=None):
        
        last_completed = date.today() if is_recurring else None
        
        new_task = Task(description, priority, due_date, is_recurring, 
                        recurrence_frequency, last_completed)
        self.tasks.append(new_task)

    def get_all_tasks(self, sort_by='priority', status_filter='All', priority_filter='All'):
        
        # 1. Apply Filtering
        filtered_tasks = self.tasks
        
        if status_filter != 'All':
            if status_filter == 'Pending':
                filtered_tasks = [t for t in filtered_tasks if t.status == 'Pending']
            elif status_filter == 'Complete':
                filtered_tasks = [t for t in filtered_tasks if t.status == 'Complete']
                
        if priority_filter != 'All':
            filtered_tasks = [t for t in filtered_tasks if t.priority == priority_filter]
            
        # 2. Apply Sorting
        priority_map = {'High': 3, 'Medium': 2, 'Low': 1}
        
        sorted_tasks = sorted(
            filtered_tasks,
            key=lambda t: priority_map.get(t.priority, 0),
            reverse=True
        )
        return sorted_tasks

    def mark_complete(self, task_id):
        for task in self.tasks:
            if task.id == task_id:
                if task.is_recurring:
                    task.status = "Complete"
                    task.last_completed_date = date.today()
                else:
                    task.status = "Complete"
                return True
        return False
        
    def check_and_regenerate_recurring_tasks(self):
        today = date.today()
        
        for task in self.tasks:
            if task.is_recurring and task.status == 'Complete':
                last_done = task.last_completed_date
                
                should_regenerate = False
                
                if task.recurrence_frequency == 'Daily' and (today - last_done).days >= 1:
                    should_regenerate = True
                
                elif task.recurrence_frequency == 'Weekly' and (today - last_done).days >= 7:
                    should_regenerate = True
                    
                elif task.recurrence_frequency == 'Monthly':
                    if today.year > last_done.year or (today.year == last_done.year and today.month > last_done.month):
                        should_regenerate = True
                
                if should_regenerate:
                    task.status = 'Pending'
                    
    # --- Persistence and Stats methods ---

    def get_statistics(self):
        total_tasks = len(self.tasks)
        completed_tasks = sum(1 for task in self.tasks if task.status == 'Complete')
        pending_tasks = total_tasks - completed_tasks

        priority_counts = {'High': 0, 'Medium': 0, 'Low': 0}
        for task in self.tasks:
            if task.status == 'Pending':
                priority_counts[task.priority] = priority_counts.get(task.priority, 0) + 1
        
        return {
            'total': total_tasks,
            'completed': completed_tasks,
            'pending': pending_tasks,
            'priority_counts': priority_counts
        }
        
    def to_dict(self):
        return {'tasks': [t.to_dict() for t in self.tasks]}

    @classmethod
    def from_dict(cls, data):
        manager = cls()
        manager.tasks = [Task.from_dict(t_data) for t_data in data.get('tasks', [])]
        return manager


# --- Habit Classes ---

class Habit:
    """Represents a single Habit with a log of completion dates."""
    def __init__(self, description):
        self.id = uuid.uuid4()
        self.description = description
        self.log = [] 
        self.created_at = datetime.now().date()

    def to_dict(self):
        return {
            'id': str(self.id),
            'description': self.description,
            'log': [d.isoformat() for d in self.log],
            'created_at': self.created_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data):
        habit = cls(data['description'])
        habit.id = uuid.UUID(data['id'])
        habit.log = [date.fromisoformat(d) for d in data['log']]
        habit.created_at = date.fromisoformat(data['created_at'])
        return habit


class HabitManager:
    """Manages the collection of Habit objects."""
    def __init__(self):
        self.habits = []

    def add_habit(self, description):
        new_habit = Habit(description)
        self.habits.append(new_habit)
        
    def check_in(self, habit_id, check_date=None):
        check_date = check_date if check_date else datetime.now().date()
        
        for habit in self.habits:
            if habit.id == habit_id:
                if check_date not in habit.log:
                    habit.log.append(check_date)
                    habit.log.sort() 
                    return True
        return False

    def get_streak(self, habit):
        """Calculates the current consecutive daily streak."""
        if not habit.log:
            return 0

        logged_dates = sorted(list(set(habit.log)), reverse=True)
        if not logged_dates:
            return 0
            
        today = datetime.now().date()
        streak = 0
        
        current_date = today
        if current_date not in logged_dates and (current_date - timedelta(days=1)) in logged_dates:
            current_date -= timedelta(days=1)
        elif current_date not in logged_dates:
             return 0

        for d in logged_dates:
            if d == current_date:
                streak += 1
                current_date -= timedelta(days=1)
            elif d < current_date:
                break
        
        return streak
        
    # --- NEW METHOD FOR HABIT DASHBOARD ---
    def get_all_habit_completion_history(self, num_days=7):
        """Calculates completion status for all habits over the last N days."""
        today = date.today()
        dates = [today - timedelta(days=i) for i in range(num_days - 1, -1, -1)] # Get last 7 days
        dates_short = [d.strftime('%a') for d in dates]

        history = {}

        for habit in self.habits:
            habit_history = []
            for d in dates:
                is_completed = 1 if d in habit.log else 0
                habit_history.append(is_completed)
            history[habit.description] = habit_history

        return {
            'dates': dates,
            'dates_short': dates_short,
            'history': history
        }


    def get_all_habits_with_status(self):
        """Returns habits list with today's status and current streak."""
        today = datetime.now().date()
        
        results = []
        for habit in self.habits:
            streak = self.get_streak(habit)
            is_completed_today = today in habit.log
            
            results.append({
                'object': habit,
                'description': habit.description,
                'is_completed_today': is_completed_today,
                'streak': streak
            })
        return results
        
    # --- Persistence Methods ---
    
    def to_dict(self):
        return {'habits': [h.to_dict() for h in self.habits]}

    @classmethod
    def from_dict(cls, data):
        manager = cls()
        manager.habits = [Habit.from_dict(h_data) for h_data in data.get('habits', [])]
        return manager