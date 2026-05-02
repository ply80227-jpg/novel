import asyncio
import io

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

router = APIRouter(prefix="/tts", tags=["tts"])


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50000)
    voice: str = Field(default="zh-CN-XiaoxiaoNeural")
    rate: str = Field(default="+0%")
    pitch: str = Field(default="+0Hz")


@router.post("/synthesize")
async def synthesize_tts(payload: TTSRequest):
    try:
        import edge_tts
    except ImportError:
        raise HTTPException(status_code=500, detail="edge-tts 未安装，请运行 pip install edge-tts")

    communicate = edge_tts.Communicate(
        text=payload.text,
        voice=payload.voice,
        rate=payload.rate,
        pitch=payload.pitch,
    )

    buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])

    if buffer.tell() == 0:
        raise HTTPException(status_code=500, detail="TTS 未生成任何音频数据")

    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="audio/mpeg",
        headers={"Content-Disposition": 'attachment; filename="tts-output.mp3"'},
    )


@router.get("/voices")
async def list_tts_voices(language: str = "zh"):
    try:
        import edge_tts
    except ImportError:
        raise HTTPException(status_code=500, detail="edge-tts 未安装")

    voices = await edge_tts.list_voices()
    filtered = [v for v in voices if v["Locale"].lower().startswith(language.lower())]
    return [
        {
            "name": v["ShortName"],
            "locale": v["Locale"],
            "gender": v["Gender"],
            "display_name": v.get("FriendlyName", v["ShortName"]),
        }
        for v in filtered
    ]
