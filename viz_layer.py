"""
Viz Layer

This script contains code for the following visualizations:
- Spray chart
- Exit velocity chart
- Launch angle scatter plot
- Pitch to event sankey diagram
"""

import plotly.express as px
import plotly.graph_objs as go

from api_layer import (HC_X_COL, HC_Y_COL, EVENTS_COL, PLAYER_NAME_COL, LAUNCH_SPEED_COL, LAUNCH_ANGLE_COL,
    HIT_DISTANCE_COL, PITCH_TYPE_COL)

def create_spray_chart(df):
    """
    This function creates a spray chart: a visual diagram of a field that maps where a batter hits the ball.
    In this case, it will demonstrate how a team bats against a pitcher
    :param df: dataframe
    :return: None. Renders a visualization
    """
    fig = go.Figure()

    # scatter points with better hover info
    fig.add_trace(
        go.Scatter(
            x = df["hc_x"],
            y = df["hc_y"],
            mode = "markers",
            marker = dict(
                size = 7,
                opacity = 0.7,
                color = df["launch_speed"],
                colorscale = "Viridis",
                showscale = True,
                colorbar = dict(title="Exit Velocity")
            ),
            customdata = df[["events", "pitch_type", "launch_speed", "launch_angle", "hit_distance_sc"]],
            hovertemplate = (
                "Event: %{customdata[0]}<br>"
                "Pitch Type: %{customdata[1]}<br>"
                "Exit Velo: %{customdata[2]} mph<br>"
                "Launch Angle: %{customdata[3]}°<br>"
                "Distance: %{customdata[4]} ft<br>"
                "<extra></extra>"
            )
        )
    )

    # add diamond
    fig.add_shape(type = "line", x0 = 125, y0 = 215, x1 = 215, y1 = 125)
    fig.add_shape(type = "line", x0 = 215, y0 = 125, x1 = 125, y1 = 35)
    fig.add_shape(type = "line", x0 = 125, y0 = 35, x1 = 35, y1 = 125)
    fig.add_shape(type = "line", x0 = 35, y0 = 125, x1 = 125, y1 = 215)

    # update the layout
    fig.update_layout(
        title = "Spray Chart (Colored by Exit Velocity)",
        xaxis = dict(showgrid = False, visible = False),
        yaxis = dict(showgrid = False, autorange = "reversed", visible = False),
        plot_bgcolor = "white"
    )

    return fig

def create_exit_velocity_histogram(df):
    """
    This function creates a histogram on the exit velocity speed
    :param df: dataframe
    :return: None - renders a histogram
    """
    # create histogram
    fig = px.histogram(
        df,
        x = LAUNCH_SPEED_COL,
        nbins = 25,
        title = "Exit Velocity Distribution"
    )

    # update the layout
    fig.update_layout(
        xaxis_title = "Exit Velocity (mph)",
        yaxis_title = "Count",
        plot_bgcolor = "white"
    )

    return fig

def create_launch_angle_scatter(df):
    """
    Create a scatter plot of launch angle versus hit distance.
    :param df: filtered dataframe with valid launch angle and hit distance
    :return: Plotly figure
    """
    # create a scatter plot
    fig = px.scatter(
        df,
        x = LAUNCH_ANGLE_COL,
        y = HIT_DISTANCE_COL,
        color = EVENTS_COL,
        hover_data = [PITCH_TYPE_COL, EVENTS_COL, LAUNCH_SPEED_COL],
        title = "Launch Angle vs. Hit Distance"
    )

    # update the layout
    fig.update_layout(
        xaxis_title = "Launch Angle (degrees)",
        yaxis_title = "Hit Distance (ft)",
        plot_bgcolor = "white"
    )

    return fig

def create_pitch_to_event_sankey(flow_df):
    """
    Create a Sankey diagram showing flow from pitch type to event.
    :param flow_df: dataframe with columns [pitch_type, event, count]
    :return: Plotly figure
    """
    # specify source, target, and values
    sources = flow_df[PITCH_TYPE_COL].tolist()
    targets = flow_df[EVENTS_COL].tolist()
    values = flow_df["count"].tolist()

    # get list
    labels = list(dict.fromkeys(sources + targets))
    source_indices = [labels.index(source) for source in sources]
    target_indices = [labels.index(target) for target in targets]

    # create sankey plot
    fig = go.Figure(
        data = [
            go.Sankey(
                node = dict(
                    pad = 15,
                    thickness = 20,
                    label = labels
                ),
                link = dict(
                    source = source_indices,
                    target = target_indices,
                    value = values
                )
            )
        ]
    )

    # update the layout
    fig.update_layout(
        title = "Pitch Type to Event Flow",
        plot_bgcolor = "white"
    )

    return fig




