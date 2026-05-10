from __future__ import annotations

import os
from typing import Any

import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from transformers import pipeline


MODEL_NAME = "Hello-SimpleAI/chatgpt-detector-roberta"
DEVICE = -1
MAX_LENGTH = 512
BATCH_SIZE = 8

torch.set_num_threads(int(os.getenv("OMP_NUM_THREADS", "4")))


class DetectRequest(BaseModel):
    text: str = Field(..., min_length=1)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("text must not be empty")
        return text


class BatchDetectRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1)

    @field_validator("texts")
    @classmethod
    def texts_must_not_be_blank(cls, values: list[str]) -> list[str]:
        cleaned = [text.strip() for text in values]
        if any(not text for text in cleaned):
            raise ValueError("texts must not contain empty strings")
        return cleaned


class Prediction(BaseModel):
    label: str
    score: float


class DetectResponse(BaseModel):
    text_length: int
    prediction: Prediction


class BatchDetectResponse(BaseModel):
    count: int
    predictions: list[Prediction]


app = FastAPI(
    title="ChatGPT Detector API",
    description="REST API for local CPU inference with a Hugging Face text classifier.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    swagger_ui_parameters={
        "displayRequestDuration": True,
        "tryItOutEnabled": True,
        "defaultModelsExpandDepth": -1,
    },
)

classifier = pipeline(
    "text-classification",
    model=MODEL_NAME,
    tokenizer=MODEL_NAME,
    device=DEVICE,
)


def normalize_prediction(result: Any) -> Prediction:
    if isinstance(result, list):
        if not result:
            raise ValueError("empty inference result")
        result = result[0]

    if not isinstance(result, dict):
        raise ValueError("unexpected inference result")

    return Prediction(label=str(result["label"]), score=float(result["score"]))


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "ChatGPT Detector API is running",
        "swagger": "/swagger",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
    }


@app.get("/health")
def health() -> dict[str, str | int]:
    return {
        "status": "ok",
        "model": MODEL_NAME,
        "device": "cpu",
        "torch_threads": torch.get_num_threads(),
    }


@app.post("/detect", response_model=DetectResponse)
def detect(payload: DetectRequest) -> DetectResponse:
    try:
        result = classifier(
            payload.text,
            truncation=True,
            max_length=MAX_LENGTH,
        )
        prediction = normalize_prediction(result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Inference failed: {exc}") from exc

    return DetectResponse(
        text_length=len(payload.text),
        prediction=prediction,
    )


@app.post("/detect-batch", response_model=BatchDetectResponse)
def detect_batch(payload: BatchDetectRequest) -> BatchDetectResponse:
    try:
        results = classifier(
            payload.texts,
            truncation=True,
            max_length=MAX_LENGTH,
            batch_size=BATCH_SIZE,
        )
        predictions = [normalize_prediction(result) for result in results]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Inference failed: {exc}") from exc

    return BatchDetectResponse(
        count=len(payload.texts),
        predictions=predictions,
    )
