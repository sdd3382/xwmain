import logging
from contextlib import asynccontextmanager
from typing import List, Optional

import numpy as np
from fastapi import FastAPI, HTTPException

from .config import HOST, NPU_PROJECT_ROOT, PORT, PRED_LEN, SEQ_LEN
from .predictor import InformerPredictor
from .schemas import HealthResponse, PredictRequest, PredictResponse

logger = logging.getLogger(__name__)

_predictor: Optional[InformerPredictor] = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global _predictor
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logger.info("加载 Informer 模型，NPU 项目路径: %s", NPU_PROJECT_ROOT)
    _predictor = InformerPredictor()
    _predictor.load()
    logger.info("模型就绪，设备: %s，checkpoint: %s", _predictor.device_name, _predictor.setting)
    yield


app = FastAPI(
    title="Informer 预测服务",
    description=f"输入 {SEQ_LEN}×3 历史序列，输出未来 {PRED_LEN}×3 预测结果",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    loaded = _predictor is not None and _predictor._loaded
    return HealthResponse(
        status="healthy" if loaded else "starting",
        model_loaded=loaded,
        checkpoint=_predictor.setting if loaded else None,
        device=_predictor.device_name if loaded else None,
        npu_project_root=str(NPU_PROJECT_ROOT),
    )


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    if _predictor is None:
        raise HTTPException(status_code=503, detail="模型尚未加载完成")

    try:
        history = np.asarray(request.history, dtype=np.float64)
        prediction, columns = _predictor.predict(
            history,
            columns=request.columns,
            start_time=request.start_time,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("预测失败")
        raise HTTPException(status_code=500, detail=f"预测失败: {exc}") from exc

    pred_list: List[List[float]] = prediction.tolist()
    return PredictResponse(
        prediction=pred_list,
        columns=columns,
        shape=[PRED_LEN, len(columns)],
    )


def run() -> None:
    import uvicorn

    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=False)


if __name__ == "__main__":
    run()
