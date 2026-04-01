from flask import Flask, jsonify, render_template_string, request

from Transposition import TranspositionCipher


app = Flask(__name__)
transposition_cipher = TranspositionCipher()

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Transposition Cipher UI</title>
    <style>
        :root {
            --bg: #f4efe6;
            --panel: #fffaf2;
            --ink: #1f2937;
            --accent: #0f766e;
            --accent-2: #d97706;
            --border: #d6c7b2;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: "Segoe UI", Tahoma, sans-serif;
            background: linear-gradient(135deg, #efe7da 0%, #f8f5ef 45%, #e8f3f1 100%);
            color: var(--ink);
            min-height: 100vh;
            display: grid;
            place-items: center;
            padding: 24px;
        }
        .card {
            width: min(720px, 100%);
            background: rgba(255, 250, 242, 0.96);
            border: 1px solid var(--border);
            border-radius: 20px;
            box-shadow: 0 18px 60px rgba(31, 41, 55, 0.12);
            padding: 28px;
        }
        h1 {
            margin-top: 0;
            margin-bottom: 8px;
            font-size: 32px;
        }
        p {
            margin-top: 0;
            color: #4b5563;
        }
        label {
            display: block;
            margin: 16px 0 8px;
            font-weight: 600;
        }
        textarea, input, select, button {
            width: 100%;
            border-radius: 12px;
            border: 1px solid var(--border);
            padding: 12px 14px;
            font-size: 16px;
        }
        textarea {
            min-height: 140px;
            resize: vertical;
        }
        .grid {
            display: grid;
            grid-template-columns: 1fr 160px;
            gap: 16px;
        }
        .actions {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
            margin-top: 20px;
        }
        button {
            cursor: pointer;
            font-weight: 700;
            color: white;
            border: none;
        }
        .encrypt { background: var(--accent); }
        .decrypt { background: var(--accent-2); }
        .output {
            margin-top: 20px;
            background: #f8fafc;
            border: 1px dashed var(--border);
            border-radius: 12px;
            padding: 16px;
            white-space: pre-wrap;
            min-height: 80px;
        }
        .error { color: #b91c1c; }
        @media (max-width: 640px) {
            .grid, .actions { grid-template-columns: 1fr; }
            .card { padding: 20px; }
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>Transposition Cipher</h1>
        <p>Nhap noi dung va khoa, sau do chon ma hoa hoac giai ma.</p>

        <label for="text">Noi dung</label>
        <textarea id="text" placeholder="Nhap plain text hoac cipher text..."></textarea>

        <div class="grid">
            <div>
                <label for="mode">Che do</label>
                <select id="mode">
                    <option value="encrypt">Ma hoa</option>
                    <option value="decrypt">Giai ma</option>
                </select>
            </div>
            <div>
                <label for="key">Key</label>
                <input id="key" type="number" min="1" value="4">
            </div>
        </div>

        <div class="actions">
            <button class="encrypt" onclick="submitCipher('encrypt')">Ma hoa</button>
            <button class="decrypt" onclick="submitCipher('decrypt')">Giai ma</button>
        </div>

        <label for="result">Ket qua</label>
        <div id="result" class="output">Chua co du lieu.</div>
    </div>

    <script>
        async function submitCipher(action) {
            const text = document.getElementById('text').value;
            const key = document.getElementById('key').value;
            const result = document.getElementById('result');

            result.classList.remove('error');
            result.textContent = 'Dang xu ly...';

            const payload = action === 'encrypt'
                ? { plain_text: text, key: key }
                : { cipher_text: text, key: key };

            try {
                const response = await fetch(`/api/transposition/${action}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });

                const data = await response.json();
                if (!response.ok) {
                    throw new Error(data.error || 'Request failed.');
                }

                result.textContent = action === 'encrypt'
                    ? data.encrypted_text
                    : data.decrypted_text;
            } catch (error) {
                result.classList.add('error');
                result.textContent = error.message;
            }
        }
    </script>
</body>
</html>
"""


def parse_request_data(*, text_field):
    data = request.get_json(silent=True) or request.form or {}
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


@app.route("/")
def home():
    return render_template_string(HTML_PAGE)


@app.route('/api/transposition/encrypt', methods=['POST'])
def transposition_encrypt():
    try:
        plain_text, key = parse_request_data(text_field="plain_text")
        encrypted_text = transposition_cipher.encrypt(plain_text, key)
        return jsonify({'encrypted_text': encrypted_text})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


@app.route('/api/transposition/decrypt', methods=['POST'])
def transposition_decrypt():
    try:
        cipher_text, key = parse_request_data(text_field="cipher_text")
        decrypted_text = transposition_cipher.decrypt(cipher_text, key)
        return jsonify({'decrypted_text': decrypted_text})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
