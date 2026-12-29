"""Quick smoke demo for a locally cloned penaltyblog."""
import numpy as np
import pandas as pd
import penaltyblog as pb

rng = np.random.default_rng(42)
teams = ["Arsenal", "Chelsea", "Liverpool", "Man City", "Spurs", "Everton"]
rows = []
for h in teams:
    for a in teams:
        if h == a:
            continue
        rows.append(
            {
                "home": h,
                "away": a,
                "goals_home": rng.poisson(1.5),
                "goals_away": rng.poisson(1.1),
            }
        )
df = pd.DataFrame(rows)

model = pb.models.DixonColesGoalModel(
    df["goals_home"], df["goals_away"], df["home"], df["away"]
)
model.fit()
print("Fitted:", model.fitted)
params = model.params
print("Home advantage:", round(params["home_advantage"], 4))
print("Arsenal attack:", round(params["attack_Arsenal"], 4))
print("Arsenal defence:", round(params["defence_Arsenal"], 4))
print("Rho:", round(params["rho"], 4))
probs = model.predict("Arsenal", "Chelsea")
print("Arsenal vs Chelsea -> home/draw/away:", np.round(probs.home_draw_away, 4))
print("Over 2.5:", round(probs.total_goals("over", 2.5), 4))
