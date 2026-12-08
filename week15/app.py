from flask import Flask, render_template, request, jsonify
import base64
import classify
import store

app = Flask(__name__)
app.config["DATA_PATH"] = store.DATA_PATH

@app.route("/")
def index():
    q = request.args.get("q", "")
    category = request.args.get("category", "")
    items = store.load_items(app.config["DATA_PATH"])
    result_items = store.search(items, q, category)
    return render_template("index.html", items=result_items, q=q, category=category)

@app.route("/classify", methods=["POST"])
def classify_endpoint():
    data = request.get_json()
    if not data:
        return jsonify({"status": "bad_request", "message": "요청 형식이 잘못되었습니다."}), 400

    image_str = data.get("image")
    filename = data.get("filename")
    taken_at = data.get("taken_at")

    if not image_str or not filename or not taken_at:
        return jsonify({"status": "bad_request", "message": "요청 형식이 잘못되었습니다."}), 400

    if not image_str.startswith("data:") or ";base64," not in image_str:
        return jsonify({"status": "bad_request", "message": "요청 형식이 잘못되었습니다."}), 400

    try:
        header, encoded = image_str.split(";base64,", 1)
        mime = header.split(":", 1)[1]
        image_bytes = base64.b64decode(encoded)
    except Exception:
        return jsonify({"status": "bad_request", "message": "요청 형식이 잘못되었습니다."}), 400

    items = store.load_items(app.config["DATA_PATH"])
    existing_item = store.find_item(items, filename, taken_at)
    if existing_item:
        return jsonify({"status": "duplicate", "item": existing_item}), 200

    result = classify.classify_image(image_bytes, mime)

    if result.get("status") == "ok":
        item = {
            "filename": filename,
            "taken_at": taken_at,
            "category": result.get("category"),
            "memo": result.get("memo"),
            "text": result.get("text")
        }
        items = store.load_items(app.config["DATA_PATH"])
        added = store.add_item(items, item)
        store.save_items(items, app.config["DATA_PATH"])
        
        if added:
            return jsonify({"status": "ok", "item": item}), 200
        else:
            return jsonify({"status": "duplicate", "item": item}), 200
    else:
        return jsonify(result), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)