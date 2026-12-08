import unittest
import os
import json
import tempfile
import shutil
import sys
from store import load_items, save_items, add_item, search, find_item

class TestStore(unittest.TestCase):
    def setUp(self):
        """테스트용 임시 디렉토리 및 데이터 설정"""
        self.test_dir = tempfile.mkdtemp()
        self.items = [
            {
                "filename": "A.png",
                "taken_at": "2026-12-01 09:00",
                "category": "영수증",
                "memo": "편의점 결제",
                "text": "우유 빵 합계 3000원"
            },
            {
                "filename": "B.png",
                "taken_at": "2026-12-05 18:00",
                "category": "일정",
                "memo": "과제 마감 안내",
                "text": "인공지능 입문 마감 12월 15일"
            },
            {
                "filename": "C.png",
                "taken_at": "2026-12-03 12:00",
                "category": "정보",
                "memo": "Python 기초",
                "text": "print 함수 사용법"
            },
            {
                "filename": "D.png",
                "taken_at": "2026-12-07 20:00",
                "category": "일정",
                "memo": "모임 약속",
                "text": "금요일 저녁 7시 강남역"
            }
        ]

    def tearDown(self):
        """임시 디렉토리 삭제"""
        shutil.rmtree(self.test_dir)

    def test_1(self):
        """1. 파일이 없는 경로를 load_items하면 빈 목록"""
        res = load_items(os.path.join(self.test_dir, "non_existent.json"))
        self.assertEqual(res, [])

    def test_2(self):
        """2. 4개를 save_items 한 뒤 load_items하면 같은 목록이고, 한글이 그대로 들어 있다"""
        path = os.path.join(self.test_dir, "items.json")
        save_items(self.items, path)
        loaded = load_items(path)
        self.assertEqual(loaded, self.items)

        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("편의점 결제", content)

    def test_3(self):
        """3. save_items할 때 없는 폴더(임시 폴더 아래 a/b/items.json)를 만든다"""
        path = os.path.join(self.test_dir, "a", "b", "items.json")
        save_items(self.items, path)
        self.assertTrue(os.path.exists(path))

    def test_4(self):
        """4. search(query='마감') -> B만"""
        res = search(self.items, query="마감")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]['filename'], "B.png")

    def test_5(self):
        """5. search(query='  마감  ') -> B만 (앞뒤 공백 무시)"""
        res = search(self.items, query="  마감  ")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]['filename'], "B.png")

    def test_6(self):
        """6. search(query='python') -> C만 (대소문자 무시)"""
        res = search(self.items, query="python")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]['filename'], "C.png")

    def test_7(self):
        """7. search(query='강남역') -> D만 (text에서 찾음)"""
        res = search(self.items, query="강남역")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]['filename'], "D.png")

    def test_8(self):
        """8. search(category='일정') -> D, B 순서 (최근 것부터)"""
        res = search(self.items, category="일정")
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0]['filename'], "D.png")
        self.assertEqual(res[1]['filename'], "B.png")

    def test_9(self):
        """9. search(query='마감', category='영수증') -> 빈 목록"""
        res = search(self.items, query="마감", category="영수증")
        self.assertEqual(res, [])

    def test_10(self):
        """10. search() -> D, B, C, A 순서"""
        res = search(self.items)
        filenames = [item['filename'] for item in res]
        self.assertEqual(filenames, ["D.png", "B.png", "C.png", "A.png"])

    def test_11(self):
        """11. 같은 filename과 taken_at으로 add_item을 두 번 하면 첫 번째는 True, 두 번째는 False"""
        test_list = []
        item = self.items[0].copy()
        self.assertTrue(add_item(test_list, item))
        self.assertFalse(add_item(test_list, item))
        self.assertEqual(len(test_list), 1)

    def test_12(self):
        """12. filename은 같고 taken_at이 다르면 둘 다 추가된다"""
        test_list = []
        item1 = self.items[0].copy()
        item2 = self.items[0].copy()
        item2['taken_at'] = "2026-12-01 10:00"
        self.assertTrue(add_item(test_list, item1))
        self.assertTrue(add_item(test_list, item2))
        self.assertEqual(len(test_list), 2)

    def test_13(self):
        """13. 임시 폴더에 내용이 '{깨진' 인 items.json을 만들고 load_items하면 json.JSONDecodeError가 난다 (assertRaises)"""
        path = os.path.join(self.test_dir, "broken.json")
        with open(path, 'w', encoding='utf-8') as f:
            f.write("{깨진")
        with self.assertRaises(json.JSONDecodeError):
            load_items(path)

    def test_14(self):
        """14. find_item: B 항목을 찾거나 None을 반환한다"""
        items = [
            {"filename": "A.png", "taken_at": "2026-12-01 09:00"},
            {"filename": "B.png", "taken_at": "2026-12-05 18:00"},
            {"filename": "C.png", "taken_at": "2026-12-03 12:00"},
            {"filename": "D.png", "taken_at": "2026-12-07 20:00"}
        ]
        self.assertEqual(find_item(items, "B.png", "2026-12-05 18:00"), items[1])
        self.assertIsNone(find_item(items, "B.png", "2026-12-05 19:00"))

if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestStore)
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)

    failed = len(result.failures) + len(result.errors)
    passed = result.testsRun - failed
    print(f"Passed: {passed}, Failed: {failed}")

    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)
