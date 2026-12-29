import json
import os

import httpx
from app.api.mock_data import alert_db, device_db, get_report
from app.llm.functions import tool_functions
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("ARK_API_KEY")
BASE_URL = os.getenv("ARK_BASE_URL")
MODEL = os.getenv("ARK_MODEL")

# 执行函数调用的映射
func_map = {
    "query_device_status": lambda args: device_db.get(
        args.get("device_id", "").upper(), {}
    ),
    "query_region_alert": lambda args: {
        "total": len(alert_db.get(args.get("region"), [])),
        "list": alert_db.get(args.get("region"), []),
    },
    "query_timeslot_report": lambda args: get_report(
        args.get("start_time"), args.get("end_time")
    ),
}


async def chat_with_function(user_query: str):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    messages = [{"role": "user", "content": user_query}]

    # 第一步：让模型判断是否调用函数
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": tool_functions,
        "tool_choice": "auto",
    }

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f"{BASE_URL}/chat/completions", headers=headers, json=payload
        )
        resp_json = resp.json()

    msg = resp_json["choices"][0]["message"]

    # 如果模型选择调用函数
    if msg.get("tool_calls"):
        messages.append(msg)
        for tool_call in msg["tool_calls"]:
            func_name = tool_call["function"]["name"]
            func_args = json.loads(tool_call["function"]["arguments"])

            # 执行本地函数拿真实数据
            func_result = func_map.get(func_name, lambda x: {})(func_args)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(func_result, ensure_ascii=False),
                }
            )

        # 第二步：把结果塞回去，让模型生成自然语言回答
        payload2 = {"model": MODEL, "messages": messages}
        async with httpx.AsyncClient(timeout=60) as client:
            resp2 = await client.post(
                f"{BASE_URL}/chat/completions", headers=headers, json=payload2
            )
            final_answer = resp2.json()["choices"][0]["message"]["content"]

        return {
            "answer": final_answer,
            "raw_data": func_result,
            "function_called": func_name,
        }

    # 不需要调用函数，直接返回回答（走RAG或闲聊）
    return {"answer": msg["content"], "function_called": None, "raw_data": None}
