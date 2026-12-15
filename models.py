"""Parcel classes and hub operations for Vaigai Parcel Service."""

import math
import re


class InvalidStatusError(Exception):
    """Raised when a parcel status change is not allowed."""


# AI-assisted (Codex), checked by me
class Parcel:
    """Base class for a parcel booking."""

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or re.fullmatch(r"VPS\d{4}", parcel_id) is None:
            raise ValueError(f"Invalid parcel id: {parcel_id}")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("sender must not be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("destination must not be empty")
        if (
            isinstance(weight_kg, bool)
            or not isinstance(weight_kg, (int, float))
            or weight_kg <= 0
            or weight_kg > 30
        ):
            raise ValueError("weight_kg must be a number greater than 0 and at most 30")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return the weight rounded up to a whole kg, with a minimum of 1."""
        return max(math.ceil(self.weight_kg), 1)

    def charge(self):
        """Calculate the parcel charge."""
        raise NotImplementedError

    def advance(self):
        """Move the parcel to its next valid status."""
        transitions = {
            "BOOKED": "IN_TRANSIT",
            "IN_TRANSIT": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED",
        }
        if self.status not in transitions:
            raise InvalidStatusError(f"Cannot advance parcel from {self.status}")
        self.status = transitions[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Mark an in-transit parcel as returned."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return parcel from {self.status}")
        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        """Return the parcel details as a dictionary."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        """Return a readable parcel representation."""
        return (
            f"{type(self).__name__}({self.parcel_id!r}, {self.destination!r}, "
            f"{self.weight_kg} kg, {self.status})"
        )


# AI-assisted (Codex), checked by me
class StandardParcel(Parcel):
    """A standard service parcel."""

    service = "standard"

    def charge(self):
        """Calculate the standard parcel charge."""
        return 40 + 20 * self.billable_kg()


# AI-assisted (Codex), checked by me
class ExpressParcel(Parcel):
    """An express service parcel."""

    service = "express"

    def charge(self):
        """Calculate the express parcel charge."""
        return 60 + 30 * self.billable_kg()


# AI-assisted (Codex), checked by me
class FragileParcel(StandardParcel):
    """A fragile parcel with standard charge plus handling."""

    service = "fragile"

    def charge(self):
        """Calculate the fragile parcel charge."""
        return super().charge() + 25


# AI-assisted (Codex), checked by me
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the parcel subclass selected by service."""
    classes = {
        "standard": StandardParcel,
        "express": ExpressParcel,
        "fragile": FragileParcel,
    }
    if not isinstance(service, str):
        raise ValueError(f"Unknown service: {service}")
    parcel_class = classes.get(service.strip().lower())
    if parcel_class is None:
        raise ValueError(f"Unknown service: {service}")
    return parcel_class(parcel_id, sender, destination, weight_kg)


# AI-assisted (Codex), checked by me
class Hub:
    """Store parcels and provide simple reporting operations."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel, rejecting a repeated parcel ID."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return a parcel by ID, or None."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels for a destination in insertion order."""
        return [
            parcel
            for parcel in self._parcels.values()
            if parcel.destination == destination
        ]

    def count_by_status(self):
        """Return the number of parcels in each status."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return charges from parcels that are not returned."""
        return sum(
            parcel.charge()
            for parcel in self._parcels.values()
            if parcel.status != "RETURNED"
        )

    def __len__(self):
        """Return the number of stored parcels."""
        return len(self._parcels)

    def __iter__(self):
        """Iterate over parcels in insertion order."""
        return iter(self._parcels.values())
