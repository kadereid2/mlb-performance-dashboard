# MLB Team Performance and Historical Trends
# Kade Reid

from pathlib import Path
import sqlite3
import pandas as pd
import altair as alt

DIR = Path(__file__).resolve().parent
DATA = DIR / "data"
DOCS = DIR / "docs"

# 1. Load the two datasets
teams_df = pd.read_csv(DATA / "Teams.csv", encoding="utf-8-sig")
franchises_df = pd.read_csv(DATA / "TeamsFranchises.csv", encoding="utf-8-sig")

print("Original team data:", teams_df.shape)
print("Original franchise data:", franchises_df.shape)

# 2. Store both datasets as tables in a SQLite database
conn = sqlite3.connect(DATA / "mlb.db")
teams_df.to_sql("teams", conn, if_exists="replace", index=False)
franchises_df.to_sql("franchises", conn, if_exists="replace", index=False)

# 3. Use SQL to filter the seasons and join the two tables
query = (DIR / "team_seasons.sql").read_text()
data = pd.read_sql_query(query, conn, params={"first_year": 2000, "last_year": 2025})
conn.close()

# 4. Update franchise names that have changed
data["franchName"] = data["franchName"].replace({
    "Cleveland Indians": "Cleveland Guardians",
    "Florida Marlins": "Miami Marlins",
    "Oakland Athletics": "Athletics",
    "Los Angeles Angels of Anaheim": "Los Angeles Angels"
})

# 5. Calculate additional statistics
data["Win_Percentage"] = data["W"] / (data["W"] + data["L"])
data["Run_Differential"] = data["R"] - data["RA"]
data["Run_Differential_Per_Game"] = data["Run_Differential"] / data["G"]

# 6. Sort the data and save it to a new CSV file
plot_data = data.sort_values(["yearID", "franchName"])
plot_data.to_csv(DATA / "cleaned_mlb_data.csv", index=False)

# 7. Measure the relationship between run differential and winning
correlation = plot_data["Run_Differential_Per_Game"].corr(plot_data["Win_Percentage"])
slope = (
    plot_data["Run_Differential_Per_Game"].cov(plot_data["Win_Percentage"]) /
    plot_data["Run_Differential_Per_Game"].var()
)

# 10 runs is 10 / 162 per game, then multiplying by 162 games gives wins, so the 162s cancel out
wins_per_10_runs = slope * 10

# 8. Print information about the cleaned data
print("\nMLB Data Summary:")
print("Rows and columns:", plot_data.shape)
print("First season:", plot_data["yearID"].min())
print("Last season:", plot_data["yearID"].max())
print("Number of seasons:", len(plot_data["yearID"].unique()))
print("Number of franchises:", len(plot_data["franchID"].unique()))
print("Total wins:", plot_data["W"].sum())
print("Total runs scored:", plot_data["R"].sum())
print("Correlation:", round(correlation, 2))
print("Extra wins for every 10 runs:", round(wins_per_10_runs, 2))

print("\nFirst five rows:")
print(plot_data.head())

print("\nSaved cleaned_mlb_data.csv")

# 9. Create the dropdowns and sliders
franchises = sorted(plot_data["franchName"].unique().tolist())
leagues = sorted(plot_data["lgID"].unique().tolist())
franchise_colors = alt.Scale(domain=franchises)
league_colors = alt.Scale(domain=leagues)

franchise_pick = alt.param(
    name="franchise_pick", value="New York Yankees",
    bind=alt.binding_select(options=["All"] + franchises, name="Franchise: ")
)

league_pick = alt.param(
    name="league_pick", value="All",
    bind=alt.binding_select(options=["All"] + leagues, name="League: ")
)

year_min = alt.param(
    name="year_min", value=2000,
    bind=alt.binding_range(min=2000, max=2025, step=1, name="Starting season: ")
)

year_max = alt.param(
    name="year_max", value=2025,
    bind=alt.binding_range(min=2000, max=2025, step=1, name="Ending season: ")
)

# 10. Create the interval brush for the scatter plot
brush = alt.selection_interval(empty=True)

# 11. Apply the season and league filters
base = (
    alt.Chart(plot_data)
    .transform_filter(alt.datum.yearID >= year_min)
    .transform_filter(alt.datum.yearID <= year_max)
    .transform_filter((league_pick == "All") | (alt.datum.lgID == league_pick))
)

# Only apply the franchise filter to the line chart
team_base = base.transform_filter(
    (franchise_pick == "All") | (alt.datum.franchName == franchise_pick)
)

# 12. Create the winning percentage line chart
win_chart = (
    team_base.mark_line(point=True)
    .encode(
        x=alt.X("yearID:O", title="Season"),
        y=alt.Y("Win_Percentage:Q", title="Winning Percentage",
                axis=alt.Axis(format=".0%"),
                scale=alt.Scale(domain=[0.2, 0.8])),
        color=alt.Color("franchName:N", scale=franchise_colors,
                        legend=None),
        tooltip=[
            alt.Tooltip("yearID:O", title="Season"),
            alt.Tooltip("name:N", title="Team"),
            alt.Tooltip("W:Q", title="Wins"),
            alt.Tooltip("L:Q", title="Losses"),
            alt.Tooltip("Win_Percentage:Q", title="Winning Percentage", format=".1%")
        ]
    )
    .properties(
        title="Historical Winning Percentage",
        width=1000,
        height=275
    )
)

# 13. Create the run differential scatter plot
run_chart = (
    base.mark_circle()
    .encode(
        x=alt.X("Run_Differential_Per_Game:Q", title="Run Differential per Game"),
        y=alt.Y("Win_Percentage:Q", title="Winning Percentage",
                axis=alt.Axis(format=".0%"),
                scale=alt.Scale(domain=[0.2, 0.8])),
        color=alt.Color("lgID:N", scale=league_colors,
                        legend=alt.Legend(title="League")),
        opacity=alt.condition(brush, alt.value(0.85), alt.value(0.12)),
        tooltip=[
            alt.Tooltip("name:N", title="Team"),
            alt.Tooltip("yearID:O", title="Season"),
            alt.Tooltip("lgID:N", title="League"),
            alt.Tooltip("R:Q", title="Runs Scored"),
            alt.Tooltip("RA:Q", title="Runs Allowed"),
            alt.Tooltip("Run_Differential_Per_Game:Q", title="Run Differential per Game", format=".2f"),
            alt.Tooltip("Win_Percentage:Q", title="Winning Percentage", format=".1%")
        ]
    )
    .add_params(brush)
    .properties(
        title="Run Differential vs. Winning Percentage",
        width=450,
        height=450
    )
)

# 14. Create the bar chart for average winning percentage
ranking_chart = (
    base.transform_filter(brush)
    .mark_bar()
    .encode(
        x=alt.X("mean(Win_Percentage):Q", title="Average Winning Percentage",
                axis=alt.Axis(format=".0%")),
        y=alt.Y("franchName:N", title="Franchise", sort="-x"),
        tooltip=[
            alt.Tooltip("franchName:N", title="Franchise"),
            alt.Tooltip("mean(Win_Percentage):Q", title="Average Winning Percentage", format=".2%")
        ]
    )
    .properties(
        title="Average Winning Percentage by Franchise",
        width=400,
        height=450
    )
)

# 15. Combine the three charts into one dashboard
dashboard = alt.vconcat(
    win_chart,
    alt.hconcat(run_chart, ranking_chart)
).add_params(
    franchise_pick, league_pick, year_min, year_max
).resolve_scale(
    color="independent"
).properties(
    title="MLB Team Performance and Historical Trends (2000-2025)"
)

# 16. Save the dashboard
DOCS.mkdir(exist_ok=True)
dashboard.save(DOCS / "index.html")
print("Saved docs/index.html")
