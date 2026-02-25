#!/usr/bin/env python3
"""
抖音视频文字稿提取器
整合：无水印直链获取 + 视频下载 + ASR 转录
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


# ============ 配置 ============
TRIM_CHARS = " \t\r\n\"'<>[](){}。，、！？；："
MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1"
)
URL_RE = re.compile(r"https?://[^\s]+")
AWEME_ID_RE = re.compile(r"(?:/video/|/share/video/)(\d{8,24})")


# ============ 工具函数 ============
def _die(message: str, code: int = 1) -> None:
    print(f"❌ Error: {message}", file=sys.stderr)
    raise SystemExit(code)


def _log(message: str) -> None:
    print(f"ℹ️  {message}", file=sys.stderr)


def _slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value[:100] if value else "douyin_video"


def _is_url(text: str) -> bool:
    parsed = urllib.parse.urlparse(text)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _run(cmd: list[str], log_file: Path | None = None) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        log_file.write_text((proc.stdout or "") + "\n" + (proc.stderr or ""), encoding="utf-8")
    if proc.returncode != 0:
        _die(f"Command failed: {' '.join(cmd)}")
    return proc


# ============ 抖音直链提取 ============
def _extract_urls(raw_text: str) -> list[str]:
    return [url.strip(TRIM_CHARS) for url in URL_RE.findall(raw_text or "")]


def _is_douyin_related(url: str) -> bool:
    host = urllib.parse.urlparse(url).netloc.lower()
    return any(key in host for key in ("douyin.com", "iesdouyin.com", "snssdk.com", "ixigua.com"))


def _http_get_effective_url(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": MOBILE_UA})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.geturl()


def _http_get_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": MOBILE_UA,
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="ignore")


def _extract_aweme_id(text: str) -> str | None:
    match = AWEME_ID_RE.search(text)
    if match:
        return match.group(1)
    parsed = urllib.parse.urlparse(text)
    query = urllib.parse.parse_qs(parsed.query)
    for key in ("aweme_id", "item_id", "modal_id"):
        values = query.get(key)
        if values and values[0].isdigit():
            return values[0]
    return None


def _extract_router_data(html: str) -> dict[str, Any]:
    match = re.search(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})</script>", html, re.S)
    if not match:
        _die("Unable to find `window._ROUTER_DATA` in share page.")
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        _die(f"Failed to parse router JSON: {exc}")
    raise AssertionError("unreachable")


def _find_video_item(router_data: dict[str, Any]) -> dict[str, Any]:
    loader_data = router_data.get("loaderData")
    if not isinstance(loader_data, dict):
        _die("Unexpected router data: missing loaderData.")
    for value in loader_data.values():
        if not isinstance(value, dict):
            continue
        video_info = value.get("videoInfoRes")
        if not isinstance(video_info, dict):
            continue
        item_list = video_info.get("item_list")
        if isinstance(item_list, list) and item_list and isinstance(item_list[0], dict):
            return item_list[0]
    _die("Unable to locate video item in router data.")
    raise AssertionError("unreachable")


def _first_url_block(block: Any) -> str | None:
    if not isinstance(block, dict):
        return None
    url_list = block.get("url_list")
    if isinstance(url_list, list):
        for item in url_list:
            if isinstance(item, str) and item.startswith("http"):
                return item
    return None


def _extract_play_url_from_item(item: dict[str, Any]) -> str:
    video = item.get("video", {})
    if not isinstance(video, dict):
        _die("Video metadata is missing.")

    candidate_blocks: list[Any] = [
        video.get("play_addr"),
        video.get("download_addr"),
        video.get("play_addr_h264"),
        video.get("play_addr_265"),
    ]

    bit_rate = video.get("bit_rate")
    if isinstance(bit_rate, list):
        for rate in bit_rate:
            if isinstance(rate, dict):
                candidate_blocks.append(rate.get("play_addr"))

    urls: list[str] = []
    for block in candidate_blocks:
        resolved = _first_url_block(block)
        if resolved:
            urls.append(resolved)

    if not urls:
        _die("Unable to find play URL in video metadata.")

    for url in urls:
        if "/playwm/" in url:
            return url
    return urls[0]


def _to_no_watermark_url(url: str) -> str:
    return url.replace("/playwm/", "/play/")


def _build_share_page_url(aweme_id: str) -> str:
    return f"https://www.iesdouyin.com/share/video/{aweme_id}/"


def get_no_watermark_url(share_text: str, timeout: int = 25) -> dict[str, Any]:
    """从抖音分享文本/链接获取无水印直链"""
    urls = _extract_urls(share_text)
    if not urls:
        _die("No URL found in input text.")
    
    picked_url = None
    for url in urls:
        if _is_douyin_related(url):
            picked_url = url
            break
    if not picked_url:
        picked_url = urls[0]

    result: dict[str, Any] = {
        "input_text": share_text,
        "picked_url": picked_url,
    }

    # 解析短链接
    resolved_url = _http_get_effective_url(picked_url, timeout)
    result["resolved_url"] = resolved_url

    # 提取 aweme_id
    aweme_id = _extract_aweme_id(resolved_url) or _extract_aweme_id(picked_url) or _extract_aweme_id(share_text)
    if not aweme_id:
        _die("Unable to extract aweme_id from input/share URL.")
    result["aweme_id"] = aweme_id

    # 获取分享页
    share_page_url = _build_share_page_url(aweme_id)
    result["share_page_url"] = share_page_url

    html = _http_get_text(share_page_url, timeout)
    router_data = _extract_router_data(html)
    video_item = _find_video_item(router_data)

    item_aweme_id = video_item.get("aweme_id")
    if isinstance(item_aweme_id, str) and item_aweme_id.isdigit():
        result["aweme_id"] = item_aweme_id

    # 提取视频信息
    result["title"] = video_item.get("desc", "")
    result["author"] = video_item.get("author", {}).get("nickname", "")
    result["create_time"] = video_item.get("create_time", "")

    playwm_url = _extract_play_url_from_item(video_item)
    no_watermark_url = _to_no_watermark_url(playwm_url)

    result["playwm_url"] = playwm_url
    result["no_watermark_url"] = no_watermark_url
    result["final_direct_url"] = _http_get_effective_url(no_watermark_url, timeout)

    return result


# ============ 音频提取与转录 ============
def _assert_dependencies() -> None:
    if not shutil.which("ffmpeg"):
        _die("Missing ffmpeg in PATH. Install: brew install ffmpeg")
    try:
        import faster_whisper  # type: ignore # noqa: F401
    except Exception:
        _die("Missing dependency: faster-whisper. Install: pip install faster-whisper")


def _download_video(video_url: str, output_path: Path, logs_dir: Path) -> None:
    """下载视频到本地"""
    _log(f"Downloading video to {output_path}...")
    cmd = [
        "ffmpeg",
        "-y",
        "-i", video_url,
        "-c", "copy",
        str(output_path),
    ]
    _run(cmd, logs_dir / "download.log")
    if not output_path.exists() or output_path.stat().st_size == 0:
        _die("Downloaded video file is empty.")


def _extract_audio(video_path: Path, wav_path: Path, logs_dir: Path, max_seconds: float | None = None) -> None:
    """从视频提取音频"""
    _log(f"Extracting audio to {wav_path}...")
    cmd = ["ffmpeg", "-y", "-i", str(video_path)]
    if max_seconds and max_seconds > 0:
        cmd.extend(["-t", str(max_seconds)])
    cmd.extend(["-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav_path)])
    _run(cmd, logs_dir / "ffmpeg_audio.log")
    if not wav_path.exists() or wav_path.stat().st_size == 0:
        _die("Failed to extract audio.")


def _transcribe(
    wav_path: Path,
    model_name: str,
    language: str | None,
    device: str,
    compute_type: str,
) -> dict[str, Any]:
    """使用 faster-whisper 转录音频"""
    from faster_whisper import WhisperModel

    _log(f"Transcribing with model={model_name}, language={language or 'auto'}...")
    model = WhisperModel(model_name, device=device, compute_type=compute_type)
    segments, info = model.transcribe(
        str(wav_path),
        language=language if language else None,
        beam_size=1,
        vad_filter=True,
    )

    segment_rows: list[dict[str, Any]] = []
    full_lines: list[str] = []
    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue
        row = {
            "start": round(float(seg.start), 3),
            "end": round(float(seg.end), 3),
            "text": text,
        }
        segment_rows.append(row)
        full_lines.append(text)

    return {
        "model": model_name,
        "language": getattr(info, "language", None),
        "duration": getattr(info, "duration", None),
        "segments": segment_rows,
        "full_text": "\n".join(full_lines).strip(),
    }


def _fmt_ts(seconds: float) -> str:
    total = int(seconds)
    hh = total // 3600
    mm = (total % 3600) // 60
    ss = total % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def _write_outputs(
    run_dir: Path,
    video_info: dict[str, Any],
    transcript_data: dict[str, Any],
    max_seconds: float | None,
) -> Path:
    """写入输出文件"""
    json_path = run_dir / "transcript.json"
    txt_path = run_dir / "transcript.txt"
    md_path = run_dir / "transcript.md"

    # JSON
    output_data = {
        "video_info": video_info,
        "transcript": transcript_data,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
    }
    if max_seconds and max_seconds > 0:
        output_data["max_seconds"] = max_seconds
    json_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # TXT
    txt_path.write_text((transcript_data.get("full_text") or "") + "\n", encoding="utf-8")

    # Markdown
    lines: list[str] = []
    title = video_info.get("title", "抖音视频")
    author = video_info.get("author", "未知作者")
    
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"> 作者: {author}")
    lines.append("")
    lines.append("## 元数据")
    lines.append(f"- 视频ID: {video_info.get('aweme_id', 'N/A')}")
    lines.append(f"- 视频链接: {video_info.get('resolved_url', 'N/A')}")
    lines.append(f"- 生成时间: {dt.datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- 转录模型: {transcript_data.get('model')}")
    lines.append(f"- 检测语言: {transcript_data.get('language')}")
    if max_seconds and max_seconds > 0:
        lines.append(f"- 转写范围: 前 {max_seconds} 秒")
    lines.append("")
    lines.append("## 视频文案（逐段）")
    lines.append("")
    for seg in transcript_data.get("segments", []):
        start = _fmt_ts(float(seg["start"]))
        end = _fmt_ts(float(seg["end"]))
        text = str(seg["text"]).replace("\n", " ").strip()
        lines.append(f"[{start} - {end}] {text}")
    lines.append("")
    lines.append("## 完整文案")
    lines.append("")
    lines.append(str(transcript_data.get("full_text") or "").strip())
    lines.append("")
    
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


# ============ 主流程 ============
def extract_douyin_transcript(
    share_text: str,
    out_dir: Path,
    model: str = "small",
    language: str | None = "zh",
    device: str = "cpu",
    compute_type: str = "int8",
    max_seconds: float | None = None,
) -> Path:
    """
    完整的抖音视频文字稿提取流程
    
    Args:
        share_text: 抖音分享文本或链接
        out_dir: 输出目录
        model: faster-whisper 模型名称
        language: 语言提示 (zh/en/...)
        device: 计算设备 (cpu/cuda)
        compute_type: 计算类型 (int8/fp16)
        max_seconds: 只转录前 N 秒
    
    Returns:
        Markdown 文件路径
    """
    # 检查依赖
    _assert_dependencies()
    
    # 创建运行目录
    base = _slugify(share_text[:50])
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = out_dir / f"{base}_{stamp}"
    run_dir.mkdir(parents=True, exist_ok=True)
    logs_dir = run_dir / "logs"
    
    _log(f"Output directory: {run_dir}")
    
    # Step 1: 获取无水印直链
    _log("Step 1: Resolving Douyin video URL...")
    video_info = get_no_watermark_url(share_text)
    video_url = video_info["final_direct_url"]
    _log(f"Got video URL: {video_url[:80]}...")
    
    # 保存视频信息
    (run_dir / "video_info.json").write_text(
        json.dumps(video_info, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    
    # Step 2: 下载视频
    video_path = run_dir / "video.mp4"
    _download_video(video_url, video_path, logs_dir)
    _log(f"Video downloaded: {video_path.stat().st_size / 1024 / 1024:.1f} MB")
    
    # Step 3: 提取音频
    wav_path = run_dir / "audio.wav"
    _extract_audio(video_path, wav_path, logs_dir, max_seconds)
    _log(f"Audio extracted: {wav_path.stat().st_size / 1024:.1f} KB")
    
    # Step 4: 转录
    transcript_data = _transcribe(
        wav_path=wav_path,
        model_name=model,
        language=language,
        device=device,
        compute_type=compute_type,
    )
    _log(f"Transcription complete: {len(transcript_data['segments'])} segments")
    
    # Step 5: 写入输出
    md_path = _write_outputs(run_dir, video_info, transcript_data, max_seconds)
    _log(f"Output written to: {md_path}")
    
    return md_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract transcript from Douyin video.")
    parser.add_argument("share_text", help="Douyin share text or URL.")
    parser.add_argument("--out-dir", type=Path, default=Path.home() / ".openclaw/data/social-fetcher/downloads/douyin/transcripts", help="Output directory.")
    parser.add_argument("--language", default="zh", help="Language hint, e.g. zh/en.")
    parser.add_argument("--model", default="small", help="faster-whisper model (tiny/base/small/medium/large).")
    parser.add_argument("--device", default="cpu", help="Device (cpu/cuda).")
    parser.add_argument("--compute-type", default="int8", help="Compute type (int8/fp16).")
    parser.add_argument("--max-seconds", type=float, default=None, help="Only transcribe first N seconds.")
    args = parser.parse_args()

    try:
        md_path = extract_douyin_transcript(
            share_text=args.share_text,
            out_dir=args.out_dir,
            model=args.model,
            language=args.language,
            device=args.device,
            compute_type=args.compute_type,
            max_seconds=args.max_seconds,
        )
        print(str(md_path))
    except Exception as e:
        _die(str(e))


if __name__ == "__main__":
    main()
