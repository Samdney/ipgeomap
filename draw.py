"""
draw.py
"""
from typing import Optional, Iterable, List, Tuple

import folium
from folium.plugins import MarkerCluster

from mapper import GeoPoint, GeoLocator, NearbyIP, IPsWithinRadius, _center


def saveHtml(mapObj: folium.Map, path: str) -> str:
	"""
	Save map as html file
	
	Returns path
	"""
	mapObj.save(path)
	return path


def createMap(
    points: Iterable[GeoPoint],
    *,
    tiles: str = "OpenStreetMap",
    cluster: bool = True,
    zoomStart: int = 2,
    center: Optional[Tuple[float, float]] = None,
) -> folium.Map:
    """
    Create an interactive folium map with markers for each GeoPoint.

    - cluster=True groups dense points using MarkerCluster
    - center defaults to average lat/lon of points
    
    Returns: map
    """
    pts = list(points)

    if not pts:
        return folium.Map(location=(20, 0), zoom_start=zoomStart, tiles=tiles)

    if center is None:
        center = _center(pts)

    m = folium.Map(location=center, zoom_start=zoomStart, tiles=tiles)

    layer = MarkerCluster() if cluster else m
    if cluster:
        layer.add_to(m)

    for p in pts:
        labelParts = [p.ip]
        if p.city:
            labelParts.append(p.city)
        if p.region:
            labelParts.append(p.region)
        if p.country:
            labelParts.append(p.country)

        popup = " • ".join(labelParts)

        folium.Marker(
            location=(p.latitude, p.longitude),
            tooltip=p.ip,
            popup=popup,
        ).add_to(layer)

    return m


def createRadiusMap(
    locator: "GeoLocator",
    centerIp: str,
    nearby: List[NearbyIP],
    radiusM: float,
    *,
    tiles: str = "OpenStreetMap",
    zoomStart: int = 11,
    cluster: bool = True,
) -> folium.Map:
    """
    Create a folium map showing:
      - center IP marker
      - all nearby IPs within radiusM
      - a circle overlay with radiusM around the center

    Returns: map

    If centerIp can't be located, returns a world map and an empty list.
    """
    center = locator.lookup(centerIp)
    if center is None:
        # Fallback: empty world map
        m = folium.Map(location=(20, 0), zoom_start=2, tiles=tiles)
        return m
        
    # Map centered on the center IP
    m = folium.Map(location=(center.latitude, center.longitude), zoom_start=zoomStart, tiles=tiles)

    # Circle overlay (meters)
    folium.Circle(
        location=(center.latitude, center.longitude),
        radius=float(radiusM),
        fill=True,
        fill_opacity=0.08,
        opacity=0.9,
        popup=f"Radius: {radiusM:.0f} m",
    ).add_to(m)

    # Center marker (distinct)
    centerPopupParts = [center.ip]
    if center.city:
        centerPopupParts.append(center.city)
    if center.region:
        centerPopupParts.append(center.region)
    if center.country:
        centerPopupParts.append(center.country)
    centerPopup = " • ".join(centerPopupParts)

    folium.Marker(
        location=(center.latitude, center.longitude),
        tooltip=f"Center: {center.ip}",
        popup=centerPopup,
        icon=folium.Icon(icon="home"),  # center marker
    ).add_to(m)

    # Nearby markers (optionally clustered)
    layer = MarkerCluster().add_to(m) if cluster else m

    for item in nearby:
        popup = " • ".join(
            [item.ip, f"{item.distanceM:.0f} m"]
            + [x for x in [item.city, item.region, item.country] if x]
        )
        folium.Marker(
            location=(item.latitude, item.longitude),
            tooltip=f"{item.ip} ({item.distanceM:.0f} m)",
            popup=popup,
        ).add_to(layer)

    return m


