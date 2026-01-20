"""
Germany boundary coordinates for map backdrop.
Simplified outline of Germany's borders for visualization.
"""

from typing import List, Tuple

# Simplified Germany border coordinates (lon, lat pairs)
# Traced clockwise from the northwest corner
GERMANY_BORDER: List[Tuple[float, float]] = [
    # Northwest - North Sea coast
    (6.90, 53.90),
    (7.20, 53.70),
    (7.50, 53.70),
    (8.00, 53.90),
    (8.50, 54.00),
    (8.80, 54.30),
    (8.60, 54.80),
    (9.00, 54.80),
    (9.40, 54.80),
    # Northeast - Baltic coast
    (9.90, 54.50),
    (10.20, 54.40),
    (10.80, 54.30),
    (11.00, 54.40),
    (11.50, 54.30),
    (12.00, 54.40),
    (12.50, 54.40),
    (13.00, 54.30),
    (13.50, 54.20),
    (14.00, 54.00),
    (14.20, 53.90),
    (14.40, 53.70),
    # East border - Poland
    (14.60, 53.40),
    (14.60, 53.00),
    (14.70, 52.60),
    (14.70, 52.30),
    (14.60, 52.00),
    (14.70, 51.70),
    (14.90, 51.50),
    (15.00, 51.20),
    (14.80, 51.00),
    # Southeast - Czech border
    (14.30, 50.90),
    (13.80, 50.70),
    (13.50, 50.60),
    (13.00, 50.50),
    (12.50, 50.30),
    (12.30, 50.20),
    (12.10, 50.30),
    (12.00, 49.90),
    (11.90, 49.50),
    (12.50, 49.30),
    (13.00, 49.00),
    (13.20, 48.80),
    (13.50, 48.60),
    (13.80, 48.50),
    # South - Austria border
    (13.50, 48.00),
    (13.00, 47.70),
    (12.70, 47.70),
    (12.20, 47.60),
    (11.80, 47.50),
    (11.40, 47.50),
    (11.00, 47.40),
    (10.50, 47.40),
    (10.20, 47.30),
    (9.80, 47.50),
    (9.60, 47.50),
    # Southwest - Swiss border
    (9.50, 47.50),
    (9.20, 47.60),
    (8.90, 47.60),
    (8.60, 47.60),
    (8.40, 47.60),
    (8.20, 47.60),
    (7.90, 47.60),
    (7.60, 47.60),
    (7.50, 47.60),
    (7.50, 47.80),
    (7.60, 48.00),
    # West - France border
    (7.80, 48.10),
    (8.00, 48.30),
    (8.20, 48.60),
    (8.10, 48.90),
    (7.80, 49.00),
    (7.50, 49.10),
    (7.40, 49.20),
    (7.00, 49.20),
    (6.80, 49.30),
    (6.50, 49.50),
    (6.40, 49.70),
    (6.30, 49.90),
    # West - Luxembourg/Belgium border
    (6.40, 50.00),
    (6.20, 50.10),
    (6.00, 50.20),
    (6.00, 50.40),
    (6.10, 50.50),
    (6.00, 50.70),
    (5.90, 50.80),
    (6.00, 51.00),
    (6.10, 51.20),
    # Northwest - Netherlands border
    (6.00, 51.50),
    (6.10, 51.80),
    (6.20, 52.00),
    (6.50, 52.20),
    (6.70, 52.50),
    (7.00, 52.60),
    (7.10, 52.80),
    (7.00, 53.00),
    (7.00, 53.30),
    (7.20, 53.50),
    # Close the loop
    (6.90, 53.90),
]


def get_germany_border_coords() -> Tuple[List[float], List[float]]:
    """Get Germany border as separate lon and lat lists."""
    lons = [coord[0] for coord in GERMANY_BORDER]
    lats = [coord[1] for coord in GERMANY_BORDER]
    return lons, lats


def get_germany_bbox() -> Tuple[float, float, float, float]:
    """Get bounding box (min_lon, max_lon, min_lat, max_lat)."""
    lons, lats = get_germany_border_coords()
    return min(lons), max(lons), min(lats), max(lats)
