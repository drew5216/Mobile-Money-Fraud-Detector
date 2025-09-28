from datetime import datetime
import pandas as pd

NIGHT_HOURS = set(range(0, 5)) | {23}  # 11pm–4:59am

def load_and_featurize(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df["ts"] = pd.to_datetime(df["timestamp"])
    df["hour"] = df["ts"].dt.hour
    df["is_night"] = df["hour"].isin(NIGHT_HOURS).astype(int)
    # Per-sender stats
    df["sender_txn_count"] = df.groupby("sender_id")["txn_id"].transform("count")
    df["sender_mean_amt"] = df.groupby("sender_id")["amount"].transform("mean")
    df["sender_std_amt"] = df.groupby("sender_id")["amount"].transform("std").fillna(0.0)
    df["amt_over_sender_mean"] = (df["amount"] - df["sender_mean_amt"]).fillna(0.0)
    df["amt_z"] = (df["amt_over_sender_mean"] / df["sender_std_amt"].replace(0, 1)).fillna(0.0)

    # Encode simple categorical bits (keep super simple)
    df["channel_app"] = (df["channel"] == "app").astype(int)
    df["channel_ussd"] = (df["channel"] == "ussd").astype(int)
    df["channel_agent"] = (df["channel"] == "agent").astype(int)
    df["failed_flag"] = (df["status"] == "failed").astype(int)

    return df

FEATURES = [
    "amount","hour","is_night","sender_txn_count","amt_over_sender_mean","amt_z",
    "channel_app","channel_ussd","channel_agent","failed_flag"
]
