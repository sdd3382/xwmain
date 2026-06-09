from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from .config import FEATURE_COLUMNS, FEATURE_DIM, PRED_LEN, SEQ_LEN


class PredictRequest(BaseModel):
    """192 行 × 3 列历史序列，列顺序默认 maxDelay, transData, procData。"""

    history: List[List[float]] = Field(
        ...,
        description=f"历史数据，形状 [{SEQ_LEN}, {FEATURE_DIM}]",
    )
    columns: Optional[List[str]] = Field(
        default=None,
        description="可选列名，须为 maxDelay/transData/procData 的排列",
    )
    start_time: Optional[str] = Field(
        default=None,
        description="首条记录时间，格式 YYYY-MM-DD HH:MM:SS；缺省则从当前时间往前推",
    )

    @field_validator("history")
    @classmethod
    def validate_history_shape(cls, value: List[List[float]]) -> List[List[float]]:
        if len(value) != SEQ_LEN:
            raise ValueError(f"history 行数必须为 {SEQ_LEN}，当前为 {len(value)}")
        for i, row in enumerate(value):
            if len(row) != FEATURE_DIM:
                raise ValueError(
                    f"history 第 {i + 1} 行列数必须为 {FEATURE_DIM}，当前为 {len(row)}"
                )
        return value

    @field_validator("columns")
    @classmethod
    def validate_columns(cls, value: Optional[List[str]]) -> Optional[List[str]]:
        if value is None:
            return value
        if len(value) != FEATURE_DIM:
            raise ValueError(f"columns 长度必须为 {FEATURE_DIM}")
        if set(value) != set(FEATURE_COLUMNS):
            raise ValueError(f"columns 必须为 {list(FEATURE_COLUMNS)} 的排列")
        return value


class PredictResponse(BaseModel):
    prediction: List[List[float]] = Field(
        ...,
        description=f"预测结果，形状 [{PRED_LEN}, {FEATURE_DIM}]",
    )
    columns: List[str]
    shape: List[int]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    checkpoint: Optional[str] = None
    device: Optional[str] = None
    npu_project_root: str
