"""
mapper.py
"""
from dataclasses import dataclass
from typing import Optional, Iterable, List, Tuple

import ipaddress

import geoip2.database
from geoip2.errors import AddressNotFoundError

import folium
from folium.plugins import MarkerCluster

from helper import haversineMeters


@dataclass(frozen=True)
class GeoPoint:
    ip: str
    latitude: float
    longitude: float
    city: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    postalCode: Optional[str] = None
    timezone: Optional[str] = None
    
    
class GeoLocator:
    """
    Offline IP geolocation using a MaxMind-compatible MMDB (e.g. GeoLite2-City).
    """
    def __init__(self, mmdbPath: str):
        self.mmdbPath = mmdbPath
        self._reader = geoip2.database.Reader(mmdbPath)

    def close(self) -> None:
        self._reader.close()

    def lookup(self, ip: str) -> Optional[GeoPoint]:
        """
        Lookup a single IP.
        
        Returns GeoPoint if found; otherwise None

        Returns None for:
          - invalid IP strings
          - private/reserved IP ranges
          - addresses not in the database
          - entries missing lat/lon
        """
        try:
            # Check if valid ip v4/v6 format
            ipaddress.ip_address(ip)

            resp = self._reader.city(ip)
            lat = resp.location.latitude
            lon = resp.location.longitude
            if lat is None or lon is None:
                return None

            region = None
            if resp.subdivisions and len(resp.subdivisions) > 0:
                region = resp.subdivisions[0].name

            return GeoPoint(
                ip=ip,
                latitude=float(lat),
                longitude=float(lon),
                city=getattr(resp.city, "name", None),
                region=region,
                country=getattr(resp.country, "name", None),
                postalCode=getattr(resp.postal, "code", None),
                timezone=getattr(resp.location, "time_zone", None),
            )
        except(ValueError, AddressNotFoundError):
            return None


    def lookupMany(self, IPs: Iterable[str]) -> List[GeoPoint]:
        out: List[GeoPoint] = []
        for ip in IPs:
            gp = self.lookup(ip)
            if gp is not None:
                out.append(gp)
        return out
        
        
def distanceBetweenIPsMeters(locator: "GeoLocator", ip1: str, ip2: str) -> Tuple[Optional[float], str, str]:
    """
    Returns distance in meters between ip1 and ip2, or None if either IP can't be located
    """
    p1 = locator.lookup(ip1)
    p2 = locator.lookup(ip2)

    if p1 is None or p2 is None:
        return None

    return haversineMeters(p1.latitude, p1.longitude, p2.latitude, p2.longitude), ip1, ip2
    
    
def _center(points: List[GeoPoint]) -> Tuple[float, float]:
	"""
	Returns geographical center for given GeoPoints
	"""
	lat = sum(p.latitude for p in points) / len(points)
	lon = sum(p.longitude for p in points) / len(points)
	return (lat, lon)


@dataclass(frozen=True)
class NearbyIP:
    ip: str
    distanceM: float
    latitude: float
    longitude: float
    city: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    

def IPsWithinRadius(
    locator: "GeoLocator",
    centerIp: str,
    candidateIPs: Iterable[str],
    radiusM: float,
    *,
    includeCenter: bool = False,
    dedupe: bool = True,
) -> Tuple[List[NearbyIP], float]:
    """
    Find all IPs (from candidateIPs) whose geolocated position lies within radiusM
    meters of centerIp.

    Returns a list of NearbyIP sorted by distance ascending, and radiusM

    Notes:
      - IP geolocation is approximate (often city-level). Distances are therefore approximate.
      - candidateIPs must be provided (e.g., IPs from logs). This does not scan the internet.
    """
    if radiusM < 0:
        raise ValueError("radiusM must be >= 0")

    center = locator.lookup(centerIp)
    if center is None:
        return []

    seen: set[str] = set()
    results: List[NearbyIP] = []

    for ip in candidateIPs:
        if not includeCenter and ip == centerIp:
            continue

        if dedupe:
            if ip in seen:
                continue
            seen.add(ip)

        p = locator.lookup(ip)
        if p is None:
            continue

        d = haversineMeters(center.latitude, center.longitude, p.latitude, p.longitude)
        if d <= radiusM:
            results.append(
                NearbyIP(
                    ip=p.ip,
                    distanceM=d,
                    latitude=p.latitude,
                    longitude=p.longitude,
                    city=p.city,
                    region=p.region,
                    country=p.country,
                )
            )

    results.sort(key=lambda x: x.distanceM)
    return results, radiusM
    
    
