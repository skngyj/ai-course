import os
import csv
from PIL import Image, ImageDraw, ImageFont

def create_samples():
    output_dir = os.path.join(os.getcwd(), "samples")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    font_path = r"C:\Windows\Fonts\malgun.ttf"
    width, height = 720, 1280
    bg_color = (255, 255, 255)
    bar_color = (240, 240, 240)
    text_color = (0, 0, 0)
    accent_color = (50, 50, 50)

    try:
        font_bold = ImageFont.truetype(font_path, 40)
        font_mid = ImageFont.truetype(font_path, 30)
        font_small = ImageFont.truetype(font_path, 20)
    except OSError:
        print(f"Error: Could not find font at {font_path}.")
        return

    samples_data = [
        {"file": "sample01.png", "category": "영수증", "app": "편의점 POS", "lines": ["[편의점 영수증]", "", "CU 가상편의점", "2026-12-08 14:30", "", "우유 1000원", "빵 1500원", "껌 500원", "", "----------------", "합계: 3000원"]},
        {"file": "sample02.png", "category": "영수증", "app": "카페 주문", "lines": ["[CAFE ORDER]", "", "커피하우스", "아메리카노 4500원", "라떼 5000원", "", "----------------", "총액: 9500원"]},
        {"file": "sample03.png", "category": "영수증", "app": "쇼핑몰 앱", "lines": ["주문 완료!", "", "주문번호: 20261208-001", "결제금액: 55,000원", "감사합니다.", "결제가 정상적으로 완료되었습니다."]},
        {"file": "sample04.png", "category": "일정", "app": "학사관리", "lines": ["공지사항", "", "[과제 마감 안내]", "과목: 인공지능 입문", "내용: 실습 보고서 제출", "마감: 2026-12-15 23:59까지"]},
        {"file": "sample05.png", "category": "일정", "app": "메신저", "lines": ["친구들 채팅방", "", "철수: 이번 주 금요일 어때?", "영희: 나 좋아! 어디서 봐?", "민수: 난 저녁 7시에 가능해.", "지수: 강남역 10번 출구에서 보자!"]},
        {"file": "sample06.png", "category": "일정", "app": "병원 알림", "lines": ["[병원 예약 확인]", "", "튼튼내과 예약 알림", "날짜: 2026년 12월 10일", "시간: 오후 3시 30분", "준비물: 신분증"]},
        {"file": "sample07.png", "category": "쇼핑", "app": "쇼핑몰", "lines": ["상품 상세보기", "", "무선 헤드셋 Pro", "가격: 129,000원", "할인율: 20% OFF", "", "[장바구니 담기]"]},
        {"file": "sample08.png", "category": "쇼핑", "app": "가격비교", "lines": ["최저가 비교 결과", "", "상품: 갤럭시 탭", "1. A몰: 800,000원", "2. B몰: 810,000원", "3. C몰: 825,000원"]},
        {"file": "sample09.png", "category": "쇼핑", "app": "위시리스트", "lines": ["나의 위시리스트", "", "키보드 - 50,000원", "마우스 - 30,000원", "모니터 - 200,000원", "책상 - 150,000원"], "use_tiny": True},
        {"file": "sample10.png", "category": "정보", "app": "블로그", "lines": ["Python 기초 공부", "", "파이썬 출력법:", "print(\"Hello World\")", "위 코드는 화면에 문자를 출력합니다."]},
        {"file": "sample11.png", "category": "정보", "app": "학교 홈페이지", "lines": ["도서관 이용 안내", "", "평일: 09:00 ~ 22:00", "주말: 10:00 ~ 18:00", "휴관일: 매주 월요일"]},
        {"file": "sample12.png", "category": "정보", "app": "요리 앱", "lines": ["계란볶음밥 레시피", "", "[재료]", "계란 2개, 밥 1공기, 파 약간", "", "[순서]", "1. 파를 볶는다. 2. 계란을 넣는다."]}
    ]

    answers = []

    for data in samples_data:
        img = Image.new('RGB', (width, height), color=bg_color)
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, width, 80], fill=bar_color)
        draw.text((width//2 - 80, 25), data["app"], fill=accent_color, font=font_bold)
        
        current_y = 120
        for line in data["lines"]:
            if data.get("use_tiny"):
                try:
                    f = ImageFont.truetype(font_path, 14)
                except:
                    f = font_small
            elif "[" in line or "]" in line or "!" in line:
                f = font_bold
            else:
                f = font_mid

            draw.text((50, current_y), line, fill=text_color, font=f)
            current_y += 50 if f == font_bold else 40

        img.save(os.path.join(output_dir, data["file"]))
        answers.append({"file": data["file"].replace(".png", ""), "category": data["category"]})

    with open(os.path.join(output_dir, "answers.csv"), "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "category"])
        writer.writeheader()
        writer.writerows(answers)

    print(f"Successfully created {len(samples_data)} samples in {output_dir}")

if __name__ == "__main__":
    create_samples()