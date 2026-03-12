"""
ipgeomap.py
"""
# TODO: Config init file
# TODO: from cli import _cli


from mapper import GeoLocator, distanceBetweenIPsMeters, IPsWithinRadius
from draw import saveHtml, createMap, createRadiusMap
from terminal import ipgeomapInfo, prPointInfo, prDistanceInfo, prIPsWithinRadius 


def main():

	ipgeomapInfo()

	DB_PATH = "GeoLite/MaxMind-DB/test-data/GeoLite2-City-Test.mmdb"

	IPs = [
		"2.125.160.216",
		"67.43.156.0",
		"81.2.69.142",
		"81.2.69.144",
		"81.2.69.160",
		"81.2.69.192",
		"89.160.20.112",
		"89.160.20.128",
		"175.16.199.0",
		"202.196.224.0",
	]


	centerIp = "81.2.69.142"
	candidates = [
		"2.125.160.216",
		"67.43.156.0",
		"81.2.69.142",
		"81.2.69.144",
		"81.2.69.160",
		"81.2.69.192",
		"89.160.20.112",
		"89.160.20.128",
		"175.16.199.0",
		"202.196.224.0",
	]

	# Create locator
	locator = GeoLocator(DB_PATH)

	# Lookup IPs
	points = locator.lookupMany(IPs)

	# Calc distance between two IPs
	distance, ip1, ip2 = distanceBetweenIPsMeters(locator, "2.125.160.216", "89.160.20.128")

	# Find all IPs from candidate list within given radius
	nearby, radiusM = IPsWithinRadius(locator, centerIp, candidates, radiusM=500_000)  # 500 km


	# Draw maps
	m1 = createMap(points, cluster=True, zoomStart=2)
	m2 = createRadiusMap(locator, centerIp, nearby, radiusM=500_000)  # 500 km

	# Close locator
	locator.close()


	# Save maps
	saveHtml(m1, "ip_locations.html")
	saveHtml(m2, "radius_map.html")


	# Print geolocations of IPs
	if points:
		prPointInfo(points)

	# Distance between two IPs in meter
	if distance:
		prDistanceInfo(distance, ip1, ip2)
	
	# IPs within radiusM around centerIP
	if nearby:
		prIPsWithinRadius(nearby, radiusM)


if __name__ == '__main__':
	main()
