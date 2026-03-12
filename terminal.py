"""
terminal.py
"""
from typing import Optional, List

from mapper import GeoPoint, NearbyIP


def ipgeomapInfo() -> None:
	"""
	Prints welcome information
	"""
	print("*****************************************************************")
	print("********Welcome to ipgeomap, maps IP addresses to geodata********")
	#print("->  Type: 'ipgeomap.py --help' for information about client usage") # TODO
	print("*****************************************************************")
	print()
	

def prPointInfo(points: List[GeoPoint]) -> None:
	"""
	Prints information of all GeoPoints
	"""
	for point in points:
	    print("***************************")
	    print("*********New point*********")
	    print("***************************")
	    print(point.ip)
	    print(point.city, point.country)
	    print(point.latitude, point.longitude)
	    print()
	print()
	

def prDistanceInfo(distance: Optional[float], ip1: str, ip2: str) -> None:
	"""
	Prints distance between two IPs in meters
	"""
	if distance is None:
		print("Could not locate one or both IPs.")
	else:
		print(f"Distance between {ip1:>15} and {ip2:>15} is: {distance:.0f} meters")
	print()
	

def prIPsWithinRadius(nearby: List[NearbyIP], radiusM) -> None:
	"""
	Prints all IPs from candidates list within radiusM around centerIP
	"""
	print(f"IPs within radius {radiusM:>10.0f} m")
	for item in nearby:
		print(f"{item.ip:15}  {item.distanceM:10.0f} m   {item.city or '-'}, {item.country or '-'}")
	print()
	
	
