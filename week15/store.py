import json
import os

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "items.json")

def load_items(path):
    """path의 JSON 파일을 utf-8로 읽어 항목 목록을 돌려준다. 파일이 없으면 빈 목록을 돌려준다."""
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_items(items, path):
    """항목 목록을 path에 utf-8 JSON으로 저장한다. 한글은 그대로 저장하며, 폴더가 없으면 만든다."""
    dir_name = os.path.dirname(path)
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name)

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

def add_item(items, item):
    """filename과 taken_at이 둘 다 같은 항목이 이미 있으면 추가하지 않고 False를, 없으면 추가하고 True를 돌려준다."""
    for existing_item in items:
        if (existing_item.get('filename') == item.get('filename') and
            existing_item.get('taken_at') == item.get('taken_at')):
            return False
    items.append(item)
    return True

def find_item(items, filename, taken_at):
    """filename과 taken_at이 둘 다 같은 첫 항목을 돌려주고, 없으면 None을 돌려준다."""
    for item in items:
        if item.get('filename') == filename and item.get('taken_at') == taken_at:
            return item
    return None

def search(items, query="", category=""):
    """query와 category를 사용하여 필터링된 항목 목록을 돌려준다. 결과는 taken_at 기준 내림차순 정렬된다."""
    query = query.strip().lower()
    filtered = []

    for item in items:
        match_query = True
        if query:
            memo = item.get('memo', '').lower()
            text = item.get('text', '').lower()
            if query not in memo and query not in text:
                match_query = False

        match_category = True
        if category:
            if item.get('category') != category:
                match_category = False

        if match_query and match_category:
            filtered.append(item)

    # taken_at 기준 최근 순 정렬
    filtered.sort(key=lambda x: x['taken_at'], reverse=True)
    return filtered
