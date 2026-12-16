"""User, Project and Task classes."""


def required(value, field):
    """Return value without extra spaces, rejecting empty text."""
    value = str(value).strip()
    if not value:
        raise ValueError(f"{field} cannot be empty")
    return value


class Record:
    """Base class that keeps a collection and counts IDs."""

    def __init_subclass__(cls):
        """Give every subclass its own list and ID counter."""
        cls.all = []
        cls.next_id = 1

    def __init__(self, id=None):
        """Assign an ID and add the object to its collection."""
        cls = type(self)
        self.id = cls.next_id if id is None else id
        cls.next_id = max(cls.next_id, self.id + 1)
        cls.all.append(self)

    @classmethod
    def clear(cls):
        """Empty the collection before loading."""
        cls.all.clear()
        cls.next_id = 1

    @classmethod
    def find(cls, value):
        """Find by name or title, ignoring case."""
        for item in cls.all:
            if item.label.lower() == value.strip().lower():
                return item
        raise ValueError(f"{cls.__name__} '{value}' not found")

    @classmethod
    def exists(cls, value):
        """Check whether a name or title is already used."""
        return any(i.label.lower() == value.strip().lower() for i in cls.all)

    def to_dict(self):
        """Convert to JSON data, dropping the underscore of properties."""
        return {key.lstrip("_"): value for key, value in vars(self).items()}


class Person:
    """Anyone with a name and email."""

    def __init__(self, name, email=""):
        """Set the name and email."""
        self.name = name
        self.email = email

    @property
    def name(self):
        """The person's name."""
        return self._name

    @name.setter
    def name(self, value):
        """Reject empty names."""
        self._name = required(value, "Name")

    @property
    def email(self):
        """The person's email."""
        return self._email

    @email.setter
    def email(self, value):
        """Check the email format."""
        if value and "@" not in value:
            raise ValueError("Email must contain @")
        self._email = value


class User(Person, Record):
    """A user who has many projects."""

    def __init__(self, name, email="", id=None):
        """Create a user."""
        Person.__init__(self, name, email)
        Record.__init__(self, id)

    @property
    def label(self):
        """Text used for searching."""
        return self.name

    def projects(self):
        """All projects owned by this user."""
        return [p for p in Project.all if p.user == self.name]

    def __str__(self):
        """Readable form."""
        return f"{self.name} <{self.email or 'no email'}>"


class Project(Record):
    """A project that has many tasks."""

    def __init__(self, title, user, description="", due_date="", id=None):
        """Create a project."""
        self.title = title
        self.user = user
        self.description = description
        self.due_date = due_date
        super().__init__(id)

    @property
    def title(self):
        """The project title."""
        return self._title

    @title.setter
    def title(self, value):
        """Reject empty titles."""
        self._title = required(value, "Title")

    @property
    def label(self):
        """Text used for searching."""
        return self.title

    def tasks(self):
        """All tasks in this project."""
        return [t for t in Task.all if t.project == self.title]

    def __str__(self):
        """Readable form."""
        return f"{self.title} ({self.user})"


class Task(Record):
    """A task with a status and assigned users."""

    STATUSES = ("pending", "in-progress", "complete")

    def __init__(self, title, project, status="pending",
                 assigned_to=None, id=None):
        """Create a task."""
        self.title = title
        self.project = project
        self.status = status
        self.assigned_to = list(assigned_to or [])
        super().__init__(id)

    @property
    def title(self):
        """The task title."""
        return self._title

    @title.setter
    def title(self, value):
        """Reject empty titles."""
        self._title = required(value, "Title")

    @property
    def status(self):
        """Progress of the task."""
        return self._status

    @status.setter
    def status(self, value):
        """Allow only known statuses."""
        if value not in self.STATUSES:
            raise ValueError(f"Status must be one of {self.STATUSES}")
        self._status = value

    @property
    def label(self):
        """Text used for searching."""
        return self.title

    def __str__(self):
        """Readable form."""
        return f"#{self.id} {self.title} [{self.status}]"
