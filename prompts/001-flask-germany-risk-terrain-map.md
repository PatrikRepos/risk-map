<objective>
Build a Flask web application that displays an interactive 3D terrain map of Germany where terrain elevation represents the percentage deviation of fire hazard insurance prices compared to competitors.

This is a demonstration tool with synthetic data. Higher elevations indicate areas where company prices are higher than competitors; valleys/depressions indicate areas where prices are lower.
</objective>

<context>
- Python Flask application for insurance pricing visualization demo
- Target audience: Internal stakeholders, sales demos, competitive analysis presentations
- Geographic granularity: German postal codes (PLZ - Postleitzahlen)
- Visualization: Interactive 3D terrain using Plotly
- Price deviation range: -30% to +30% (company vs competitors)
- Fire hazard insurance pricing specifically

Read @CLAUDE.md for project conventions (uv for package management, type hints, etc.)
</context>

<requirements>
<functional>
1. Flask backend serving a single-page application
2. 3D terrain visualization of Germany using Plotly (surface plot or mesh3d)
3. Elevation values mapped to price deviation percentages:
   - Peaks (+30%): Company prices significantly higher than competitors
   - Sea level (0%): Prices match competitors
   - Valleys (-30%): Company prices lower than competitors
4. Interactive click functionality: clicking on a region shows detailed breakdown
   - PLZ code
   - Company price (synthetic)
   - Competitor average price (synthetic)
   - Percentage deviation
   - Risk factors contributing to the price
5. Hover tooltips showing PLZ and deviation percentage
6. Color gradient from green (lower prices) through white (neutral) to red (higher prices)
</functional>

<synthetic_data>
Generate realistic synthetic data for German PLZ codes:
- Use actual German PLZ structure (5 digits, starting with 0-9 based on region)
- Include ~100-200 representative PLZ codes covering all major regions
- Generate price deviations using a pattern that creates visually interesting terrain:
  - Urban centers (Berlin 10xxx, Munich 80xxx, Hamburg 20xxx) - varied pricing
  - Rural areas - generally lower deviation
  - Flood-prone areas (river valleys) - higher fire risk correlation
  - Industrial zones - specific pricing patterns
- Store synthetic data in a Python module or JSON file
</synthetic_data>

<visualization>
- Use Plotly's surface or mesh3d for 3D terrain
- Germany outline/boundaries should be recognizable
- Smooth interpolation between PLZ data points to create continuous terrain
- Camera controls: rotate, zoom, pan
- Responsive design for different screen sizes
</visualization>
</requirements>

<technical_specifications>
<stack>
- Python 3.11+ with Flask
- Plotly for 3D visualization (plotly.js via CDN or bundled)
- No database required - synthetic data in-memory or JSON
- uv for package management
</stack>

<project_structure>
./
  app.py                    # Flask application entry point
  static/
    js/
      map.js               # Plotly visualization and interaction logic
    css/
      styles.css           # Styling for the application
  templates/
    index.html             # Main template with Plotly container
  data/
    synthetic_plz_data.py  # Synthetic PLZ pricing data generator
    germany_plz_coords.py  # PLZ coordinate mapping (lat/lon centers)
  pyproject.toml           # uv project configuration
</project_structure>

<api_endpoints>
- GET / : Serve main visualization page
- GET /api/terrain-data : Return 3D terrain mesh data for Plotly
- GET /api/plz/<plz_code> : Return detailed breakdown for specific PLZ
</api_endpoints>
</technical_specifications>

<implementation_steps>
1. Initialize project with uv and create pyproject.toml with Flask and plotly dependencies
2. Create synthetic PLZ data generator with realistic German postal code distribution
3. Create coordinate mapping for PLZ codes (approximate lat/lon centers)
4. Build Flask app with routes for serving the page and API endpoints
5. Create index.html template with Plotly container and detail panel
6. Implement JavaScript for:
   - Fetching and rendering 3D terrain
   - Click event handling for detailed breakdown
   - Hover tooltips
7. Style the application with CSS
8. Test the complete flow
</implementation_steps>

<constraints>
- Use keyword arguments in function calls for clarity
- Type hints on all functions
- No external geographic data services - generate/embed all coordinates
- Keep dependencies minimal - only Flask and plotly required
- Synthetic data should be deterministic (seeded random) for consistent demos
</constraints>

<output>
Create all files in the project structure above with relative paths:
- `./app.py`
- `./static/js/map.js`
- `./static/css/styles.css`
- `./templates/index.html`
- `./data/synthetic_plz_data.py`
- `./data/germany_plz_coords.py`
- `./pyproject.toml`
</output>

<verification>
After implementation:
1. Run `uv sync` to install dependencies
2. Run `uv run python app.py` to start the Flask server
3. Open browser to http://localhost:5000
4. Verify 3D terrain renders with Germany shape visible
5. Test hover shows PLZ and deviation
6. Test click shows detailed breakdown panel
7. Test camera controls (rotate, zoom, pan)
</verification>

<success_criteria>
- Flask app starts without errors
- 3D terrain visualization loads and displays Germany shape
- Elevation clearly represents price deviation (-30% to +30%)
- Color gradient correctly maps: green (low) -> white (neutral) -> red (high)
- Clicking any region shows detailed PLZ breakdown
- Hover tooltips display PLZ code and deviation percentage
- Synthetic data covers representative German regions
</success_criteria>
