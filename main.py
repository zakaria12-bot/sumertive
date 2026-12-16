"""CLI entry point."""
import argparse
import logging
import os
import sys

from models import Project, Task, User
from utils import storage
from utils.helpers import console, parse_date, show


def add_user(args):
    """Create a user."""
    if User.exists(args.name):
        raise ValueError("That user already exists")
    return f"Added user {User(args.name, args.email)}"


def list_users(args):
    """View all users."""
    show(["ID", "Name", "Email", "Projects"],
         [(u.id, u.name, u.email, len(u.projects())) for u in User.all])


def update_user(args):
    """Change a user's email."""
    user = User.find(args.name)
    user.email = args.email
    return f"Updated {user}"


def add_project(args):
    """Add a project to a user."""
    user = User.find(args.user)
    if Project.exists(args.title):
        raise ValueError("That project already exists")
    project = Project(args.title, user.name, args.description,
                      parse_date(args.due))
    return f"Added project {project}"


def list_projects(args):
    """View projects, filtered by user or search word."""
    projects = User.find(args.user).projects() if args.user else Project.all
    word = (args.search or "").lower()
    show(["Title", "User", "Due", "Description"],
         [(p.title, p.user, p.due_date, p.description)
          for p in projects if word in p.title.lower()])


def update_project(args):
    """Change a project's description or due date."""
    project = Project.find(args.title)
    if args.description is not None:
        project.description = args.description
    if args.due is not None:
        project.due_date = parse_date(args.due)
    return f"Updated {project}"


def add_task(args):
    """Add a task to a project."""
    project = Project.find(args.project)
    people = [User.find(name).name for name in args.assign]
    task = Task(args.title, project.title, assigned_to=people)
    return f"Added task #{task.id}"


def list_tasks(args):
    """View tasks, optionally for one project."""
    tasks = Project.find(args.project).tasks() if args.project else Task.all
    show(["ID", "Title", "Project", "Assigned to", "Status"],
         [(t.id, t.title, t.project, ", ".join(t.assigned_to), t.status)
          for t in tasks])


def get_task(task_id):
    """Find a task by ID."""
    for task in Task.all:
        if task.id == task_id:
            return task
    raise ValueError(f"Task {task_id} not found")


def update_task(args):
    """Change a task's title, status or people."""
    task = get_task(args.id)
    if args.title is not None:
        task.title = args.title
    if args.status:
        task.status = args.status
    for name in args.assign:
        user = User.find(name)
        if user.name not in task.assigned_to:
            task.assigned_to.append(user.name)
    return f"Updated {task.id}: {task.title} ({task.status})"


def complete_task(args):
    """Mark a task as complete."""
    task = get_task(args.id)
    task.status = "complete"
    return f"Completed task #{task.id}"


def build_parser():
    """Define every subcommand."""
    parser = argparse.ArgumentParser(description="Project management tool")
    subs = parser.add_subparsers(dest="command", required=True)

    def command(name, func, help_text):
        """Register one subcommand."""
        sub = subs.add_parser(name, help=help_text)
        sub.set_defaults(func=func)
        return sub

    p = command("add-user", add_user, "create a user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", default="")
    command("list-users", list_users, "view users")
    p = command("update-user", update_user, "change an email")
    p.add_argument("--name", required=True)
    p.add_argument("--email", required=True)
    p = command("add-project", add_project, "add a project")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--due", default="")
    p = command("list-projects", list_projects, "view or search projects")
    p.add_argument("--user")
    p.add_argument("--search")
    p = command("update-project", update_project, "change a project")
    p.add_argument("--title", required=True)
    p.add_argument("--description")
    p.add_argument("--due")
    p = command("add-task", add_task, "add a task")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--assign", nargs="+", default=[])
    p = command("list-tasks", list_tasks, "view tasks")
    p.add_argument("--project")
    p = command("update-task", update_task, "change a task")
    p.add_argument("--id", type=int, required=True)
    p.add_argument("--title")
    p.add_argument("--status", choices=Task.STATUSES)
    p.add_argument("--assign", nargs="+", default=[])
    p = command("complete-task", complete_task, "complete a task")
    p.add_argument("--id", type=int, required=True)
    return parser


def main(argv=None):
    """Load data, run one command and save changes."""
    args = build_parser().parse_args(argv)
    path = os.environ.get("TRACKER_FILE", "data/tracker.json")
    logging.basicConfig(filename="tracker.log",
                        format="%(asctime)s %(levelname)s %(message)s")
    try:
        storage.load(path)
        message = args.func(args)
        if message:  # only commands that change data return a message
            storage.save(path)
            console.print(message, style="green", markup=False)
        return 0
    except (ValueError, OverflowError, OSError) as error:
        logging.error("%s: %s", args.command, error)
        console.print(f"Error: {error}", style="red", markup=False)
        return 1


if __name__ == "__main__":
    sys.exit(main())
