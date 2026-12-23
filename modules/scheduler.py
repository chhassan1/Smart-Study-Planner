
# Smart Study Planner - CSP Scheduling Engine

def schedule_tasks(tasks, available_days, max_daily_hours=4):
    """
    Create a study schedule using CSP and backtracking.

    Each task must contain:
    name, hours, deadline
    """

    if available_days <= 0 or max_daily_hours <= 0:
        raise ValueError("Days and daily hours must be positive.")

    for task in tasks:
        if task["hours"] <= 0:
            raise ValueError("Task hours must be positive.")

        if not 1 <= task["deadline"] <= available_days:
            raise ValueError("Task deadline is outside available days.")

        if task["hours"] > max_daily_hours:
            return None

    # Sort tasks by earliest deadline first
    ordered_tasks = sorted(
        tasks,
        key=lambda task: (task["deadline"], -task["hours"])
    )

    daily_hours = {day: 0 for day in range(1, available_days + 1)}
    schedule = []

    def backtrack(index):

        # All tasks have been assigned
        if index == len(ordered_tasks):
            return True

        task = ordered_tasks[index]

        # Try assigning the task to each valid day
        for day in range(1, task["deadline"] + 1):

            if daily_hours[day] + task["hours"] <= max_daily_hours:

                daily_hours[day] += task["hours"]

                schedule.append({
                    "task": task["name"],
                    "day": day,
                    "hours": task["hours"]
                })

                if backtrack(index + 1):
                    return True

                # Backtrack if assignment fails
                schedule.pop()
                daily_hours[day] -= task["hours"]

        return False

    if backtrack(0):
        return schedule

    return None
