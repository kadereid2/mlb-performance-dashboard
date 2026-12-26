# MLB Performance Dashboard

An interactive dashboard that looks at how MLB franchises performed from the 2000 through 2025 seasons, and how closely run differential is related to winning.

![Dashboard with a line chart, scatter plot and franchise rankings](docs/dashboard.png)

## What I Found

- Run differential and winning percentage have a correlation of **0.94** across 780 team seasons.
- Every 10 extra runs over a full season is worth about **1 more win**.
- The Yankees had the highest average winning percentage (57.9%), followed by the Dodgers (57.1%).

## Using the Dashboard

- **Franchise dropdown:** changes which franchise is displayed in the line chart. This doesn't affect the other two graphs.
- **League dropdown:** shows the American League, National League or both. This affects all three graphs.
- **Season sliders:** change the range of seasons being taken into consideration. The starting year can't be greater than the ending year.
- **Scatter plot selection:** click and drag over a group of points to see how the franchise rankings change when only those team seasons are counted. Double-click to clear it.
- **Tooltips:** hover over any part of the graphs for more information.

## How It Works

1. `main.py` loads the two original datasets into a SQLite database.
2. `team_seasons.sql` filters the seasons and joins each team to its franchise.
3. pandas calculates winning percentage and run differential.
4. Altair builds the three linked charts and saves them to `docs/index.html`.

## Setup

```
pip install -r requirements.txt
python main.py
```

Then open `docs/index.html` in a web browser. An internet connection is needed for the charts to load.

## Data

The data comes from the [Lahman Baseball Database](https://sabr.org/lahman-database/), which was created by Sean Lahman and is now maintained by SABR. It is shared under the Creative Commons Attribution-ShareAlike 3.0 license. `cleaned_mlb_data.csv` is a filtered and merged version with three calculated columns, and is shared under the same license.
