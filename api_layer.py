"""
API layer
Data loading, processing, and filtering

Want to:
- load data
- drop null values
- derive the batting team
- create filters
"""
import pandas as pd

# file path
FILE_PATH = 'https://drive.google.com/uc?id=1WSHxfjyW37tIxUpetox-pTPKxsSHWC5v'

# columns of interest for us
GAME_DATE_COL = 'game_date'
GAME_YEAR_COL = 'game_year'
PLAYER_NAME_COL = 'player_name'
EVENTS_COL = 'events'
HOME_TEAM_COL = 'home_team'
AWAY_TEAM_COL = 'away_team'
INNING_TOPBOT_COL = 'inning_topbot'
PITCH_TYPE_COL = 'pitch_type'
LAUNCH_SPEED_COL = "launch_speed"
LAUNCH_ANGLE_COL = "launch_angle"
HIT_DISTANCE_COL = "hit_distance_sc"
HC_X_COL = "hc_x"
HC_Y_COL = "hc_y"

# columns that we will create
BATTING_TEAM_COL = "batting_team"
BATTING_TEAM_FULL_COL = "batting_team_full"
PITCHING_TEAM_COL = "pitching_team"
PITCHING_TEAM_FULL_COL = "pitching_team_full"


# columns that cannot be null
CRITICAL_COLS = [
    GAME_DATE_COL, GAME_YEAR_COL, PLAYER_NAME_COL,
    HOME_TEAM_COL, AWAY_TEAM_COL, INNING_TOPBOT_COL
]

# our columns of interest
KEEP_COLS = [
    GAME_DATE_COL, GAME_YEAR_COL, PLAYER_NAME_COL, EVENTS_COL, HOME_TEAM_COL,
    AWAY_TEAM_COL, INNING_TOPBOT_COL, PITCH_TYPE_COL, LAUNCH_SPEED_COL, LAUNCH_ANGLE_COL,
    HIT_DISTANCE_COL, HC_X_COL, HC_Y_COL
]

# team names (for mapping from abbreviation to full name)
NAMES_MAPPING = {
    "AZ": "Arizona Diamondbacks",
    "ATH": "Athletics",
    "ATL": "Atlanta Braves",
    "BAL": "Baltimore Orioles",
    "BOS": "Boston Red Sox",
    "CHC": "Chicago Cubs",
    "CWS": "Chicago White Sox",
    "CIN": "Cincinnati Reds",
    "CLE": "Cleveland Guardians",
    "COL": "Colorado Rockies",
    "DET": "Detroit Tigers",
    "HOU": "Houston Astros",
    "KC": "Kansas City Royals",
    "LAA": "Los Angeles Angels",
    "LAD": "Los Angeles Dodgers",
    "MIA": "Miami Marlins",
    "MIL": "Milwaukee Brewers",
    "MIN": "Minnesota Twins",
    "NYM": "New York Mets",
    "NYY": "New York Yankees",
    "OAK": "Oakland Athletics",
    "PHI": "Philadelphia Phillies",
    "PIT": "Pittsburgh Pirates",
    "SD": "San Diego Padres",
    "SEA": "Seattle Mariners",
    "SF": "San Francisco Giants",
    "STL": "St. Louis Cardinals",
    "TB": "Tampa Bay Rays",
    "TEX": "Texas Rangers",
    "TOR": "Toronto Blue Jays",
    "WSH": "Washington Nationals"
}

# pitch type mapping from abbreviation to full name
PITCH_TYPE_MAPPING = {
    "FF": "4-Seam Fastball",
    "SI": "Sinker",
    "FC": "Cutter",
    "SL": "Slider",
    "ST": "Sweeper",
    "CU": "Curveball",
    "KC": "Knuckle Curve",
    "CH": "Changeup",
    "FS": "Splitter",
    "FO": "Forkball",
    "KN": "Knuckleball",
    "SC": "Screwball",
    "EP": "Eephus",
    "CS": "Slow Curve",
    "SV": "Slurve",
    "FA": "Fastball",
    "PO": "Pitchout",
    "IN": "Intentional Ball",
    "AB": "Automatic Ball",
    "AS": "Automatic Strike",
    'UN': 'Unidentified'
}

class StatcastAPI:
    """
    API class that loads, cleans, filters, and aggregates Statcast data
    for the dashboard.
    """

    def __init__(self, filename):
        """
        Load dataset and automatically prepare it.
        :param filename: csv filename
        """
        self.statcast_data = pd.read_csv(filename)
        self.prepare_data()

    def prepare_data(self):
        """
        Function to clean and prepare the dataframe
        :return: cleaned dataframe
        """
        # copy dataframe
        df_full = self.statcast_data.copy()

        # keep the columns that we want, initialized above
        columns = [col for col in KEEP_COLS if col in df_full.columns]
        df = df_full[columns].copy()

        # convert date column to datetime
        df[GAME_DATE_COL] = pd.to_datetime(df[GAME_DATE_COL], errors='coerce')

        # drop rows where we are missing critical information
        df = df.dropna(subset=CRITICAL_COLS)

        # for events, if null just put "Unknown"
        if EVENTS_COL in df.columns:
            df[EVENTS_COL] = df[EVENTS_COL].fillna("Unknown")

        # clean event names for dashboard
        df[EVENTS_COL] = df[EVENTS_COL].str.replace("_", " ").str.title()

        # if no pitch is recorded, assign as 'Not recorded'
        if PITCH_TYPE_COL in df.columns:
            df[PITCH_TYPE_COL] = df[PITCH_TYPE_COL].fillna('Not recorded')

            # map pitch abbreviations to full names
            df[PITCH_TYPE_COL] = df[PITCH_TYPE_COL].map(PITCH_TYPE_MAPPING).fillna(df[PITCH_TYPE_COL])

        # make player names follow first_name last_name instead of last_name, first_name
        split_names = df[PLAYER_NAME_COL].astype(str).str.strip().str.split(",", n=1, expand=True)

        # if names are in "last, first" format
        if split_names.shape[1] == 2:
            df["last_name"] = split_names[0].str.strip()
            df["first_name"] = split_names[1].str.strip()
            df[PLAYER_NAME_COL] = df["first_name"] + " " + df["last_name"]
        else:
            df[PLAYER_NAME_COL] = df[PLAYER_NAME_COL].astype(str).str.strip()

        # create batting team
        df[BATTING_TEAM_COL] = df.apply(
            lambda row: row[AWAY_TEAM_COL] if row[INNING_TOPBOT_COL] == 'Top' else row[HOME_TEAM_COL],
            axis=1
        )

        # create pitching team
        df[PITCHING_TEAM_COL] = df.apply(
            lambda row: row[HOME_TEAM_COL] if row[INNING_TOPBOT_COL] == 'Top' else row[AWAY_TEAM_COL],
            axis=1
        )

        # add full names
        df[BATTING_TEAM_FULL_COL] = df[BATTING_TEAM_COL].map(NAMES_MAPPING).fillna(df[BATTING_TEAM_COL])
        df[PITCHING_TEAM_FULL_COL] = df[PITCHING_TEAM_COL].map(NAMES_MAPPING).fillna(df[PITCHING_TEAM_COL])

        self.statcast_data = df

    def get_dropdown(self, column):
        """
        Return sorted unique values for a dropdown, with 'All' added first.
        :param column: column name
        :return: list of all unique options and include option for 'All'
        """
        # for given column, drop null, extract unique records, convert to list
        info = self.statcast_data[column].dropna().unique().tolist()
        info.sort()
        return ["All"] + info

    def get_subset_data(self, year = 'All', batting_team = 'All',
                        pitching_team = 'All', pitcher = 'All', pitch_types = None, events = None):
        """
        This function takes given parameters, and returns a filtered dataframe to match user selection
        :param year: selected year
        :param team: selected team
        :param player: selected player
        :param pitch_types: selected pitch type
        :param events: selected event
        :return: df_filtered - the filtered dataframe
        """
        df_filtered = self.statcast_data.copy()

        # filter if year is given
        if year != 'All':
            df_filtered = df_filtered[df_filtered[GAME_YEAR_COL] == year]

        # filter if teams are given
        if batting_team != 'All':
            df_filtered = df_filtered[df_filtered[BATTING_TEAM_FULL_COL] == batting_team]
        if pitching_team != 'All':
            df_filtered = df_filtered[df_filtered[PITCHING_TEAM_FULL_COL] == pitching_team]

        # filter if player is given
        if pitcher != 'All':
            df_filtered = df_filtered[df_filtered[PLAYER_NAME_COL] == pitcher]

        # filter if pitch type is given
        if pitch_types:
            df_filtered = df_filtered[df_filtered[PITCH_TYPE_COL].isin(pitch_types)]

        # filter if event is given
        if events:
            df_filtered = df_filtered[df_filtered[EVENTS_COL].isin(events)]

        return df_filtered

    def get_pitch_to_event_flow(self, df, left_layer = PITCH_TYPE_COL, right_layer = EVENTS_COL):
        """
        This function
        :param df: dataframe
        :param left_layer: source column of sankey diagram. Default is PITCH_TYPE_COL
        :param right_layer: target column of sankey diagram. Default is EVENTS_COL
        :return: sorted dataframe with columns [pitch_type, event, count]
        """

        df = df.copy()

        # drop missing values
        df = df.dropna(subset=[left_layer, right_layer])

        # filter out placeholder values
        mask = (
                (df[left_layer] != "Not recorded") &
                (df[right_layer] != "Unknown")
        )
        df = df[mask]

        # group and count
        flow = (
            df.groupby([left_layer, right_layer])
            .size()
            .reset_index(name = 'count')
            .sort_values('count', ascending = False)
        )

        return flow

    def get_spray_data(self, df):
        """
        This functions returns rows with valid hit coordinates
        :param df: dataframe
        :return: usable rows for spray data
        """
        return df.dropna(subset = [HC_X_COL, HC_Y_COL]).copy()

    def get_exit_velocity_data(self, df):
        """
        This function return rows usable for exit velocity histogram
        :param df: dataframe
        :return: usable rows for exit velocity
        """
        return df.dropna(subset = [LAUNCH_SPEED_COL]).copy()

    def get_launch_angle_data(self, df):
        """
        This function return rows usable for launch angle vs. distance scatter plot
        :param df: dataframe
        :return: usable rows for scatter plot
        """
        return df.dropna(subset=[LAUNCH_ANGLE_COL, HIT_DISTANCE_COL]).copy()

    def get_summary_statistics(self, df):
        """
        This function returns summary statistics for dashboard cards
        :param df: dataframe
        :return: dictionary of summary metrics
        """
        return {
            "num_pitches": len(df),
            "avg_exit_velocity": round(df[LAUNCH_SPEED_COL].mean(), 2) if LAUNCH_SPEED_COL in df.columns else None,
            "avg_launch_angle": round(df[LAUNCH_ANGLE_COL].mean(), 2) if LAUNCH_ANGLE_COL in df.columns else None,
            "avg_hit_distance": round(df[HIT_DISTANCE_COL].mean(), 2) if HIT_DISTANCE_COL in df.columns else None
        }


def main():
    api = StatcastAPI(FILE_PATH)
    print(api.statcast_data.tail())

    print(api.get_dropdown(GAME_YEAR_COL)[:5])
    print(api.get_dropdown(BATTING_TEAM_FULL_COL)[:5])

    subset = api.get_subset_data(
        year = 'All',
        team = 'Baltimore Orioles',
        player = 'All',
        pitch_types = None,
        events = None
    )
    print(subset.head())

    flow = api.get_pitch_to_event_flow(subset)
    print(flow.head())

if __name__ == "__main__":
    main()