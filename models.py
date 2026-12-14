import math
import re


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is attempted."""


# AI-assisted (Gemini), checked by me
class Parcel:
    """Base class representing a Vaigai Parcel Service parcel."""

    service = "base"
    _NEXT_STATUS = {
        "BOOKED": "IN_TRANSIT",
        "IN_TRANSIT": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not re.fullmatch(r"VPS\d{4}", parcel_id):
            raise ValueError(f"Invalid parcel_id: {parcel_id}")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Invalid weight_kg: {weight_kg}")
        if not (0 < weight_kg <= 30):
            raise ValueError(f"weight_kg must be > 0 and <= 30, got {weight_kg}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return weight rounded up to the next whole kg, minimum 1 kg."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Calculate shipping charge in rupees."""
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        """Advance parcel to the next delivery stage."""
        if self.status not in self._NEXT_STATUS:
            raise InvalidStatusError(f"Cannot advance parcel from status {self.status}")
        self.status = self._NEXT_STATUS[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Mark parcel as RETURNED if currently in transit or out for delivery."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot mark parcel returned from status {self.status}")
        self.status = "RETURNED"
        self.history.append("RETURNED")

    def to_dict(self):
        """Return parcel details as a dictionary."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.parcel_id}', '{self.destination}', {self.weight_kg} kg, {self.status})"


class StandardParcel(Parcel):
    """Standard delivery parcel: Rs 40 + Rs 20 per billable kg."""

    service = "standard"

    def charge(self):
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Express delivery parcel: Rs 60 + Rs 30 per billable kg."""

    service = "express"

    def charge(self):
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile delivery parcel: Standard charge + Rs 25 handling."""

    service = "fragile"

    def charge(self):
        return super().charge() + 25


_SERVICE_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Factory function to create the right Parcel subclass from service name."""
    if not isinstance(service, str):
        raise ValueError(f"Unknown service: {service}")
    normalized = service.strip().lower()
    if normalized not in _SERVICE_CLASSES:
        raise ValueError(f"Unknown service: {service}")
    return _SERVICE_CLASSES[normalized](parcel_id, sender, destination, weight_kg)


# AI-assisted (Gemini), checked by me
class Hub:
    """Manages parcels at a Vaigai Parcel Service hub."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        counts = {}
        for p in self._parcels.values():
            counts[p.status] = counts.get(p.status, 0) + 1
        return counts

    def total_revenue(self):
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())