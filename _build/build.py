# 신우 업무 링크 - 암호화 빌드 스크립트 (저장소에는 올리지 않음)
# 사용: python3 build.py <비밀번호> <출력폴더>
import sys, os, json, base64, secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 310000
pw, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: open(os.path.join(here, n), encoding='utf-8').read()

salt = secrets.token_bytes(16)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode('utf-8'))
g = AESGCM(key)
b64 = lambda b: base64.b64encode(b).decode()

def enc(data: bytes):
    iv = secrets.token_bytes(12)
    return iv, g.encrypt(iv, data, None)

links = json.loads(rd('links.json'))
iv, ct = enc(json.dumps(links, ensure_ascii=False).encode('utf-8'))
payload = {'v': 1, 'iter': ITER, 'salt': b64(salt), 'iv': b64(iv), 'ct': b64(ct)}

os.makedirs(os.path.join(out, 'files'), exist_ok=True)
zsrc = os.path.join(here, '__no_zip__')
if os.path.exists(zsrc):
    ziv, zct = enc(open(zsrc, 'rb').read())
    open(os.path.join(out, 'files', 'kakao.bin'), 'wb').write(ziv + zct)

html = rd('template.html').replace('/*__CSS__*/', rd('style.css')).replace('<!--__BODY__-->', rd('body.html'))
html = html.replace('__PAYLOAD__', json.dumps(payload))
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
print('ok', len(html))
