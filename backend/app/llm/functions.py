tool_functions = [
    {
        "type": "function",
        "function": {
            "name": "query_device_status",
            "description": "查询单个设备的实时运行状态，包括在线状态、温度、运行时长",
            "parameters": {
                "type": "object",
                "properties": {
                    "device_id": {"type": "string", "description": "设备编号，如DEV001"}
                },
                "required": ["device_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_region_alert",
            "description": "查询指定区域的告警列表和统计",
            "parameters": {
                "type": "object",
                "properties": {
                    "region": {"type": "string", "description": "区域名称，如机房A"},
                    "start_time": {
                        "type": "string",
                        "description": "开始时间，格式YYYY-MM-DD",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "结束时间，格式YYYY-MM-DD",
                    },
                },
                "required": ["region"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_timeslot_report",
            "description": "查询指定时间段的整体运行简报",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_time": {
                        "type": "string",
                        "description": "开始时间，YYYY-MM-DD",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "结束时间，YYYY-MM-DD",
                    },
                    "region": {"type": "string", "description": "可选，指定区域"},
                },
                "required": ["start_time", "end_time"],
            },
        },
    },
]
