"""期末复习时间管理助手 - Flask 后端"""
from flask import Flask, jsonify, request, send_from_directory
import storage
import os

app = Flask(__name__, static_folder="static")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/data")
def get_data():
    data = storage.load()
    return jsonify(data)


@app.route("/api/subjects", methods=["POST"])
def add_subject():
    data = storage.load()
    name = request.json.get("name", "").strip()
    if not name:
        return jsonify({"error": "名称不能为空"}), 400
    if any(s["name"] == name for s in data["subjects"]):
        return jsonify({"error": "科目已存在"}), 400
    idx = len(data["subjects"]) % len(storage.SUBJECT_COLORS)
    sid = storage.next_id(data["subjects"])
    data["subjects"].append({"id": sid, "name": name, "color": storage.SUBJECT_COLORS[idx]})
    storage.save(data)
    return jsonify(data)


@app.route("/api/subjects/<int:sid>", methods=["DELETE"])
def delete_subject(sid):
    data = storage.load()
    data["subjects"] = [s for s in data["subjects"] if s["id"] != sid]
    data["tasks"] = [t for t in data["tasks"] if t["subject_id"] != sid]
    data["sessions"] = [s for s in data["sessions"] if s["subject_id"] != sid]
    data["schedule"] = [s for s in data["schedule"] if s["subject_id"] != sid]
    storage.save(data)
    return jsonify(data)


@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = storage.load()
    title = request.json.get("title", "").strip()
    sid = request.json.get("subject_id")
    deadline = request.json.get("deadline", "")
    if not title or not sid:
        return jsonify({"error": "任务名和科目不能为空"}), 400
    tid = storage.next_id(data["tasks"])
    data["tasks"].append({
        "id": tid, "subject_id": int(sid), "title": title,
        "done": False, "deadline": deadline, "created": storage.today_str()
    })
    storage.save(data)
    return jsonify(data)


@app.route("/api/tasks/<int:tid>", methods=["PUT"])
def update_task(tid):
    data = storage.load()
    for t in data["tasks"]:
        if t["id"] == tid:
            if "done" in request.json:
                t["done"] = request.json["done"]
            if "title" in request.json:
                t["title"] = request.json["title"]
            if "deadline" in request.json:
                t["deadline"] = request.json["deadline"]
            break
    storage.save(data)
    return jsonify(data)


@app.route("/api/tasks/<int:tid>", methods=["DELETE"])
def delete_task(tid):
    data = storage.load()
    data["tasks"] = [t for t in data["tasks"] if t["id"] != tid]
    storage.save(data)
    return jsonify(data)


@app.route("/api/sessions", methods=["POST"])
def add_session():
    data = storage.load()
    sid = request.json.get("subject_id")
    duration = request.json.get("duration_min", 25)
    if not sid:
        return jsonify({"error": "请选择科目"}), 400
    sid_val = storage.next_id(data["sessions"])
    data["sessions"].append({
        "id": sid_val, "subject_id": int(sid), "date": storage.today_str(),
        "duration_min": int(duration), "completed": True
    })
    storage.save(data)
    return jsonify(data)


@app.route("/api/schedule", methods=["POST"])
def add_schedule():
    data = storage.load()
    sid = request.json.get("subject_id")
    date_str = request.json.get("date")
    period = request.json.get("period")
    title = request.json.get("title", "")
    if not all([sid, date_str, period]):
        return jsonify({"error": "参数不完整"}), 400
    eid = storage.next_id(data["schedule"])
    data["schedule"].append({
        "id": eid, "subject_id": int(sid), "date": date_str,
        "period": period, "title": title.strip()
    })
    storage.save(data)
    return jsonify(data)


@app.route("/api/schedule/<int:eid>", methods=["DELETE"])
def delete_schedule(eid):
    data = storage.load()
    data["schedule"] = [s for s in data["schedule"] if s["id"] != eid]
    storage.save(data)
    return jsonify(data)


@app.route("/api/exam_date", methods=["PUT"])
def set_exam_date():
    data = storage.load()
    data["exam_date"] = request.json.get("exam_date", "")
    storage.save(data)
    return jsonify(data)


if __name__ == "__main__":
    print("路飞复习助手已启动: http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
