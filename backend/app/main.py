import asyncio
import json

from app.api.mock_data import alert_db, device_db, get_report
from app.llm.chat import chat_with_function
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

app = FastAPI(title="设备智能问答助手")

# 允许前端跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 1. 设备状态查询接口
@app.get("/api/device/status")
def device_status(device_id: str):
    device = device_db.get(device_id.upper())
    if not device:
        return {"code": 404, "msg": "设备不存在"}
    return {"code": 200, "data": device}


# 2. 区域告警查询接口
@app.get("/api/alert/region")
def region_alert(
    region: str, start_time: str | None = None, end_time: str | None = None
):
    alerts = alert_db.get(region, [])
    return {"code": 200, "data": {"total": len(alerts), "list": alerts}}


# 3. 时段简报查询接口
@app.get("/api/report/timeslot")
def timeslot_report(start_time: str, end_time: str, region: str | None = None):
    data = get_report(start_time, end_time)
    return {"code": 200, "data": data}


@app.post("/api/chat")
async def chat(query: str):
    result = await chat_with_function(query)
    return result


@app.on_event("startup")
async def startup():
    from app.rag.rag_engine import init_rag

    await init_rag()


@app.get("/api/chat/stream")
async def chat_stream(query: str):
    result = await chat_with_function(query)
    answer = result["answer"]

    async def event_generator():
        # 逐字输出，加延时模拟打字机效果
        for char in answer:
            yield json.dumps(
                {
                    "content": char,
                    "done": False,
                    "sources": [],
                    "verify_pass": result.get("verify_pass", True),
                },
                ensure_ascii=False,
            )
            await asyncio.sleep(0.03)  # 关键：每个字间隔30ms，数字越大越慢
        # 结束标记 + 附加信息
        yield json.dumps(
            {
                "content": "",
                "done": True,
                "sources": result.get("sources", []),
                "verify_pass": result.get("verify_pass", True),
            },
            ensure_ascii=False,
        )

    return EventSourceResponse(event_generator(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
