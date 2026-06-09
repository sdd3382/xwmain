"""本地快速测试：需先启动 run.py。"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

import os

NPU_ROOT = Path(os.environ.get("NPU_PROJECT_ROOT", r"D:\postgraduate\50suo\NPU\NPU"))

SAMPLE_CSV = NPU_ROOT / "data" / "computing_network_data.csv"
BASE_URL = "http://127.0.0.1:8002"


def main() -> None:
    if not SAMPLE_CSV.exists():
        print(f"找不到样例数据: {SAMPLE_CSV}", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(SAMPLE_CSV).tail(192)
    history = df[["maxDelay", "transData", "procData"]].values.tolist()
    payload = {
        "history": history,
        "start_time": df["date"].iloc[0],
    }

    health = requests.get(f"{BASE_URL}/health", timeout=30)
    print("health:", health.status_code, health.json())

    resp = requests.post(f"{BASE_URL}/predict", json=payload, timeout=120)
    print("predict:", resp.status_code)
    body = resp.json()
    if resp.ok:
        pred = np.array(body["prediction"])
        print("shape:", pred.shape, "columns:", body["columns"])
        print("前 3 行:\n", json.dumps(body["prediction"][:3], indent=2))
    else:
        print(body)
        sys.exit(1)


if __name__ == "__main__":
    main()
