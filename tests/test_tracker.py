import pytest

from main import main
from models import Project, Task, User
from utils import storage


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "data.json"
    monkeypatch.setenv("TRACKER_FILE", str(path))
    return path


def run(command):
    return main(command.split())


def test_validation():
    with pytest.raises(ValueError):
        User(" ")
    with pytest.raises(ValueError):
        User("Alex", "bad")
    with pytest.raises(ValueError):
        Task("A", "B", status="unknown")


def test_workflow(data_file):
    assert run("add-user --name Alex") == 0
    assert run("add-project --user alex --title CLI --due 2026-01-05") == 0
    assert run("add-task --project cli --title Build --assign Alex") == 0
    assert run("complete-task --id 1") == 0
    assert run("update-user --name Alex --email alex@example.com") == 0
    assert run("update-project --title CLI --description New") == 0
    assert run("update-task --id 1 --title Ship") == 0
    storage.load(data_file)
    assert User.find("Alex").projects()[0].due_date == "2026-01-05"
    task = Project.find("CLI").tasks()[0]
    assert (task.title, task.status, task.id) == ("Ship", "complete", 1)


def test_errors(data_file):
    assert run("add-project --user Nobody --title X") == 1
    assert run("complete-task --id 9") == 1
    assert run("list-users") == 0
    data_file.write_text("not json")
    assert run("list-users") == 1
