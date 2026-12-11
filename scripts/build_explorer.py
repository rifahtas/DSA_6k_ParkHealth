
import pandas as pd
import numpy as np
import geopandas as gpd
import folium
import branca.colormap as cm
import json

from branca.element import Element
from folium.plugins import Fullscreen
from pathlib import Path

output_dir = Path("visualizations/interactive")
output_dir.mkdir(exist_ok=True)

# ==========================================
# 1. LOAD GEOGRAPHIC DATA
# ==========================================

data = pd.read_csv(
    "data/integrated/Wayne_County_Merged_Data.csv",
    dtype={"GEOID": str}
)

counties = gpd.read_file(
    "zip://data/geographic/cb_2024_us_county_500k.zip"
)

michigan = counties.loc[
    counties["STATEFP"] == "26",
    ["NAME", "COUNTYFP", "geometry"]
].to_crs("EPSG:4326").copy()

michigan["Study_Area"] = (
    michigan["COUNTYFP"] == "163"
)

boundaries = gpd.read_file(
    "zip://data/geographic/tl_2024_26_tract.zip"
)

wayne = boundaries.loc[
    (boundaries["STATEFP"] == "26") &
    (boundaries["COUNTYFP"] == "163"),
    ["GEOID", "geometry"]
].to_crs("EPSG:4326").copy()

map_data = wayne.merge(
    data,
    on="GEOID",
    how="left",
    validate="one_to_one"
)

municipalities = gpd.read_file(
    "zip://data/geographic/tl_2024_26_cousub.zip"
)

municipalities = municipalities.loc[
    (municipalities["STATEFP"] == "26") &
    (municipalities["COUNTYFP"] == "163"),
    ["NAME", "NAMELSAD", "geometry"]
].to_crs("EPSG:4326").copy()

assert len(michigan) == 83
assert len(map_data) == 627

# Calculate population-adjusted availability

map_data["Parks_Per_1000_Adults"] = (
    map_data["Park_Count"] /
    map_data["Adult_Population"].where(
        map_data["Adult_Population"] > 0
    ) * 1000
)


# Identify municipal areas overlapping each census tract

tract_projected = map_data[
    ["GEOID", "geometry"]
].to_crs("EPSG:3078")

municipal_projected = municipalities[
    ["NAMELSAD", "geometry"]
].to_crs("EPSG:3078")

overlaps = gpd.overlay(
    tract_projected,
    municipal_projected,
    how="intersection",
    keep_geom_type=True
)

overlaps["Overlap_Area"] = overlaps.geometry.area

overlaps = overlaps.loc[
    overlaps["Overlap_Area"] > 0
].copy()

overlaps = overlaps.sort_values(
    "Overlap_Area",
    ascending=False
)

municipality_lookup = (
    overlaps.groupby("GEOID")["NAMELSAD"]
    .agg(lambda x: ", ".join(dict.fromkeys(x)))
)

map_data["Municipality_Overlap"] = (
    map_data["GEOID"]
    .map(municipality_lookup)
    .fillna("Not identified")
)

print("Municipal intersections calculated.")

# ==========================================
# 2. PREPARE DISPLAY VALUES
# ==========================================

def format_value(value, decimals=0, prefix="", suffix=""):
    if pd.isna(value):
        return "Not available"
    return f"{prefix}{value:,.{decimals}f}{suffix}"

map_data["Display_Parks"] = map_data["Park_Count"].apply(
    format_value
)

map_data["Display_Adjusted"] = (
    map_data["Parks_Per_1000_Adults"].apply(
        lambda x: format_value(x, 2)
    )
)

map_data["Display_Income"] = (
    map_data["Median_Household_Income"].apply(
        lambda x: format_value(x, prefix="$")
    )
)

map_data["Display_Inactivity"] = (
    map_data["Physical_Inactivity_Percent"].apply(
        lambda x: format_value(x, 1, suffix="%")
    )
)

map_data["Display_Population"] = (
    map_data["Adult_Population"].apply(format_value)
)

# ==========================================
# 3. CREATE MAP
# ==========================================

interactive_map = folium.Map(
    location=[44.5, -85.5],
    zoom_start=6,
    tiles=None,
    control_scale=False,
    zoom_snap=0.25,
    zoom_delta=0.5
)

Fullscreen(
    position="topleft",
    title="Fullscreen map",
    title_cancel="Exit fullscreen"
).add_to(interactive_map)

state_bounds = michigan.total_bounds.tolist()
county_bounds = wayne.total_bounds.tolist()

def leaflet_bounds(bounds):
    xmin, ymin, xmax, ymax = bounds
    return [[ymin, xmin], [ymax, xmax]]

interactive_map.fit_bounds(
    leaflet_bounds(state_bounds),
    padding=(45, 45)
)

# ==========================================
# 4. MICHIGAN STUDY AREA
# ==========================================

state_layer = folium.FeatureGroup(
    name="Michigan study area",
    control=False,
    show=True
)

def state_style(feature):
    selected = feature["properties"]["Study_Area"]

    return {
        "fillColor": "#215C55" if selected else "#DCE8E1",
        "color": "#FFFFFF",
        "weight": 1,
        "fillOpacity": 1
    }

state_geo = folium.GeoJson(
    michigan.to_json(),
    style_function=state_style,
    highlight_function=lambda feature: {
        "weight": 2,
        "color": "#215C55"
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["NAME"],
        aliases=["County:"]
    )
).add_to(state_layer)

# Permanent study-area label, visible only in the Michigan overview.
wayne_label_point = michigan.loc[michigan["Study_Area"]].to_crs("EPSG:3078").geometry.iloc[0].representative_point()
wayne_label_point = gpd.GeoSeries([wayne_label_point], crs="EPSG:3078").to_crs("EPSG:4326").iloc[0]
folium.Marker(
    [wayne_label_point.y, wayne_label_point.x],
    icon=folium.DivIcon(html='<div style="white-space:nowrap;color:#215C55;background:white;border:1px solid #215C55;border-radius:4px;padding:3px 6px;font:600 12px Arial;pointer-events:none">Wayne County</div>', icon_size=(100,24), icon_anchor=(-8,12)),
    interactive=False, keyboard=False
).add_to(state_layer)
state_layer.add_to(interactive_map)

# ==========================================
# 5. RESEARCH MEASUREMENT LAYERS
# ==========================================

metrics = {
    "parks": {
        "column": "Park_Count",
        "title": "Recorded park facilities",
        "colors": ["#EDF5EF", "#C3DDCE", "#87B99E", "#47896D", "#185C45"]
    },
    "adjusted": {
        "column": "Parks_Per_1000_Adults",
        "title": "Park records per 1,000 adults",
        "colors": [
            "#EDF5EF", "#C3DDCE", "#87B99E", "#47896D", "#185C45"
        ]
    },
    "income": {
        "column": "Median_Household_Income",
        "title": "Median household income ($)",
        "colors": ["#EDF6F2", "#CDE7DD", "#9BCDBD", "#65AB97", "#155B50"]
    },
    "health": {
        "column": "Physical_Inactivity_Percent",
        "title": "Adult physical inactivity (%)",
        "colors": ["#FBE5E5", "#F1B4B4", "#E57373", "#C62828", "#8B0000"]
    }
}

layers = {}
geo_layers = {}
legend_data = {}

fields = [
    "GEOID",
    "Municipality_Overlap",
    "Display_Parks",
    "Display_Adjusted",
    "Display_Income",
    "Income_Group",
    "Display_Inactivity",
    "Display_Population"
]

for key, spec in metrics.items():

    column = spec["column"]
    values = map_data[column].dropna()

    vmin = float(values.min())
    vmax = float(values.max())

    if key == "adjusted":

        scale = cm.StepColormap(
            colors=spec["colors"],
            index=[
                0, 0.5, 1, 2, 4,
                max(vmax, 4.001)
            ]
        )

        bins = [
            "0 to below 0.5",
            "0.5 to below 1",
            "1 to below 2",
            "2 to below 4",
            "4 or more"
        ]

    else:

        scale = cm.LinearColormap(
            colors=spec["colors"],
            vmin=vmin,
            vmax=vmax
        )

        bins = None

    legend_data[key] = {
        "title": spec["title"],
        "colors": spec["colors"],
        "min": format_value(vmin, 1),
        "max": format_value(vmax, 1),
        "bins": bins
    }

    def tract_style(feature, col=column, color_scale=scale):

        value = feature["properties"].get(col)

        color = (
            "#FFFFFF"
            if value is None or pd.isna(value)
            else color_scale(value)
        )

        return {
            "fillColor": color,
            "color": "#FFFFFF",
            "weight": 0.45,
            "fillOpacity": 1
        }

    layer = folium.FeatureGroup(
        name=spec["title"],
        control=False,
        show=False
    )

    geo = folium.GeoJson(
        map_data[
            list(dict.fromkeys(
                fields + [column, "geometry"]
            ))
        ].to_json(),
        style_function=tract_style,
        highlight_function=lambda feature: {
            "color": "#215C55",
            "weight": 2,
            "fillOpacity": 0.85
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["GEOID"],
            aliases=["Census tract ID:"]
        )
    ).add_to(layer)

    layer.add_to(interactive_map)

    layers[key] = layer.get_name()
    geo_layers[key] = geo.get_name()

# ==========================================
# 6. MUNICIPAL BOUNDARIES
# ==========================================

folium.map.CustomPane(
    "municipal",
    z_index=450,
    pointer_events=True
).add_to(interactive_map)

municipal_layer = folium.FeatureGroup(
    control=False,
    show=False
)

municipal_geo = folium.GeoJson(
    municipalities.to_json(),
    tooltip=folium.GeoJsonTooltip(
        fields=["NAMELSAD"],
        aliases=["Municipality:"],
        sticky=True
    ),
    pane="municipal",
    style_function=lambda feature: {
        "color": "#215C55",
        "weight": 0,
        "opacity": 0,
        "fill": False,
        "interactive": False
    }
).add_to(municipal_layer)

# Draw shared municipal edges only once, without changing official polygons.
from shapely.ops import unary_union
municipal_edges = unary_union(list(municipalities.geometry.boundary))
municipal_lines = folium.GeoJson(
    gpd.GeoSeries([municipal_edges], crs="EPSG:4326").to_json(),
    pane="municipal", interactive=False,
    style_function=lambda f: {"color":"#52645D", "weight":1.5, "opacity":1}
).add_to(municipal_layer)
municipal_layer.add_to(interactive_map)

# ==========================================
# 7. COMMUNITY LABELS
# ==========================================

major_names = {
    "Detroit", "Dearborn", "Livonia",
    "Canton", "Plymouth", "Westland",
    "Redford", "Taylor", "Romulus",
    "Belleville", "Trenton", "Grosse Ile"
}

major_labels = folium.FeatureGroup(
    control=False,
    show=False
)

minor_labels = folium.FeatureGroup(
    control=False,
    show=False
)

label_data = municipalities.to_crs(
    "EPSG:3078"
).copy()

label_data["geometry"] = (
    label_data.geometry.apply(lambda g: __import__("shapely").Point(__import__("shapely").maximum_inscribed_circle(g).coords[0]))
)

label_data = label_data.to_crs("EPSG:4326")

for _, row in label_data.iterrows():

    name = row["NAME"]

    if "township" in row["NAMELSAD"].lower():
        name += " Twp."
    point = row.geometry

    is_major = row["NAME"] in major_names

    font_size = 15 if name == "Detroit" else 10

    label = f"""
    <div style="
        font-size:{font_size}px;
        font-weight:700;
        color:#215C55;
        white-space:nowrap;
        text-align:center;
        text-shadow:
            -1px -1px 0 white,
             1px -1px 0 white,
            -1px  1px 0 white,
             1px  1px 0 white;
    ">{name}</div>
    """

    folium.Marker(
        [point.y, point.x],
        icon=folium.DivIcon(
            html=label,
            class_name="community-label",
            icon_size=(130, 20),
            icon_anchor=(65, 10)
        ),
        interactive=False,
        keyboard=False,
        municipality_name=row["NAMELSAD"]
    ).add_to(
        major_labels if is_major else minor_labels
    )

major_labels.add_to(interactive_map)
minor_labels.add_to(interactive_map)

# ==========================================
# 8. WEBSITE DESIGN
# ==========================================

css = """
<style>

.leaflet-container {
    background:#F2F7F5 !important;
    font-family:Arial,sans-serif;
}

.community-label {
    background:transparent !important;
    border:none !important;
    pointer-events:none !important;
}

.research-panel {
    position:fixed;
    z-index:999;
    background:white;
    border:1px solid #D4E4DC;
    border-radius:12px;
    padding:18px;
    box-shadow:0 4px 18px #215C5510;
    color:#215C55;
    font-family:Arial,sans-serif;
    box-sizing:border-box;
}

#research-title {
    top:15px;
    left:55px;
    width:240px;
}

#research-controls {
    top:15px;
    right:15px;
    width:270px;
    display:none;
}

#research-legend {
    bottom:25px;
    left:15px;
    width:255px;
    display:none;
}

#tract-details {
    bottom:25px;
    right:15px;
    width:270px;
    max-height:45vh;
    overflow-y:auto;
    display:none;
}

.research-panel h2 {
    font-size:21px;
    margin:0 0 8px;
    line-height:1.25;
}

.research-panel h3 {
    font-size:15px;
    margin:0 0 12px;
}

.research-panel p {
    font-size:12px;
    line-height:1.55;
    margin:8px 0;
}

.research-panel button {
    background:#215C55;
    color:white;
    border:0;
    padding:10px 12px;
    border-radius:6px;
    cursor:pointer;
    width:100%;
    margin-top:10px;
    font-weight:600;
}

.research-panel select {
    width:100%;
    padding:10px;
    border:1px solid #CCDCD3;
    border-radius:6px;
    background:white;
    color:#215C55;
}

.research-panel label {
    display:block;
    font-size:12px;
    margin:10px 0;
}

.stat-row {
    display:flex;
    justify-content:space-between;
    gap:10px;
    padding:9px 0;
    border-bottom:1px solid #D4E4DC;
    font-size:12px;
}

.stat-row strong {
    text-align:right;
}

.source-note {
    color:#62766F;
    font-size:10px !important;
}


#left-sidebar,#right-sidebar {position:fixed;top:0;bottom:0;width:270px;overflow:auto;padding:12px;box-sizing:border-box;background:#F2F7F5;z-index:999;}
#left-sidebar {left:0;} #right-sidebar {right:0;}
#left-sidebar .research-panel,#right-sidebar .research-panel {position:relative;inset:auto;width:100%;margin:0 0 12px;max-height:none;}
.research-map {position:absolute!important;left:270px!important;top:0!important;width:calc(100% - 540px)!important;height:100vh!important;}
.research-map.leaflet-fullscreen-on {left:0!important;width:100%!important;z-index:10000!important;}
#research-legend {padding:12px;}
.map-key {display:grid;grid-template-columns:24px 1fr;align-items:center;gap:8px;font-size:11px;margin:7px 0;line-height:1.3;}
.research-panel input[type=checkbox]{accent-color:#215C55;}
.research-panel select{font-size:12px;padding:8px 4px;}
#research-title{padding:12px;}
#research-title p{margin:5px 0;line-height:1.4;}
</style>
"""

interactive_map.get_root().header.add_child(
    Element(css)
)

panels = """
<div class="research-panel" id="research-title">

    <div style="font-size:10px;letter-spacing:1.5px;
                font-weight:bold;margin-bottom:8px;">
        DSA 6000 | GROUP 4
    </div>

    <h2>Geographic Explorer</h2>

    <div id="breadcrumb"
         style="font-size:12px;color:#62766F;">
        Michigan · Study Area
    </div>

    <div id="state-intro">

        <p>
            Explore the relationship between park
            availability, median household income and
            adult physical inactivity.
        </p>

        <p>
            Wayne County is the geographic focus of this study.
        </p>

        <p>
            <span style="color:#215C55;">&#9632;</span>
            Wayne County — Study area
        </p>

        <button onclick="enterWayne()">
            Explore Wayne County &#8594;
        </button>

    </div>

    <div id="county-intro" style="display:none;">

        <p><b>627 census tracts</b></p>

        <p>
            Census tracts are small statistical areas
            defined by the U.S. Census Bureau.
        </p>

        <p>
            Colored areas represent census tracts.
            Darker boundaries identify municipalities.
        </p>

        <p>
            Click a tract to view its statistics.
            Select a city or township from the dropdown. Zoom in to reveal labels that fit inside their official boundaries.
        </p>

        <button onclick="returnMichigan()">
            &#8592; Back to Michigan
        </button>

    </div>

    <p class="source-note">
        Geographic boundaries: U.S. Census Bureau,
        2024.
    </p>

</div>

<div class="research-panel" id="research-controls">

    <h3>Explore the data</h3>

    <label for="municipality-select">
        <b>Find a city or township</b>
    </label>

    <select id="municipality-select" onchange="selectMunicipality(this.value)">
        <option value="">All cities and townships</option>
    </select>

    <div id="municipality-status"
         style="font-size:11px;margin-bottom:12px;">
        All municipalities
    </div>

    <label for="metric-select">
        <b>Research measurement</b>
    </label>


    <select id="metric-select"
            onchange="changeMetric(this.value)">
        <option value="parks">Recorded park count</option>
        <option value="adjusted">Park records per 1,000 adults</option>
        <option value="income">Median household income ($)</option>
        <option value="health">Adult physical inactivity (%)</option>
    </select>

    <label>
        <input type="checkbox" id="boundary-toggle"
               checked onchange="updateOverlays()">
        City and township boundaries
    </label>

    <label>
        <input type="checkbox" id="label-toggle"
               checked onchange="updateOverlays()">
        Community names
    </label>

    <button onclick="resetCountyView()">
        Reset county view
    </button>

</div>

<div class="research-panel" id="research-legend">

    <h3 id="legend-title"></h3>

    <div id="legend-content"></div>

    <div class="map-key"><span style="background:#FFFFFF;border:1px solid #B5C5BC;height:12px"></span>Missing data</div>
    <div class="map-key"><span id="municipal-legend-line" style="border-top:2px solid #52645D"></span>City / township boundary</div>
    <div class="map-key"><span style="background:#AABBB1;height:12px;display:grid;align-items:center"><i style="border-top:1px solid white"></i></span>Census tract boundary</div>
    <div class="map-key"><span style="border-top:3px solid #8B0000"></span>Selected census tract</div>
    <div class="map-key"><span style="border-top:3px dashed #155B50"></span>Selected municipality</div>

</div>

<div class="research-panel" id="tract-details">

    <h3>Census tract profile</h3>

    <div id="tract-content"></div>

    <button onclick="closeTract()">
        Close profile
    </button>

</div>
"""

interactive_map.get_root().html.add_child(
    Element(panels)
)

# ==========================================
# 9. INTERACTIVE NAVIGATION
# ==========================================

script = r"""
window.addEventListener("load", function() {

    const map = __MAP__;
    const stateLayer = __STATE__;
    const stateGeo = __STATE_GEO__;

    const layers = __LAYERS__;
    const tractGeos = __TRACT_GEOS__;

    const municipal = __MUNICIPAL__;
    const municipalGeo = __MUNICIPAL_GEO__;
    const municipalLines = __MUNICIPAL_LINES__;

    const boundaryColors = {
        parks: "#52645D",
        adjusted: "#52645D",
        income: "#52645D",
        health: "#52645D"
    };
    const majorLabels = __MAJOR__;
    const minorLabels = __MINOR__;

    const legends = __LEGENDS__;

    const stateBounds = __STATE_BOUNDS__;
    const countyBounds = __COUNTY_BOUNDS__;

    let countyMode = false;
    let activeMetric = "parks";

    let selectedTract = null;
    let selectedMunicipality = null;

    const selectionPane = map.createPane(
        "researchSelection"
    );

    selectionPane.style.zIndex = 475;
    selectionPane.style.pointerEvents = "none";

    const tractSelection = L.geoJSON(null, {
        pane: "researchSelection",
        interactive: false,
        style: {
            color: "#8B0000",
            weight: 3.5,
            opacity: 1,
            fill: false
        }
    }).addTo(map);

    const municipalitySelection = L.geoJSON(null, {
        pane: "researchSelection",
        interactive: false,
        style: {
            color: "#155B50",
            dashArray: "7 3",
            weight: 3,
            opacity: 1,
            fill: false
        }
    }).addTo(map);

    function highlightTract(feature) {

        selectedTract = feature;

        tractSelection.clearLayers();
        tractSelection.addData(feature);
        tractSelection.bringToFront();
    }

    function clearSelections() {

        selectedTract = null;
        selectedMunicipality = null;

        tractSelection.clearLayers();
        municipalitySelection.clearLayers();

        document.getElementById(
            "municipality-select"
        ).value = "";

        document.getElementById(
            "municipality-status"
        ).textContent = "All municipalities";

        show("tract-details", false);
    }

    const municipalityIndex = {};

    municipalGeo.eachLayer(function(layer) {

        const name =
            layer.feature.properties.NAMELSAD;

        municipalityIndex[name] = layer;

        const option = document.createElement("option");

        option.value = name;
        option.textContent = name;

        document.getElementById(
            "municipality-select"
        ).appendChild(option);

    });

    const menu = document.getElementById("municipality-select");
    [...menu.options].slice(1).sort((a,b)=>a.text.localeCompare(b.text)).forEach(o=>menu.appendChild(o));
    window.selectMunicipality = function(name) {
        if (!name) { resetCountyView(); return; }

        const layer = municipalityIndex[name];

        if (!layer) return;

        selectedMunicipality = layer.feature;

        municipalitySelection.clearLayers();
        municipalitySelection.addData(layer.feature);

        tractSelection.clearLayers();
        selectedTract = null;

        show("tract-details", false);

        document.getElementById(
            "municipality-status"
        ).textContent = name;

        map.fitBounds(layer.getBounds(), {
            paddingTopLeft: [30, 30],
            paddingBottomRight: [30, 30],
            maxZoom: 14
        });

    };



    function show(id, visible) {
        document.getElementById(id).style.display =
            visible ? "block" : "none";
    }

    function toggleLayer(layer, visible) {

        if (visible && !map.hasLayer(layer)) {
            map.addLayer(layer);
        }

        if (!visible && map.hasLayer(layer)) {
            map.removeLayer(layer);
        }
    }

    function updateLegend(key) {

        const item = legends[key];

        document.getElementById(
            "legend-title"
        ).textContent = item.title;

        const content = document.getElementById(
            "legend-content"
        );

        if (item.bins) {

            content.innerHTML = item.bins.map(
                (label, i) =>
                '<div style="display:flex;gap:9px;' +
                'align-items:center;margin:7px 0;' +
                'font-size:11px;">' +
                '<span style="width:25px;height:14px;' +
                'background:' + item.colors[i] +
                ';border:1px solid #CCDCD3;"></span>' +
                label + '</div>'
            ).join("");

        } else {

            content.innerHTML =
                '<div style="height:18px;border-radius:4px;' +
                'background:linear-gradient(to right,' +
                item.colors.join(",") + ');"></div>' +
                '<div style="display:flex;' +
                'justify-content:space-between;' +
                'font-size:11px;margin-top:6px;">' +
                '<span>' + item.min + '</span>' +
                '<span>' + item.max + '</span></div>';
        }
    }


    function arrangeCityLabels() {

        const occupied = [];

        const markers = [...majorLabels.getLayers(), ...minorLabels.getLayers()];
        markers.sort((a,b)=> Number(b.options.municipalityName === selectedMunicipality?.properties.NAMELSAD)-Number(a.options.municipalityName === selectedMunicipality?.properties.NAMELSAD));

        markers.forEach(function(marker) {

            const element = marker.getElement();

            if (!element) return;

            element.style.visibility = "visible";

            const text = element.firstElementChild;

            if (!text) return;

            text.style.color = boundaryColors[activeMetric];
            text.style.width = "max-content";
            text.style.position = "relative";
            text.style.left = "50%";
            text.style.transform = "translateX(-50%)";

            const rect = text.getBoundingClientRect();

            const padding = 4;

            const box = {
                left: rect.left - padding,
                right: rect.right + padding,
                top: rect.top - padding,
                bottom: rect.bottom + padding
            };

            const municipalName = marker.options.municipalityName;
            const feature = municipalityIndex[municipalName]?.feature;
            function inRing(pt, ring) {
                let inside=false;
                for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
                    const [x,y]=ring[i], [u,v]=ring[j];
                    if ((y>pt[1]) !== (v>pt[1]) && pt[0] < (u-x)*(pt[1]-y)/(v-y)+x) inside=!inside;
                } return inside;
            }
            const polys = feature ? (feature.geometry.type === "Polygon" ? [feature.geometry.coordinates] : feature.geometry.coordinates) : [];
            const mapRect = map.getContainer().getBoundingClientRect();
            const fits = [[rect.left,rect.top],[rect.right,rect.top],[rect.left,rect.bottom],[rect.right,rect.bottom]].every(([x,y])=>{
                const ll=map.containerPointToLatLng([x-mapRect.left,y-mapRect.top]);
                return polys.some(p=>inRing([ll.lng,ll.lat],p[0]) && !p.slice(1).some(r=>inRing([ll.lng,ll.lat],r)));
            });
            const overlap = !fits || occupied.some(function(b) {

                return !(
                    box.right < b.left ||
                    box.left > b.right ||
                    box.bottom < b.top ||
                    box.top > b.bottom
                );

            });

            if (overlap) {
                element.style.visibility = "hidden";
            } else {
                occupied.push(box);
            }

        });

    }

    window.updateOverlays = function() {

        const boundaries = document.getElementById(
            "boundary-toggle"
        ).checked;

        const labels = document.getElementById(
            "label-toggle"
        ).checked;

        toggleLayer(
            municipal,
            countyMode && boundaries
        );

        toggleLayer(
            majorLabels,
            countyMode && labels
        );

        toggleLayer(
            minorLabels,
            countyMode && labels
        );

        requestAnimationFrame(arrangeCityLabels);
    };

    window.changeMetric = function(key) {

        activeMetric = key;

        municipalLines.setStyle({
            color: boundaryColors[key],
            weight: 2.2,
            opacity: 0.95
        });

        document.getElementById(
            "municipal-legend-line"
        ).style.borderColor = boundaryColors[key];

        Object.keys(layers).forEach(function(k) {
            toggleLayer(
                layers[k],
                countyMode && k === key
            );
        });

        updateLegend(key);
        updateOverlays();

        if (selectedTract) {
            highlightTract(selectedTract);
        }
    };

    window.resetCountyView = function() {

        clearSelections();

        map.fitBounds(countyBounds, {
            paddingTopLeft:[20, 20],
            paddingBottomRight:[20, 20]
        });
    };

    window.enterWayne = function() {

        countyMode = true;

        toggleLayer(stateLayer, false);

        show("state-intro", false);
        show("county-intro", true);
        show("research-controls", true);
        show("research-legend", true);

        document.getElementById(
            "breadcrumb"
        ).textContent = "Michigan / Wayne County";

        changeMetric(activeMetric);

        resetCountyView();
    };

    window.returnMichigan = function() {

        clearSelections();

        countyMode = false;

        Object.values(layers).forEach(function(layer) {
            toggleLayer(layer, false);
        });

        updateOverlays();

        toggleLayer(stateLayer, true);

        show("state-intro", true);
        show("county-intro", false);
        show("research-controls", false);
        show("research-legend", false);
        show("tract-details", false);

        document.getElementById(
            "breadcrumb"
        ).textContent = "Michigan · Study Area";

        map.fitBounds(stateBounds, {
            paddingTopLeft:[20, 20],
            paddingBottomRight:[20, 20]
        });
    };

    window.closeTract = function() {

        selectedTract = null;
        tractSelection.clearLayers();

        show("tract-details", false);
    };

    stateGeo.eachLayer(function(layer) {

        layer.on("click", function() {

            if (layer.feature.properties.Study_Area) {
                enterWayne();
            }

        });

    });

    Object.values(tractGeos).forEach(function(geo) {

        geo.eachLayer(function(layer) {

            layer.on("click", function() {

                highlightTract(layer.feature);

                const p = layer.feature.properties;

                const rows = [
                    ["Census tract ID", p.GEOID],
                    ["Overlapping municipalities",
                     p.Municipality_Overlap],
                    ["Recorded parks", p.Display_Parks],
                    ["Parks per 1,000 adults", p.Display_Adjusted],
                    ["Median household income", p.Display_Income],
                    ["Income group", p.Income_Group],
                    ["Adult physical inactivity", p.Display_Inactivity],
                    ["Adult population", p.Display_Population]
                ];

                const container = document.getElementById(
                    "tract-content"
                );

                container.replaceChildren();

                rows.forEach(function(row) {

                    const div = document.createElement("div");
                    div.className = "stat-row";

                    const label = document.createElement("span");
                    label.textContent = row[0];

                    const value = document.createElement("strong");
                    value.textContent = row[1] || "Not available";

                    div.append(label, value);
                    container.appendChild(div);

                });

                show("tract-details", true);

            });

        });

    });

    map.on("zoomend", updateOverlays);
    map.on("moveend", arrangeCityLabels);
    map.on("resize", arrangeCityLabels);

    const left = document.createElement("aside"); left.id="left-sidebar";
    const right = document.createElement("aside"); right.id="right-sidebar";
    document.body.append(left,right);
    ["research-title","research-legend"].forEach(id=>left.appendChild(document.getElementById(id)));
    ["research-controls","tract-details"].forEach(id=>right.appendChild(document.getElementById(id)));
    map.getContainer().classList.add("research-map");
    map.attributionControl?.setPrefix(false);
    map.invalidateSize();
    returnMichigan();
});
"""

def js_objects(mapping):

    return "{" + ",".join(
        json.dumps(key) + ":" + value
        for key, value in mapping.items()
    ) + "}"

replacements = {
    "__MAP__": interactive_map.get_name(),
    "__STATE__": state_layer.get_name(),
    "__STATE_GEO__": state_geo.get_name(),
    "__LAYERS__": js_objects(layers),
    "__TRACT_GEOS__": js_objects(geo_layers),
    "__MUNICIPAL__": municipal_layer.get_name(),
    "__MUNICIPAL_GEO__": municipal_geo.get_name(),
    "__MUNICIPAL_LINES__": municipal_lines.get_name(),
    "__MAJOR__": major_labels.get_name(),
    "__MINOR__": minor_labels.get_name(),
    "__LEGENDS__": json.dumps(legend_data),
    "__STATE_BOUNDS__": json.dumps(
        leaflet_bounds(state_bounds)
    ),
    "__COUNTY_BOUNDS__": json.dumps(
        leaflet_bounds(county_bounds)
    )
}

for placeholder, value in replacements.items():
    script = script.replace(placeholder, value)

interactive_map.get_root().script.add_child(
    Element(script)
)

# ==========================================
# 10. EXPORT INTERACTIVE MAP
# ==========================================

html_path = (
    output_dir / "Interactive_Wayne_County_Map.html"
)

interactive_map.save(str(html_path))

print("Interactive geographic explorer saved.")
print("Michigan counties:", len(michigan))
print("Wayne County census tracts:", len(map_data))
print("Municipal areas:", len(municipalities))
print("Measurement layers:", len(metrics))
print("Output:", html_path)
