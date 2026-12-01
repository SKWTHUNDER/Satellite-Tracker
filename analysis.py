
import numpy as np
import pandas as pd


def analyze_satellites(satellite_tables):

    print("\n================================")
    print("SATELLITE DISTANCE ANALYSIS")
    print("================================")

    summary = []

    for sat_id, df in satellite_tables.items():

        df["Distance (km)"] = np.sqrt(
            df["X"]**2 +
            df["Y"]**2 +
            df["Z"]**2
        )

        summary.append({
            "Satellite": sat_id,
            "Samples": len(df),
            "Min Distance (km)": df["Distance (km)"].min(),
            "Max Distance (km)": df["Distance (km)"].max(),
            "Avg Distance (km)": df["Distance (km)"].mean()
        })

    if summary:

        summary_df = pd.DataFrame(summary)

        print(summary_df.round(2).to_string(index=False))

        return summary_df

    else:

        print("No satellite data available to analyze.")

        return pd.DataFrame()
