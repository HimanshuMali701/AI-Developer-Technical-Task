import json
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse
from fastapi import UploadFile, File
from app.services.file_service import extract_text_from_file
from app.schemas.request import SummarizeRequest
from app.services.model_service import generate_summary_stream
from app.database.mongodb import summary_collection


router = APIRouter(prefix="/api/v1/summarize", tags=["Summarization"])


@router.post("/stream")
def summarize_text(data: SummarizeRequest, request: Request):

    if data.min_length >= data.max_length:
        raise HTTPException(
            status_code=400,
            detail="min_length must be smaller than max_length"
        )

    start_time = time.perf_counter()

    tokenizer = request.app.state.tokenizer
    model = request.app.state.model

    client_ip = (
        request.client.host if request.client else "unknown"
    )

    full_summary = []
    total_chunks = 0
    if not data.text.strip() or len(data.text.strip()) < 100:
        raise HTTPException(
            status_code=400,
            detail="Text must contain at least 100 characters"
        )

    def stream_response():

        nonlocal total_chunks

        try:
            for chunk in generate_summary_stream(
                text=data.text,
                tokenizer=tokenizer,
                model=model,
                min_length=data.min_length,
                max_length=data.max_length
            ):

                full_summary.append(chunk)
                total_chunks += 1

                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            response_time = (
                time.perf_counter() - start_time
            ) * 1000

            summary = "".join(full_summary)

            log_data = {
                "endpoint": "/api/v1/summarize/stream",
                "method": "POST",
                "client_ip": client_ip,
                "request_payload": {
                    "input_character_count": len(data.text),
                    "min_length": data.min_length,
                    "max_length": data.max_length
                },
                "response_payload": {
                    "summary": summary,
                    "total_streamed_chunks": total_chunks
                },
                "status_code": 200,
                "response_time_ms": response_time,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

            summary_collection.insert_one(log_data)

            yield f"data: {json.dumps({'done': True, 'total_time_ms': response_time})}\n\n"

        except Exception as e:

            print(f"Summarization Error: {e}")

            yield f"data: {json.dumps({'error': 'Summary generation failed'})}\n\n"


    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream"
    )

@router.post("/file/stream")
async def summarize_file(
    request: Request,
    file: UploadFile = File(...),
    min_length: int = 40,
    max_length: int = 150
):
    if min_length < 1 or max_length < 1 or min_length >= max_length:
        raise HTTPException(
            status_code=400,
            detail="Invalid generation parameters"
        )

    try:
        text = await extract_text_from_file(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    start_time = time.perf_counter()

    tokenizer = request.app.state.tokenizer
    model = request.app.state.model

    client_ip = request.client.host if request.client else "unknown"

    full_summary = []
    total_chunks = 0

    def stream_response():
        nonlocal total_chunks

        try:
            for chunk in generate_summary_stream(
                text=text,
                tokenizer=tokenizer,
                model=model,
                min_length=min_length,
                max_length=max_length
            ):
                full_summary.append(chunk)
                total_chunks += 1

                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            response_time = (time.perf_counter() - start_time) * 1000
            summary = "".join(full_summary)

            log_data = {
                "endpoint": "/api/v1/summarize/file/stream",
                "method": "POST",
                "client_ip": client_ip,
                "request_payload": {
                    "filename": file.filename,
                    "input_character_count": len(text),
                    "min_length": min_length,
                    "max_length": max_length
                },
                "response_payload": {
                    "summary": summary,
                    "total_streamed_chunks": total_chunks
                },
                "status_code": 200,
                "response_time_ms": response_time,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

            summary_collection.insert_one(log_data)

            yield f"data: {json.dumps({'done': True, 'total_time_ms': response_time})}\n\n"

        except Exception as e:
            print(f"File Summarization Error: {e}")

            yield f"data: {json.dumps({'error': 'File summarization failed'})}\n\n"

    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream"
    )
