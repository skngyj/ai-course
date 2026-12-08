import unittest
import os
import sys
import tempfile
import shutil
import base64
import json
from unittest.mock import patch
from app import app

class TestApp(unittest.TestCase):
    def setUp(self):
        """테스트를 위한 임시 폴더와 설정 구성"""
        self.test_dir = tempfile.mkdtemp()
        self.test_db = os.path.join(self.test_dir, "items.json")
        app.config["DATA_PATH"] = self.test_db
        self.client = app.test_client()

    def tearDown(self):
        """테스트 후 임시 폴더 삭제"""
        shutil.rmtree(self.test_dir)

    def test_1_get_index(self):
        """1. GET / 는 200이고 본문에 viewport가 있다"""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"viewport", response.data)

    @patch("classify.classify_image")
    def test_2_classify_success(self, mock_classify):
        """2. POST /classify 성공 시 항목이 저장된다"""
        mock_classify.return_value = {"status": "ok", "category": "일정", "memo": "과제 마감", "text": "12월 15일"}
        fake_img = "data:image/png;base64," + base64.b64encode(b"fake").decode()
        payload = {
            "image": fake_img,
            "filename": "task.png",
            "taken_at": "2023-12-15 10:00"
        }
        response = self.client.post("/classify", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")
        
        # 저장 확인
        import store
        items = store.load_items(app.config["DATA_PATH"])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["memo"], "과제 마감")

    @patch("classify.classify_image")
    def test_3_classify_duplicate(self, mock_classify):
        """3. 같은 요청을 두 번 보내면 두 번째는 duplicate이다"""
        mock_classify.return_value = {"status": "ok", "category": "일정", "memo": "과제 마감", "text": "12월 15일"}
        fake_img = "data:image/png;base64," + base64.b64encode(b"fake").decode()
        payload = {
            "image": fake_img,
            "filename": "task.png",
            "taken_at": "2023-12-15 10:00"
        }
        # 첫 번째 요청
        self.client.post("/classify", json=payload)
        # 두 번째 요청
        response = self.client.post("/classify", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "duplicate")
        
        import store
        items = store.load_items(app.config["DATA_PATH"])
        self.assertEqual(len(items), 1)

    @patch("classify.classify_image")
    def test_4_classify_fail(self, mock_classify):
        """4. classify_image가 fail을 돌려주면 저장되지 않는다"""
        mock_classify.return_value = {"status": "fail", "message": "읽지 못했습니다"}
        fake_img = "data:image/png;base64," + base64.b64encode(b"fake").decode()
        payload = {
            "image": fake_img,
            "filename": "fail.png",
            "taken_at": "2023-12-15 10:00"
        }
        response = self.client.post("/classify", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "fail")
        
        import store
        items = store.load_items(app.config["DATA_PATH"])
        self.assertEqual(len(items), 0)

    @patch("classify.classify_image")
    def test_5_classify_error(self, mock_classify):
        """5. classify_image가 error를 돌려주면 저장되지 않는다"""
        mock_classify.return_value = {"status": "error", "message": "서버에 연결하지 못했습니다. 다시 시도해 주세요."}
        fake_img = "data:image/png;base64," + base64.b64encode(b"fake").decode()
        payload = {
            "image": fake_img,
            "filename": "err.png",
            "taken_at": "2023-12-15 10:00"
        }
        response = self.client.post("/classify", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "error")
        
        import store
        items = store.load_items(app.config["DATA_PATH"])
        self.assertEqual(len(items), 0)

    def test_6_missing_image(self):
        """6. image가 없는 요청은 400이다"""
        payload = {
            "filename": "test.png",
            "taken_at": "2023-12-15 10:00"
        }
        with patch("classify.classify_image") as mock_classify:
            response = self.client.post("/classify", json=payload)
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.get_json()["status"], "bad_request")
            mock_classify.assert_not_called()

    def test_7_invalid_image_format(self):
        """7. image가 data:로 시작하지 않으면 400이다"""
        payload = {
            "image": "abc",
            "filename": "test.png",
            "taken_at": "2023-12-15 10:00"
        }
        response = self.client.post("/classify", json=payload)
        self.assertEqual(response.status_code, 400)

    @patch("classify.classify_image")
    def test_8_mime_and_bytes(self, mock_classify):
        """8. classify_image에 전달된 mime과 bytes가 맞는지 확인한다"""
        mock_classify.return_value = {"status": "fail"}
        fake_bytes = b"fake"
        fake_img = "data:image/png;base64," + base64.b64encode(fake_bytes).decode()
        payload = {
            "image": fake_img,
            "filename": "test.png",
            "taken_at": "2023-12-15 10:00"
        }
        self.client.post("/classify", json=payload)
        mock_classify.assert_called_once_with(fake_bytes, "image/png")

    def test_9_search_query(self):
        """9. 검색 기능 테스트 (q)"""
        # 데이터 세팅
        import store
        items = [
            {"filename": "a.png", "taken_at": "2023-12-15 10:00", "category": "일정", "memo": "과제 마감", "text": "12월 15일"},
            {"filename": "b.png", "taken_at": "2023-12-16 10:00", "category": "영수증", "memo": "편의점", "text": "편의점 결제"}
        ]
        store.save_items(items, app.config["DATA_PATH"])

        # q=마감 검색
        response = self.client.get("/", query_string={"q": "마감"})
        self.assertIn("과제 마감".encode("utf-8"), response.data)
        self.assertNotIn("편의점".encode("utf-8"), response.data)

        # q=편의점 검색
        response = self.client.get("/", query_string={"q": "편의점"})
        self.assertIn("편의점".encode("utf-8"), response.data)
        self.assertNotIn("과제 마감".encode("utf-8"), response.data)

    def test_10_search_category(self):
        """10. 카테고리 필터링 테스트 (category)"""
        import store
        items = [
            {"filename": "a.png", "taken_at": "2023-12-15 10:00", "category": "일정", "memo": "과제 마감", "text": "12월 15일"},
            {"filename": "b.png", "taken_at": "2023-12-16 10:00", "category": "영수증", "memo": "편의점", "text": "편의점 결제"}
        ]
        store.save_items(items, app.config["DATA_PATH"])

        # category=영수증 검색
        response = self.client.get("/", query_string={"category": "영수증"})
        self.assertIn("편의점".encode("utf-8"), response.data)
        self.assertNotIn("과제 마감".encode("utf-8"), response.data)

    def test_11_html_structure(self):
        """11. GET / 의 본문에 <!DOCTYPE html> 과 <html 이 각각 정확히 1번씩 들어있다"""
        response = self.client.get("/")
        content = response.data.decode("utf-8")
        self.assertEqual(content.count("<!DOCTYPE html>"), 1)
        self.assertEqual(content.count("<html"), 1)

    @patch("classify.classify_image")
    def test_12_classify_duplicate_preexisting(self, mock_classify):
        """12. 이미 존재하는 항목(filename, taken_at 동일) 요청 시 duplicate 처리된다"""
        import store
        # 1. 임시 items.json에 데이터 먼저 저장
        existing_item = {"filename": "dup.png", "taken_at": "2026-12-08 10:00", "category": "정보", "memo": "이미 저장됨", "text": "t"}
        store.save_items([existing_item], app.config["DATA_PATH"])
        
        # 2. 같은 정보로 POST 요청
        fake_img = "data:image/png;base64," + base64.b64encode(b"fake").decode()
        payload = {
            "image": fake_img,
            "filename": "dup.png",
            "taken_at": "2026-12-08 10:00"
        }
        response = self.client.post("/classify", json=payload)
        
        # 3. 검증
        self.assertEqual(response.status_code, 200)
        res_json = response.get_json()
        self.assertEqual(res_json["status"], "duplicate")
        self.assertEqual(res_json["item"]["memo"], "이미 저장됨")
        
        # classify_image는 호출되지 않아야 함
        mock_classify.assert_not_called()
        
        # 저장된 항목은 여전히 1개여야 함
        items = store.load_items(app.config["DATA_PATH"])
        self.assertEqual(len(items), 1)

if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestApp)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    failed = len(result.failures) + len(result.errors)
    passed = result.testsRun - failed
    print(f"Passed: {passed}, Failed: {failed}")
    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)