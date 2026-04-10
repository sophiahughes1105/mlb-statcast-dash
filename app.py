"""
App Layer
Focusing on UI

What to have:
- Selection for team, year, player, pitch
- Show visualizations (spray chart, launch velocity, sankey
"""
import streamlit as st

import api_layer
from api_layer import (StatcastAPI, GAME_YEAR_COL, PLAYER_NAME_COL, PITCH_TYPE_COL,
                       EVENTS_COL, HC_X_COL, HC_Y_COL, LAUNCH_SPEED_COL, LAUNCH_ANGLE_COL, HIT_DISTANCE_COL,
                       BATTING_TEAM_FULL_COL, PITCHING_TEAM_FULL_COL)
from viz_layer import (create_spray_chart, create_exit_velocity_histogram,
    create_launch_angle_scatter, create_pitch_to_event_sankey)

@st.cache_resource
def load_api():
    return api_layer.StatcastAPI(api_layer.FILE_PATH)
API = load_api()

def main():
    # SIDE BARS
    st.sidebar.title("Filters")

    # side bar for year - select box
    selected_year = st.sidebar.selectbox("Year", API.get_dropdown(GAME_YEAR_COL))

    # select for year
    year_subset = API.get_subset_data(year = selected_year)

    # select for batting team, with an 'ALL' option (teams can change on year, accounting for that)
    batting_team_options = ["All"] + sorted(year_subset[BATTING_TEAM_FULL_COL].dropna().unique().tolist())
    selected_batting_team = st.sidebar.selectbox(
        "Batting Team",
        batting_team_options
    )
    batting_subset = API.get_subset_data(
        year = selected_year,
        batting_team = selected_batting_team
    )

    # select for pitching team
    pitching_team_options = sorted(batting_subset[PITCHING_TEAM_FULL_COL].dropna().unique().tolist())

    # remove selected batting team from pitching team options if present
    if selected_batting_team != "All":
        pitching_team_options = [team for team in pitching_team_options if team != selected_batting_team]

    pitching_team_options = ["All"] + pitching_team_options

    selected_pitching_team = st.sidebar.selectbox(
        "Pitching Team",
        pitching_team_options
    )

    pitching_subset = API.get_subset_data(
        year = selected_year,
        batting_team = selected_batting_team,
        pitching_team = selected_pitching_team
    )

    # pitcher select - players depend on the year and the team, so account for this
    pitcher_options = ["All"] + sorted(
        pitching_subset[PLAYER_NAME_COL].dropna().unique().tolist()
    )
    selected_pitcher = st.sidebar.selectbox(
        "Pitcher",
        pitcher_options
    )

    pitcher_subset = API.get_subset_data(
        year = selected_year,
        batting_team = selected_batting_team,
        pitching_team = selected_pitching_team,
        pitcher = selected_pitcher
    )

    # multiselect for pitches - pitches can depend on current subset
    selected_pitch_types = st.sidebar.multiselect(
        "Pitch Types",
        sorted(pitcher_subset[PITCH_TYPE_COL].dropna().unique().tolist())
    )

    # multiselect for events, which can depend on current subset
    selected_events = st.sidebar.multiselect(
        "Events",
        sorted(pitcher_subset[EVENTS_COL].dropna().unique().tolist())
    )

    # final filtered data
    filtered_df = API.get_subset_data(
        year = selected_year,
        batting_team = selected_batting_team,
        pitching_team = selected_pitching_team,
        pitcher = selected_pitcher,
        pitch_types = selected_pitch_types,
        events = selected_events
    )

    # summary statistics
    summary = API.get_summary_statistics(filtered_df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pitches", summary["num_pitches"])
    col2.metric("Avg Exit Velocity", summary["avg_exit_velocity"])
    col3.metric("Avg Launch Angle", summary["avg_launch_angle"])
    col4.metric("Avg Hit Distance", summary["avg_hit_distance"])

    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return

    # get data for charts:
    spray_df = API.get_spray_data(filtered_df)
    exit_velocity_df = API.get_exit_velocity_data(filtered_df)
    launch_angle_df = API.get_launch_angle_data(filtered_df)
    flow_df = API.get_pitch_to_event_flow(filtered_df)

    # chart layout
    left_col, right_col = st.columns(2)

    with left_col:
        st.plotly_chart(
            create_spray_chart(spray_df),
            use_container_width=True
        )

    with right_col:
        st.plotly_chart(
            create_exit_velocity_histogram(exit_velocity_df),
            use_container_width=True
        )

    st.plotly_chart(
        create_launch_angle_scatter(launch_angle_df),
        use_container_width=True
    )

    st.plotly_chart(
        create_pitch_to_event_sankey(flow_df),
        use_container_width=True
    )



#if __name__ == "__main__":
   # main()

main()


