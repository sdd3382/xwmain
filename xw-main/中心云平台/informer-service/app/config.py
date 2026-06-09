import os
from pathlib import Path

SERVICE_ROOT = Path(__file__).resolve().parent.parent

# NPU Informer 项目根目录（可通过环境变量覆盖）
NPU_PROJECT_ROOT = Path(
    os.environ.get("NPU_PROJECT_ROOT", r"D:\postgraduate\50suo\NPU\NPU")
).resolve()

SEQ_LEN = 192
LABEL_LEN = 96
PRED_LEN = 48
FEATURE_DIM = 3
FEATURE_COLUMNS = ("maxDelay", "transData", "procData")

HOST = os.environ.get("INFORMER_SERVICE_HOST", "0.0.0.0")
PORT = int(os.environ.get("INFORMER_SERVICE_PORT", "8002"))
