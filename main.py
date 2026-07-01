import matplotlib.pyplot as plt
import pandas as pd
import pydeck as pdk
import folium
from folium.plugins import HeatMapWithTime, HeatMap
import plotly.express as px
from datetime import datetime


def make_frames(df, time_col=None, freq = "30s", n_bins=20, cumulative=False):
    d = df.copy()
    if time_col:                                  # real timestamps -> bin by freq
        d[time_col] = pd.to_datetime(d[time_col])
        d = d.sort_values(time_col)
        d["_bin"] = d[time_col].dt.floor(freq)
    else:                                         # no time -> chunk by row order
        d = d.reset_index(drop=True)
        d["_bin"] = pd.cut(d.index, bins=n_bins, labels=False)

    bins = sorted(d["_bin"].dropna().unique())
    labels, frames = [], []
    for b in bins:
        sub = d[d["_bin"] <= b] if cumulative else d[d["_bin"] == b]
        frames.append(sub[["latitude", "longitude"]].values.tolist())
        labels.append(str(b))
    return labels, frames

def set_coordinates_on_map(df):
    # Create a map centered around the average coordinates
    layer = pdk.Layer(
    "ScatterplotLayer",
    data=df,
    get_position=["longitude", "latitude"],   # note: lon first here
    get_radius=4,                  # meters
    get_fill_color=[200, 30, 0, 160],
    pickable=True,
    )

    view = pdk.ViewState(latitude=40.7128, longitude=-74.0060, zoom=11)

    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        map_style="light",   # or "road", "dark"; no token needed for Carto styles
    )
    return deck


def heatmap(df, radius=13):
    m = folium.Map(location=[df.latitude.mean(), df.longitude.mean()], zoom_start=11)
    HeatMap(df[["latitude", "longitude"]].values.tolist(), radius=radius).add_to(m)
    m.save("nyc_heat.html")

def points_per_time(df, time_col="Human Readable ", freq="30s"):
    """Return a time series of the number of points per time bin."""
    d = df.copy()
    d[time_col] = pd.to_datetime(d[time_col])
    d["frame"] = d[time_col].dt.floor(freq).astype(str)  
    fig = px.scatter_map(d.sort_values(time_col), lat="latitude", lon="longitude",
                        animation_frame="frame", zoom=11,
                        map_style="open-street-map", height=600)
    fig.write_html("nyc_time_points.html")

df = pd.read_csv("data/data.csv")
heatmap(df)
# points_per_time(df)
deck = set_coordinates_on_map(df)
deck.to_html("nyc_points.html") 