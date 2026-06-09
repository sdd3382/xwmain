import argparse
import glob
import os
import sys
import tempfile
import uuid
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd
import torch

from .config import (
    FEATURE_COLUMNS,
    FEATURE_DIM,
    LABEL_LEN,
    NPU_PROJECT_ROOT,
    PRED_LEN,
    SEQ_LEN,
)

try:
    import torch_npu

    NPU_AVAILABLE = True
except ImportError:
    NPU_AVAILABLE = False

DEFAULT_ARGS = {
    "model": "informer",
    "data": "custom",
    "root_path": "./data/",
    "data_path": "computing_network_data.csv",
    "features": "M",
    "target": "procData",
    "freq": "t",
    "checkpoints": "./checkpoints/",
    "seq_len": SEQ_LEN,
    "label_len": LABEL_LEN,
    "pred_len": PRED_LEN,
    "enc_in": FEATURE_DIM,
    "dec_in": FEATURE_DIM,
    "c_out": FEATURE_DIM,
    "d_model": 512,
    "n_heads": 8,
    "e_layers": 2,
    "d_layers": 1,
    "s_layers": "3,2,1",
    "d_ff": 2048,
    "factor": 5,
    "padding": 0,
    "distil": True,
    "dropout": 0.05,
    "attn": "prob",
    "embed": "timeF",
    "activation": "gelu",
    "output_attention": False,
    "do_predict": True,
    "mix": True,
    "cols": None,
    "num_workers": 0,
    "itr": 2,
    "train_epochs": 6,
    "batch_size": 32,
    "patience": 3,
    "learning_rate": 0.0001,
    "des": "test",
    "loss": "mse",
    "lradj": "type1",
    "use_amp": False,
    "inverse": True,
    "use_gpu": True,
    "use_npu": False,
    "gpu": 0,
    "use_multi_gpu": False,
    "devices": "0,1,2,3",
    "predict_only": True,
}


class InformerPredictor:
    """封装 NPU 项目 Informer 模型，输入 192×3，输出 48×3。"""

    def __init__(self) -> None:
        self._ensure_npu_on_path()
        from exp.exp_informer import Exp_Informer

        self._Exp_Informer = Exp_Informer
        self.args = self._create_args()
        self.setting: Optional[str] = None
        self.checkpoint_dir: Optional[Path] = None
        self.device_name: str = "cpu"
        self.exp = None
        self._loaded = False

    @staticmethod
    def _ensure_npu_on_path() -> None:
        if not NPU_PROJECT_ROOT.is_dir():
            raise FileNotFoundError(
                f"未找到 NPU 项目目录: {NPU_PROJECT_ROOT}，"
                "请设置环境变量 NPU_PROJECT_ROOT"
            )
        root = str(NPU_PROJECT_ROOT)
        if root not in sys.path:
            sys.path.insert(0, root)
        os.chdir(root)

    def _create_args(self):
        args = argparse.Namespace()
        for key, value in DEFAULT_ARGS.items():
            setattr(args, key, value)

        # API 服务默认 CPU，避免部分环境下 batch 张量设备不一致
        force_cpu = os.environ.get("INFORMER_FORCE_CPU", "1") == "1"
        if force_cpu:
            args.use_gpu = False
            args.use_npu = False
        elif NPU_AVAILABLE and torch_npu.npu.is_available():
            args.use_gpu = False
            args.use_npu = True
        elif torch.cuda.is_available() and args.use_gpu:
            args.use_npu = False
        else:
            args.use_gpu = False
            args.use_npu = False

        args.s_layers = [int(s) for s in args.s_layers.replace(" ", "").split(",")]
        args.detail_freq = args.freq
        args.freq = args.freq[-1:]
        return args

    def load(self) -> None:
        if self._loaded:
            return

        checkpoint_root = NPU_PROJECT_ROOT / "checkpoints"
        model_folders = sorted(
            (
                p
                for p in checkpoint_root.glob("*_test_0")
                if p.is_dir() and (p / "checkpoint.pth").exists()
            ),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not model_folders:
            raise FileNotFoundError(f"在 {checkpoint_root} 下未找到 *_test_0 模型目录")

        self.checkpoint_dir = model_folders[0]
        self.setting = self.checkpoint_dir.name
        scaler_path = self.checkpoint_dir / "scaler.pkl"
        if not scaler_path.exists():
            raise FileNotFoundError(f"未找到 scaler: {scaler_path}")

        self.args.checkpoints = str(checkpoint_root) + os.sep
        self.args.scaler_path = str(scaler_path)

        self.exp = self._Exp_Informer(self.args)
        self.exp.predict(self.setting, load=True)
        self.device_name = str(self.exp.device)
        self._loaded = True

    def predict(
        self,
        history: np.ndarray,
        columns: Optional[List[str]] = None,
        start_time: Optional[str] = None,
    ) -> Tuple[np.ndarray, List[str]]:
        if not self._loaded:
            self.load()

        col_names = list(columns or FEATURE_COLUMNS)
        if len(col_names) != FEATURE_DIM:
            raise ValueError(f"列数必须为 {FEATURE_DIM}")

        df = self._build_input_dataframe(history, col_names, start_time)
        temp_name = f"informer_api_{uuid.uuid4().hex}.csv"
        temp_path = NPU_PROJECT_ROOT / temp_name

        original_root = self.args.root_path
        original_data = self.args.data_path

        try:
            df.to_csv(temp_path, index=False)
            self.args.root_path = str(NPU_PROJECT_ROOT) + os.sep
            self.args.data_path = temp_name

            self.exp.predict(self.setting, load=False)

            result_path = NPU_PROJECT_ROOT / "results" / self.setting / "real_prediction.npy"
            if not result_path.exists():
                raise FileNotFoundError(f"预测结果不存在: {result_path}")

            preds = np.load(result_path)[0]
            if preds.shape != (PRED_LEN, FEATURE_DIM):
                raise ValueError(
                    f"预测形状异常: {preds.shape}，期望 ({PRED_LEN}, {FEATURE_DIM})"
                )
            return preds.astype(np.float64), col_names
        finally:
            self.args.root_path = original_root
            self.args.data_path = original_data
            if temp_path.exists():
                temp_path.unlink()

    @staticmethod
    def _build_input_dataframe(
        history: np.ndarray,
        columns: List[str],
        start_time: Optional[str],
    ) -> pd.DataFrame:
        if start_time:
            start = pd.to_datetime(start_time)
        else:
            start = pd.Timestamp.now().floor("min") - pd.Timedelta(minutes=SEQ_LEN - 1)

        dates = pd.date_range(start=start, periods=SEQ_LEN, freq="min")
        data = {col: history[:, i].astype(float) for i, col in enumerate(columns)}
        data["date"] = dates.strftime("%Y-%m-%d %H:%M:%S")
        return pd.DataFrame(data)[["date"] + columns]
