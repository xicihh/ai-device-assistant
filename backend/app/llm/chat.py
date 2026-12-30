import json
import os

import httpx
from app.api.mock_data import alert_db, device_db, get_report
from app.llm.functions import tool_functions
from app.rag.rag_engine import init_rag, retrieve
from app.verify.hallucination_check import verify_answer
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
    # 先判断是否是运维手册类问题（简单关键词判断，最小版够用）
    manual_keywords = ["重启", "怎么操作", "步骤", "巡检", "故障处理", "说明书", "手册"]
    is_manual_query = any(k in user_query for k in manual_keywords)

    if is_manual_query:
        docs = await retrieve(user_query)
        context = "\n".join([d["content"] for d in docs])
        prompt = f"""请基于以下参考资料回答用户问题，回答末尾标注引用来源。
参考资料：
{context}
用户问题：{user_query}"""

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {"model": MODEL, "messages": [{"role": "user", "content": prompt}]}
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{BASE_URL}/chat/completions", headers=headers, json=payload
            )
            answer = resp.json()["choices"][0]["message"]["content"]
        return {"answer": answer, "function_called": None, "sources": docs}

    # 否则走 Function Calling 流程
    # ... 原有函数调用逻辑保持不变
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
            # 👇 临时添加，强制输出错误数据，用于演示拦截效果
            # final_answer = "DEV001当前温度是35.8℃，累计运行了2000小时。"
            # 👇 2. 核心接入点：生成回答后、返回前，执行后置校验
        is_pass, final_answer = verify_answer(final_answer, func_result, func_name)
        return {
            "answer": final_answer,
            "raw_data": func_result,
            "function_called": func_name,
            "verify_pass": is_pass,
        }

    # 不需要调用函数，直接返回回答（走RAG或闲聊）
    return {"answer": msg["content"], "function_called": None, "raw_data": None}
