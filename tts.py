# Vercel Python Serverless Function — تبدیل متن فارسی به گفتار (صدای ایرانی fa-IR) روی سرور
# از Microsoft Edge TTS (بدون کلید و ثبت‌نام) با کتابخانهٔ edge-tts>=7.3.1 که توکن جدید مایکروسافت را پشتیبانی می‌کند.
# تغییر صدا (اختیاری) با Environment Variable:  EDGE_TTS_VOICE = fa-IR-FaridNeural  (مردانه)
import asyncio
import os
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

import edge_tts

VOICE = os.environ.get("EDGE_TTS_VOICE", "fa-IR-DilaraNeural")


async def synth(text):
    out = bytearray()
    comm = edge_tts.Communicate(text, VOICE)
    async for chunk in comm.stream():
        if chunk.get("type") == "audio":
            out += chunk["data"]
    return bytes(out)


class handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/plain; charset=utf-8", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        text = " ".join((qs.get("q", [""])[0]).split())[:300]
        debug = qs.get("debug", [""])[0] == "1"
        if not text:
            return self._send(400, b"missing q")
        try:
            audio = asyncio.run(asyncio.wait_for(synth(text), timeout=12))
            if len(audio) < 500:
                raise RuntimeError("empty audio")
        except Exception as e:  # noqa: BLE001
            msg = ("tts failed: %s: %s" % (type(e).__name__, e)).encode("utf-8", "replace")
            return self._send(502, msg if debug else b"tts failed")
        self._send(
            200,
            audio,
            "audio/mpeg",
            {
                "Cache-Control": "public, max-age=604800, s-maxage=2592000, stale-while-revalidate=86400",
                "X-TTS-Provider": "edge:" + VOICE,
            },
        )
