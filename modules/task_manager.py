
# Smart Study Planner - Task Management

def validate_task(name, subject, hours, deadline):
    if not name.strip():
        raise ValueError("Task name cannot be empty.")

    if not subject.strip():
        raise ValueError("Subject cannot be empty.")

    if hours <= 0:
        raise ValueError("Study hours must be positive.")

    if deadline <= 0:
        raise ValueError("Deadline must be positive.")

    return True
