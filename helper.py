"""
helper.py
"""
from typing import List, Tuple
import math


def haversineMeters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Great-circle distance between two points on Earth using the Haversine formula.
    
    Returns distance in meters
    """
    # Mean earth radius in meters
    R = 6_371_000.0

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2.0) ** 2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    return R * c


def getKm(meters: float) -> float:
	"""
	Returns kilometers (km) for given meters (m)
	"""
	return meters/1000


def getM(km: float) -> float:
	"""
	Returns meters (m) for given kilometers (km)
	"""
	return km*1000


