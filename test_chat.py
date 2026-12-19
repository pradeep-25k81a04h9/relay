from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
import server

client = TestClient(server.app)
request = {'question': 'Why did checkout fail?', 'context': 'Test data'}
with patch.object(server, 'grok_key', ''):
    assert client.post('/chat', json=request).status_code == 503
with patch.object(server, 'grok_key', 'xai-test-only'), patch.object(server.httpx, 'post') as post:
    assert 'xai-test-only' not in client.get('/config').text
    assert client.get('/config').json()['chat']
    assert client.post('/chat', json=request, headers={'Origin': 'https://example.org'}).status_code == 403
    assert client.post('/chat', json={'question':'x'*2001}).status_code == 422
    post.assert_not_called()
    mock = httpx.Request('POST', server.grok_endpoint)
    post.return_value = httpx.Response(200, request=mock, json={'output': [
        {'type':'reasoning'}, {'type':'message','content':[{'type':'output_text','text':'Check the pool.'}]}]})
    result = client.post('/chat', json=request)
    assert result.json() == {'answer':'Check the pool.'}
    opts = post.call_args.kwargs
    assert opts['headers']['Authorization'] == 'Bearer xai-test-only'
    assert opts['json']['store'] is False and 'Test data' in opts['json']['input'][-1]['content']
    for code in [401, 403, 429, 500]:
        post.return_value = httpx.Response(code, request=mock, text='secret upstream information')
        result = client.post('/chat', json=request)
        assert result.status_code == 502 and 'secret upstream' not in result.text
print('Chat checks passed')
