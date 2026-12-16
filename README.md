# Project Tracker

A command-line tool to manage users, projects and tasks, saved as JSON.

## Setup

    pipenv install --dev
    pipenv shell

## Commands

    python main.py add-user --name "Alex" --email alex@example.com
    python main.py list-users
    python main.py update-user --name "Alex" --email new@example.com
    python main.py add-project --user "Alex" --title "CLI Tool" --due "20 Dec 2026"
    python main.py list-projects --user "Alex" --search cli
    python main.py update-project --title "CLI Tool" --description "Team tool"
    python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "Alex"
    python main.py list-tasks --project "CLI Tool"
    python main.py update-task --id 1 --status in-progress
    python main.py complete-task --id 1

## Tests

    pytest

## Known issues

- Nothing can be deleted, and users and projects cannot be renamed.
- Two people writing at the same time can overwrite each other's changes.
