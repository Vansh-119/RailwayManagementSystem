"""
Base Model (Abstract)
---------------------
Provides an abstract interface that all domain models inherit from.
Demonstrates OOP abstraction.
"""

from abc import ABC, abstractmethod


class BaseModel(ABC):
    """
    Abstract base class for all domain models.

    Every model must implement:
        save()    – persist the object to the database
        delete()  – remove the object from the database
        to_dict() – return a plain-dict representation
    """

    @abstractmethod
    def save(self):
        """Persist the current object to the database."""
        pass

    @abstractmethod
    def delete(self):
        """Remove the current object from the database."""
        pass

    @abstractmethod
    def to_dict(self):
        """Return a dictionary representation of the object."""
        pass

    def __repr__(self):
        return f"<{self.__class__.__name__} {self.to_dict()}>"
