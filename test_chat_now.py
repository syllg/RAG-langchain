import requests

# Test chat with different user_id
payload = {
    "user_id": "ui_user",
    "workspace_id": "ui_workspace",
    "query": "Apa produk Selfie Time?",
    "document_ids": None,
    "session_id": None,
}

r = requests.post('http://localhost:8000/chat', json=payload)
print('Status:', r.status_code)
if r.status_code == 200:
    d = r.json()
    print('Answer:', d.get('answer'))
    print('Sources:', len(d.get('sources', [])))
    for s in d.get('sources', [])[:3]:
        print(f"  - {s.get('filename')} chunk#{s.get('chunk_index')} score={s.get('score', 0):.3f}")
else:
    print('Error:', r.text)
