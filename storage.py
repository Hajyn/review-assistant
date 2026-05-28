"""数据存储层 - JSON 文件读写、自动 ID 生成、默认数据初始化"""
import json
import os
from datetime import date

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

SUBJECT_COLORS = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD",
                  "#FF8C42", "#98D8C8", "#F7DC6F", "#BB8FCE", "#85C1E9", "#F1948A"]


def load():
    if not os.path.exists(DATA_FILE):
        return _default_data()
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _default_data():
    return {
        "subjects": [],
        "tasks": [],
        "sessions": [],
        "schedule": [],
        "exam_date": ""
    }


def next_id(items):
    if not items:
        return 1
    return max(item["id"] for item in items) + 1


def get_subject_by_id(data, sid):
    for s in data["subjects"]:
        if s["id"] == sid:
            return s
    return None


def get_subject_name(data, sid):
    s = get_subject_by_id(data, sid)
    return s["name"] if s else "未知"


def get_subject_color(data, sid):
    s = get_subject_by_id(data, sid)
    return s["color"] if s else "#999999"


def today_str():
    return date.today().isoformat()
