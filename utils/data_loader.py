import pandas as pd

def load_data():

    df = pd.read_csv(
        "C://Users//geeth//OneDrive//Desktop//VoiceDashboard//data//Global_Superstore2.csv",
        encoding="latin1"
    )

    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        dayfirst=True
    )

    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month_name()

    month_order = [
        "January","February","March","April",
        "May","June","July","August",
        "September","October","November","December"
    ]

    df["Month"] = pd.Categorical(
        df["Month"],
        categories=month_order,
        ordered=True
    )

    return df