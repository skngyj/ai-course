import os
import time
import base64
import json
import re
from openai import OpenAI

client = OpenAI(base_url="https://krchoi.com/gemma4/v1", api_key="none")

def ask(prompt, image_bytes=None, mime="image/jpeg"):
    content = [{"type": "text", "text": prompt}]
    if image_bytes:
        url = f"data:{mime};base64," + base64.b64encode(image_bytes).decode()
        content.append({"type": "image_url", "image_url": {"url": url}})
    r = client.chat.completions.create(model="gemma4", messages=[{"role": "user", "content": content}])
    return r.choices[0].message.content

def parse_json(text):
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    try:
        return json.loads(m.group(1) if m else text)
    except (json.JSONDecodeError, TypeError):
        return None

def parse_result(text):
    if text is None or text == "":
        return {"status": "fail", "message": "읽지 못했습니다"}
    
    parsed = parse_json(text)
    
    if parsed is None or not isinstance(parsed, dict):
        return {"status": "fail", "message": "읽지 못했습니다"}
    
    category = parsed.get("category", "")
    if isinstance(category, str):
        category = category.strip()
    else:
        category = ""
        
    valid_categories = ["영수증", "일정", "쇼핑", "정보"]
    if category not in valid_categories:
        category = "기타"
    
    memo = parsed.get("memo", "")
    if not isinstance(memo, str):
        memo = ""
        
    text_content = parsed.get("text", "")
    if not isinstance(text_content, str):
        text_content = ""
        
    return {
        "status": "ok",
        "category": category,
        "memo": memo,
        "text": text_content
    }

def classify_image(image_bytes, mime):
    prompt_path = os.path.join(os.path.dirname(__file__), "prompt.txt")
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            prompt = f.read()
    except Exception as e:
        return {"status": "error", "message": f"프롬프트를 읽지 못했습니다: {e}"}
    
    response_text = ""
    for attempt in range(3):
        try:
            response_text = ask(prompt, image_bytes=image_bytes, mime=mime)
            break
        except Exception:
            if attempt < 2:
                time.sleep(5)
                continue
            else:
                return {"status": "error", "message": "서버에 연결하지 못했습니다. 다시 시도해 주세요."}

    return parse_result(response_text)