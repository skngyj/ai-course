import base64
import json
import re
import os
import sys
import time
import csv
from datetime import datetime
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

def main():
    num_rounds = 3
    if len(sys.argv) > 1:
        num_rounds = int(sys.argv[1])

    samples_dir = "samples"
    answers_file = os.path.join(samples_dir, "answers.csv")
    prompt_file = "prompt.txt"
    results_dir = "results"

    if not os.path.exists(prompt_file):
        print(f"Error: {prompt_file} not found.")
        return

    with open(prompt_file, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    answers = {}
    try:
        with open(answers_file, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                answers[row["file"]] = row["category"]
    except Exception as e:
        print(f"Error reading answers: {e}")
        return

    all_runs_data = [] # List of dicts: {round, file, answer, result_cat, is_correct, memo, time}
    
    file_list = sorted(list(answers.keys()))
    
    for round_idx in range(1, num_rounds + 1):
        round_correct_count = 0
        for file_name in file_list:
            img_path = os.path.join(samples_dir, f"{file_name}.png")
            target_cat = answers[file_name]
            
            if not os.path.exists(img_path):
                print(f"{round_idx}회차 {file_name} 파일 없음")
                continue

            result_cat = ""
            memo = ""
            is_correct = False
            start_time = time.time()
            
            success = False
            for attempt in range(3): # Max 2 retries (total 3 attempts)
                try:
                    with open(img_path, "rb") as img_f:
                        img_bytes = img_f.read()
                    
                    response_text = ask(prompt_template, image_bytes=img_bytes, mime="image/png")
                    parsed = parse_json(response_text)
                    
                    if parsed is None:
                        result_cat = "실패"
                        memo = ""
                    else:
                        result_cat = parsed.get("category", "Unknown")
                        memo = parsed.get("memo", "")
                        # Check if category is one of the valid ones
                        valid_cats = ["영수증", "일정", "쇼핑", "정보"]
                        if result_cat not in valid_cats:
                            pass # Keep as is per instruction
                        
                        if result_cat == target_cat:
                            is_correct = True
                            round_correct_count += 1
                    
                    success = True
                    break
                except Exception as e:
                    if attempt < 2:
                        time.sleep(5)
                        continue
                    else:
                        result_cat = "오류"
                        memo = str(e)
            
            elapsed = time.time() - start_time
            status_str = "O" if is_correct else "X"
            print(f"{round_idx}회차 {file_name} 정답={target_cat} 결과={result_cat} {status_str} ({elapsed:.1f}초)")
            
            all_runs_data.append({
                "round": round_idx,
                "file": file_name,
                "answer": target_cat,
                "result_cat": result_cat,
                "is_correct": is_correct,
                "memo": memo,
                "time": elapsed
            })

        print(f"{round_idx}회차 {round_correct_count}/{len(file_list)}")

    # Summary Statistics
    print("\n--- Summary ---")
    # 1. 회차별 정답 수 (already printed during execution, but let's recap)
    # 2. 평균 정답률
    total_attempts = len(all_runs_data)
    total_correct = sum(1 for d in all_runs_data if d["is_correct"])
    avg_accuracy = (total_correct / total_attempts * 100) if total_attempts > 0 else 0
    print(f"평균 정답률: {avg_accuracy:.2f}%")

    # 3. 3회 결과가 모두 같은 이미지 수 (If rounds > 3, we consider first 3)
    same_result_count = 0
    for file_name in file_list:
        file_results = [d["result_cat"] for d in all_runs_data if d["file"] == file_name]
        if len(file_results) >= num_rounds and len(set(file_results[:num_rounds])) == 1:
            # Note: Instruction says "3회 결과가 모두 같은 이미지 수", assuming num_rounds is used
            same_result_count += 1
    print(f"{num_rounds}회 결과가 모두 같은 이미지 수: {same_result_count}")

    # 4. 한 번이라도 틀린 이미지 목록과 각 회차 결과
    print("\n한 번이라도 틀린 이미지 목록:")
    for file_name in file_list:
        file_data = [d for d in all_runs_data if d["file"] == file_name]
        if any(not d["is_correct"] for d in file_data):
            res_summary = []
            for d in file_data:
                res_summary.append(f"R{d['round']}:{d['result_cat']}")
            print(f"- {file_name}: {', '.join(res_summary)}")

    # Save to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    os.makedirs(results_dir, exist_ok=True)
    output_file = os.path.join(results_dir, f"eval_{timestamp}.csv")
    try:
        with open(output_file, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["round", "file", "answer", "result_cat", "is_correct", "memo", "time"])
            for d in all_runs_data:
                writer.writerow([d["round"], d["file"], d["answer"], d["result_cat"], d["is_correct"], d["memo"], d["time"]])
        print(f"\n결과가 {output_file} 에 저장되었습니다.")
    except Exception as e:
        print(f"Error saving CSV: {e}")

if __name__ == "__main__":
    main()