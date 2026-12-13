#!/usr/bin/env python3
"""Vision probe for OpenCode Go models — run INSIDE the openbot container:
    docker exec openbot-real-openbot-1 python3 - < vision_probe.py glm-5.4 minimax-m4
Sends a colored base64 PNG to each model and prints whether it actually
answers (real vision) vs 200-with-empty (catalog lie). Requires the
x-opencode-session header (any UUID) or the gateway 400s MissingSessionID.
Judge by the ANSWER: HTTP 200 with empty content = NO vision.
Pad the image (some models reject thumbnails with 'Image too small').
"""
import json, base64, urllib.request, uuid, struct, zlib, sys

def make_png(rgb):
    def chunk(t, d):
        c = t + d
        return struct.pack('>I', len(d)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    w = h = 64  # pad above 'Image too small' rejections (longcat-2.5 class)
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

def main():
    models = sys.argv[1:] or ['minimax-m4']
    b64 = base64.b64encode(make_png((255, 128, 0))).decode()  # orange square
    key = json.load(open('/data/.local/share/opencode/auth.json'))['opencode']['key']
    for mid in models:
        body = json.dumps({'model': mid, 'max_tokens': 60, 'messages': [{'role': 'user', 'content': [
            {'type': 'text', 'text': 'What color is this image? Answer in one word (Thai).'},
            {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{b64}'}}]}]}).encode()
        req = urllib.request.Request('https://opencode.ai/zen/go/v1/chat/completions', data=body, method='POST', headers={
            'Authorization': f'Bearer {key}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0',
            'x-opencode-session': str(uuid.uuid4())})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=60))
            ans = r['choices'][0]['message'].get('content')
            verdict = 'VISION OK' if ans and ans.strip() else '200-EMPTY = NO VISION'
            print(f'{mid:24} -> {verdict}: {json.dumps(ans, ensure_ascii=False)[:60]}')
        except Exception as e:
            print(f'{mid:24} -> FAIL {e}')

main()
