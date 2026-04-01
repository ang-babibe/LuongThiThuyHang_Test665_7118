from flask import Flask, jsonify, render_template_string, request

from Transposition import TranspositionCipher
from ecc import ECCCipher


app = Flask(__name__)
transposition_cipher = TranspositionCipher()
ecc_cipher = ECCCipher()

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Lab 06 Cipher UI</title>
    <style>
        :root {
            --bg1: #f8f1e7;
            --bg2: #e8f2ef;
            --panel: rgba(255, 252, 246, 0.95);
            --ink: #1f2937;
            --muted: #5b6472;
            --border: #d7cab7;
            --teal: #0f766e;
            --amber: #d97706;
            --slate: #334155;
            --error: #b91c1c;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: "Segoe UI", Tahoma, sans-serif;
            color: var(--ink);
            background: radial-gradient(circle at top left, #fff8ef, transparent 32%), linear-gradient(135deg, var(--bg1), var(--bg2));
            min-height: 100vh;
            padding: 24px;
        }
        .shell {
            width: min(1100px, 100%);
            margin: 0 auto;
        }
        .hero {
            margin-bottom: 20px;
        }
        .hero h1 {
            margin: 0 0 8px;
            font-size: clamp(30px, 5vw, 42px);
        }
        .hero p {
            margin: 0;
            color: var(--muted);
            max-width: 760px;
        }
        .layout {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
        }
        .card {
            background: var(--panel);
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 24px;
            box-shadow: 0 16px 50px rgba(15, 23, 42, 0.08);
        }
        .card h2 {
            margin-top: 0;
            margin-bottom: 8px;
        }
        .card p {
            margin-top: 0;
            color: var(--muted);
        }
        label {
            display: block;
            margin: 14px 0 8px;
            font-weight: 600;
        }
        textarea, input, button {
            width: 100%;
            border-radius: 14px;
            border: 1px solid var(--border);
            padding: 12px 14px;
            font-size: 15px;
            font-family: inherit;
        }
        textarea {
            min-height: 110px;
            resize: vertical;
        }
        input[readonly] {
            background: #f8fafc;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 14px;
        }
        .actions {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin-top: 18px;
        }
        .actions.single {
            grid-template-columns: 1fr;
        }
        button {
            color: white;
            border: none;
            cursor: pointer;
            font-weight: 700;
        }
        .teal { background: var(--teal); }
        .amber { background: var(--amber); }
        .slate { background: var(--slate); }
        .output {
            margin-top: 16px;
            border: 1px dashed var(--border);
            border-radius: 14px;
            min-height: 84px;
            padding: 14px;
            background: #f8fafc;
            white-space: pre-wrap;
            word-break: break-word;
        }
        .error { color: var(--error); }
        @media (max-width: 860px) {
            .layout, .grid, .actions { grid-template-columns: 1fr; }
            body { padding: 16px; }
        }
    </style>
</head>
<body>
    <div class="shell">
        <div class="hero">
            <h1>Lab 06 Cipher Console</h1>
            <p>Giao dien nay ho tro Transposition va ECC. Ban co the test tren trinh duyet hoac goi API bang Postman.</p>
        </div>

        <div class="layout">
            <section class="card">
                <h2>Transposition</h2>
                <p>Ma hoa va giai ma theo kieu chuyen vi.</p>

                <label for="trans-text">Noi dung</label>
                <textarea id="trans-text" placeholder="Nhap plain text hoac cipher text..."></textarea>

                <label for="trans-key">Key</label>
                <input id="trans-key" type="number" min="1" value="4">

                <div class="actions">
                    <button class="teal" onclick="submitTransposition('encrypt')">Ma hoa</button>
                    <button class="amber" onclick="submitTransposition('decrypt')">Giai ma</button>
                </div>

                <div id="trans-result" class="output">Chua co ket qua.</div>
            </section>

            <section class="card">
                <h2>ECC</h2>
                <p>Tao key, ky thong diep va xac minh chu ky so.</p>

                <label for="ecc-message">Thong diep</label>
                <textarea id="ecc-message" placeholder="Nhap thong diep can ky hoac xac minh..."></textarea>

                <label for="ecc-signature">Chu ky (hex)</label>
                <textarea id="ecc-signature" placeholder="Chu ky hex se hien thi tai day, hoac ban co the dan vao de verify..."></textarea>

                <div class="actions">
                    <button class="slate" onclick="generateECCKeys()">Tao ECC Keys</button>
                    <button class="teal" onclick="signECCMessage()">Ky thong diep</button>
                </div>

                <div class="actions single">
                    <button class="amber" onclick="verifyECCSignature()">Xac minh chu ky</button>
                </div>

                <div id="ecc-result" class="output">Chua co ket qua.</div>
            </section>
        </div>
    </div>

    <script>
        async function postJson(url, payload) {
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            if (!response.ok) {
                throw new Error(data.error || 'Request failed.');
            }
            return data;
        }

        async function submitTransposition(action) {
            const text = document.getElementById('trans-text').value;
            const key = document.getElementById('trans-key').value;
            const result = document.getElementById('trans-result');
            result.classList.remove('error');
            result.textContent = 'Dang xu ly...';

            try {
                const payload = action === 'encrypt'
                    ? { plain_text: text, key: key }
                    : { cipher_text: text, key: key };
                const data = await postJson(`/api/transposition/${action}`, payload);
                result.textContent = action === 'encrypt' ? data.encrypted_text : data.decrypted_text;
            } catch (error) {
                result.classList.add('error');
                result.textContent = error.message;
            }
        }

        async function generateECCKeys() {
            const result = document.getElementById('ecc-result');
            result.classList.remove('error');
            result.textContent = 'Dang tao key...';

            try {
                const response = await fetch('/api/ecc/generate_keys', { method: 'GET' });
                const data = await response.json();
                if (!response.ok) {
                    throw new Error(data.error || 'Request failed.');
                }
                result.textContent = data.message;
            } catch (error) {
                result.classList.add('error');
                result.textContent = error.message;
            }
        }

        async function signECCMessage() {
            const message = document.getElementById('ecc-message').value;
            const signature = document.getElementById('ecc-signature');
            const result = document.getElementById('ecc-result');
            result.classList.remove('error');
            result.textContent = 'Dang ky thong diep...';

            try {
                const data = await postJson('/api/ecc/sign', { message });
                signature.value = data.signature;
                result.textContent = 'Da ky thong diep thanh cong.';
            } catch (error) {
                result.classList.add('error');
                result.textContent = error.message;
            }
        }

        async function verifyECCSignature() {
            const message = document.getElementById('ecc-message').value;
            const signature = document.getElementById('ecc-signature').value;
            const result = document.getElementById('ecc-result');
            result.classList.remove('error');
            result.textContent = 'Dang xac minh...';

            try {
                const data = await postJson('/api/ecc/verify', { message, signature });
                result.textContent = data.is_verified ? 'Chu ky hop le.' : 'Chu ky khong hop le.';
            } catch (error) {
                result.classList.add('error');
                result.textContent = error.message;
            }
        }
    </script>
</body>
</html>
"""


def get_request_data():
    return request.get_json(silent=True) or request.form or {}


def parse_text_with_key(*, text_field):
    data = get_request_data()
    text = data.get(text_field, "")
    key_raw = data.get("key", "")

    if not text:
        raise ValueError(f"{text_field} is required.")

    try:
        key = int(key_raw)
    except (TypeError, ValueError):
        raise ValueError("Key must be an integer.")

    if key <= 0:
        raise ValueError("Key must be greater than 0.")

    return text, key


def parse_message():
    data = get_request_data()
    message = data.get("message", "")
    if not message:
        raise ValueError("message is required.")
    return message


@app.route("/")
def home():
    return render_template_string(HTML_PAGE)


@app.route('/api/transposition/encrypt', methods=['POST'])
def transposition_encrypt():
    try:
        plain_text, key = parse_text_with_key(text_field="plain_text")
        encrypted_text = transposition_cipher.encrypt(plain_text, key)
        return jsonify({'encrypted_text': encrypted_text})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


@app.route('/api/transposition/decrypt', methods=['POST'])
def transposition_decrypt():
    try:
        cipher_text, key = parse_text_with_key(text_field="cipher_text")
        decrypted_text = transposition_cipher.decrypt(cipher_text, key)
        return jsonify({'decrypted_text': decrypted_text})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


@app.route('/api/ecc/generate_keys', methods=['GET'])
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify({'message': 'ECC keys generated successfully.'})


@app.route('/api/ecc/sign', methods=['POST'])
def ecc_sign_message():
    try:
        message = parse_message()
        keys = ecc_cipher.load_keys()
        signature = ecc_cipher.sign(message, keys['private_key']).hex()
        return jsonify({'signature': signature})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


@app.route('/api/ecc/verify', methods=['POST'])
def ecc_verify_signature():
    try:
        data = get_request_data()
        message = data.get('message', '')
        signature_hex = data.get('signature', '')

        if not message:
            raise ValueError('message is required.')
        if not signature_hex:
            raise ValueError('signature is required.')

        try:
            signature = bytes.fromhex(signature_hex)
        except ValueError:
            raise ValueError('signature must be a valid hex string.')

        keys = ecc_cipher.load_keys()
        is_verified = ecc_cipher.verify(message, signature, keys['public_key'])
        return jsonify({'is_verified': is_verified})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
