import unittest
from unittest.mock import patch, MagicMock
import classify

class TestClassify(unittest.TestCase):

    # --- parse_result 테스트 ---

    def test_parse_result_1(self):
        """1. 정상적인 JSON 데이터"""
        text = '{"category": "영수증", "memo": "편의점", "text": "우유"}'
        expected = {"status": "ok", "category": "영수증", "memo": "편의점", "text": "우유"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_2(self):
        """2. json 마크다운이 포함된 경우"""
        text = '```json\n{"category": "일정", "memo": "m", "text": "t"}\n```'
        expected = {"status": "ok", "category": "일정", "memo": "m", "text": "t"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_3(self):
        """3. json 표시 없는 울타리만 있는 경우"""
        text = '```\n{"category": "쇼핑", "memo": "m", "text": "t"}\n```'
        expected = {"status": "ok", "category": "쇼핑", "memo": "m", "text": "t"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_4(self):
        """4. 울타리 앞뒤에 설명이 있는 경우"""
        text = '분류 결과입니다.\n```json\n{"category": "정보", "memo": "m", "text": "t"}\n```\n참고하세요.'
        expected = {"status": "ok", "category": "정보", "memo": "m", "text": "t"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_5(self):
        """5. 지정되지 않은 카테고리 (기타로 분류되어야 함)"""
        text = '{"category": "공지", "memo": "m", "text": "t"}'
        expected = {"status": "ok", "category": "기타", "memo": "m", "text": "t"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_6(self):
        """6. 카테고리 앞뒤 공백 처리"""
        text = '{"category": " 일정 ", "memo": "m", "text": "t"}'
        expected = {"status": "ok", "category": "일정", "memo": "m", "text": "t"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_7(self):
        """7. category가 없는 경우 (기타로 분류)"""
        text = '{"memo": "메모만", "text": "t"}'
        expected = {"status": "ok", "category": "기타", "memo": "메모만", "text": "t"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_8(self):
        """8. 깨진 JSON"""
        text = '{"category": "영수증"'
        expected = {"status": "fail", "message": "읽지 못했습니다"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_9(self):
        """9. 빈 문자열"""
        text = ''
        expected = {"status": "fail", "message": "읽지 못했습니다"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_10(self):
        """10. None 입력"""
        text = None
        expected = {"status": "fail", "message": "읽지 못했습니다"}
        self.assertEqual(classify.parse_result(text), expected)

    def test_parse_result_11(self):
        """11. 리스트 형태의 입력"""
        text = '[1, 2, 3]'
        expected = {"status": "fail", "message": "읽지 못했습니다"}
        self.assertEqual(classify.parse_result(text), expected)

    # --- classify_image 테스트 ---

    @patch('classify.ask')
    @patch('time.sleep')
    def test_classify_image_error(self, mock_sleep, mock_ask):
        """12. ask가 계속 실패했을 때 재시도 후 에러 반환 검사"""
        mock_ask.side_effect = Exception("Connection error")
        
        result = classify.classify_image(b"fake_image_bytes", "image/jpeg")
        
        self.assertEqual(result, {"status": "error", "message": "서버에 연결하지 못했습니다. 다시 시도해 주세요."})
        self.assertEqual(mock_ask.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

if __name__ == "__main__":
    import sys
    # Capture results manually to match the required output format
    runner = unittest.TextTestRunner(verbosity=0)
    suite = unittest.TestLoader().loadTestsFromTestCase(TestClassify)
    result = runner.run(suite)
    
    passed = result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped)
    failed = len(result.failures) + len(result.errors)
    
    print(f"Passed: {passed}, Failed: {failed}")
    
    if failed > 0:
        sys.exit(1)
    sys.exit(0)