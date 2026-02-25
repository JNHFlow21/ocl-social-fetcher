#!/usr/bin/env python3
"""
Tests for douyin-transcript.py
TDD: Red -> Green -> Refactor
"""

import unittest
import sys
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

# 添加被测文件到路径
sys.path.insert(0, str(Path(__file__).parent))

from douyin_transcript import (
    _extract_urls,
    _is_douyin_related,
    _extract_aweme_id,
    _to_no_watermark_url,
    _slugify,
    _fmt_ts,
)


class TestDouyinTranscript(unittest.TestCase):
    """抖音文字稿提取功能测试"""

    # ============ URL 提取测试 ============
    def test_extract_urls_from_text(self):
        """从文本中提取 URL"""
        text = "看看这个视频 https://v.douyin.com/OFaav1O-bKg/ 很不错"
        urls = _extract_urls(text)
        self.assertEqual(len(urls), 1)
        self.assertEqual(urls[0], "https://v.douyin.com/OFaav1O-bKg/")

    def test_extract_urls_multiple(self):
        """提取多个 URL"""
        text = "https://a.com 和 https://b.com"
        urls = _extract_urls(text)
        self.assertEqual(len(urls), 2)

    def test_extract_urls_empty(self):
        """无 URL 时返回空列表"""
        urls = _extract_urls("没有链接的文本")
        self.assertEqual(urls, [])

    # ============ 抖音链接判断测试 ============
    def test_is_douyin_related_true(self):
        """判断是抖音链接"""
        self.assertTrue(_is_douyin_related("https://v.douyin.com/xxx"))
        self.assertTrue(_is_douyin_related("https://www.iesdouyin.com/xxx"))

    def test_is_douyin_related_false(self):
        """判断非抖音链接"""
        self.assertFalse(_is_douyin_related("https://youtube.com/xxx"))
        self.assertFalse(_is_douyin_related("https://example.com"))

    # ============ aweme_id 提取测试 ============
    def test_extract_aweme_id_from_video_path(self):
        """从视频路径提取 aweme_id"""
        url = "https://www.douyin.com/video/7610621171151334399"
        aweme_id = _extract_aweme_id(url)
        self.assertEqual(aweme_id, "7610621171151334399")

    def test_extract_aweme_id_from_query(self):
        """从 query 参数提取 aweme_id"""
        url = "https://example.com?aweme_id=1234567890"
        aweme_id = _extract_aweme_id(url)
        self.assertEqual(aweme_id, "1234567890")

    def test_extract_aweme_id_none(self):
        """无 aweme_id 返回 None"""
        aweme_id = _extract_aweme_id("https://example.com")
        self.assertIsNone(aweme_id)

    # ============ 无水印 URL 转换测试 ============
    def test_to_no_watermark_url(self):
        """转换无水印 URL"""
        url = "https://example.com/playwm/video.mp4"
        no_wm = _to_no_watermark_url(url)
        self.assertEqual(no_wm, "https://example.com/play/video.mp4")

    # ============ slugify 测试 ============
    def test_slugify_normal(self):
        """正常字符串 slugify"""
        result = _slugify("Hello World")
        self.assertEqual(result, "hello_world")

    def test_slugify_chinese(self):
        """中文字符串 slugify"""
        result = _slugify("抖音视频 123")
        self.assertEqual(result, "抖音视频_123")

    def test_slugify_empty(self):
        """空字符串返回默认值"""
        result = _slugify("")
        self.assertEqual(result, "douyin_video")

    # ============ 时间格式化测试 ============
    def test_fmt_ts_seconds(self):
        """格式化秒数"""
        self.assertEqual(_fmt_ts(0), "00:00:00")
        self.assertEqual(_fmt_ts(61), "00:01:01")
        self.assertEqual(_fmt_ts(3661), "01:01:01")


class TestIntegration(unittest.TestCase):
    """集成测试"""

    @patch('douyin_transcript._http_get_effective_url')
    @patch('douyin_transcript._http_get_text')
    def test_get_no_watermark_url_flow(self, mock_get_text, mock_get_url):
        """测试完整流程"""
        # 模拟 HTTP 响应 - 注意 aweme_id 必须在 resolved_url 中
        mock_get_url.side_effect = [
            "https://www.iesdouyin.com/share/video/1234567890/",  # 短链接解析
            "https://cdn.example.com/video.mp4"  # 直链
        ]
        mock_get_text.return_value = '''
        <html>
        <script>window._ROUTER_DATA = {
            "loaderData": {
                "video": {
                    "videoInfoRes": {
                        "item_list": [{
                            "aweme_id": "1234567890",
                            "desc": "测试视频",
                            "author": {"nickname": "测试作者"},
                            "video": {
                                "play_addr": {
                                    "url_list": ["https://example.com/playwm/video.mp4"]
                                }
                            }
                        }]
                    }
                }
            }
        };</script>
        </html>
        '''

        from douyin_transcript import get_no_watermark_url
        result = get_no_watermark_url("https://v.douyin.com/xxx")

        self.assertEqual(result["aweme_id"], "1234567890")
        self.assertEqual(result["title"], "测试视频")
        self.assertEqual(result["author"], "测试作者")
        self.assertIn("no_watermark_url", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
