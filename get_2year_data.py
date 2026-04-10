from pybaseball import statcast
import pandas as pd
import time

ranges = [
    ("2024-03-01", "2024-11-30"),
    ("2025-03-01", "2025-11-30")
]

all_data = []

for start_dt, end_dt in ranges:
    print(f"Downloading {start_dt} to {end_dt}...")
    df = statcast(start_dt=start_dt, end_dt=end_dt)
    all_data.append(df)
    time.sleep(1)

full_df = pd.concat(all_data, ignore_index=True)

keep_cols = [
    "game_date",
    "game_year",
    "player_name",
    "events",
    "home_team",
    "away_team",
    "inning_topbot",
    "pitch_type",
    "launch_speed",
    "launch_angle",
    "hit_distance_sc",
    "hc_x",
    "hc_y"
]

existing_cols = [col for col in keep_cols if col in full_df.columns]
full_df = full_df[existing_cols].copy()

full_df.to_csv("statcast_data_2years.csv", index=False)

print("Saved statcast_data_2years.csv")
print(full_df.shape)
print(full_df.columns.tolist())