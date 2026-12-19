"""Quick test of the chat endpoint."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
response = client.post('/api/chat', json={
    'message': 'Hello',
    'employee_id': 'E012',
    'history': [],
    'image': None,
    'image_mime': None
})

print(f"Status: {response.status_code}")
print(f"Has reply: {'reply' in response.json()}")
print(f"Has usage: {'usage' in response.json()}")
print(f"Token count: {response.json().get('usage', {}).get('total_tokens', 0)}")
