import json
import re


def extract_numbers(text):
    """从文本中提取所有数字"""
    return [float(n) for n in re.findall(r"\d+\.?\d*", text)]


def verify_answer(answer: str, raw_data: dict, func_name: str):
    """
    比对模型回答和接口原始数据的关键数字
    返回 (是否通过, 修正后的回答)
    """
    if not raw_data:
        return True, answer

    # 提取接口真实关键值
    truth_numbers = []
    if func_name == "query_device_status":
        truth_numbers = [raw_data.get("temperature", 0), raw_data.get("run_hours", 0)]
    elif func_name == "query_region_alert":
        truth_numbers = [raw_data.get("total", 0)]
    elif func_name == "query_timeslot_report":
        truth_numbers = [
            raw_data.get("device_online_rate", 0),
            raw_data.get("total_alerts", 0),
        ]

    answer_numbers = extract_numbers(answer)

    # 简单校验：真实值是否都出现在回答里（误差0.1内）
    for truth in truth_numbers:
        matched = any(abs(ans - truth) < 0.1 for ans in answer_numbers)
        if not matched:
            # 校验不通过，返回官方数据
            return (
                False,
                f"⚠️ 数据校验未通过，以下为官方查询结果：\n```json\n{json.dumps(raw_data, ensure_ascii=False, indent=2)}\n```",
            )

    return True, answer
