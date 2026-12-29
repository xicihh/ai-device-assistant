# 设备状态模拟库
device_db = {
    "DEV001": {
        "device_id": "DEV001",
        "name": "一号压缩机",
        "status": "在线",
        "temperature": 25.6,
        "run_hours": 1248,
        "last_alarm": "2026-01-05 08:12",
    },
    "DEV002": {
        "device_id": "DEV002",
        "name": "二号离心泵",
        "status": "离线",
        "temperature": 0,
        "run_hours": 892,
        "last_alarm": "2026-01-10 14:30",
    },
}

# 区域告警模拟库
alert_db = {
    "机房A": [
        {
            "id": 1,
            "level": "严重",
            "content": "DEV001温度超限",
            "time": "2026-01-05 08:12",
        },
        {
            "id": 2,
            "level": "一般",
            "content": "DEV003通信异常",
            "time": "2026-01-06 10:00",
        },
    ],
    "机房B": [
        {"id": 3, "level": "警告", "content": "湿度偏高", "time": "2026-01-07 16:20"},
    ],
}


# 时段简报模拟
def get_report(start, end):
    return {
        "time_range": f"{start} ~ {end}",
        "device_online_rate": 92.5,
        "total_alerts": 18,
        "fault_top3": ["温度超限", "通信异常", "电压波动"],
    }
