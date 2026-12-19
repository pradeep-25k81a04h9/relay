from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
import server

client = TestClient(server.app)
request = {'question': 'Why did checkout fail?', 'context': 'Test data'}
with patch.object(server, 'chat_key', ''):
    assert client.post('/chat', json=request).status_code == 503
with patch.object(server, 'chat_key', 'xai-test-only'), patch.object(server.httpx, 'post') as post:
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
    assert post.call_args.args[0] == 'https://api.grok.com/v1/responses'
    assert opts['headers']['Authorization'] == 'Bearer xai-test-only'
    assert opts['json']['store'] is False and 'Test data' in opts['json']['input'][-1]['content']
    for code in [401, 403, 429, 500]:
        post.return_value = httpx.Response(code, request=mock, text='secret upstream information')
        result = client.post('/chat', json=request)
        assert result.status_code == 502 and 'secret upstream' not in result.text
print('Chat checks passed')

with patch.object(server, 'chat_key', 'gsk_test_only'), patch.object(server.httpx, 'post') as post:
    config = client.get('/config')
    assert config.json()['provider'] == 'Groq' and 'gsk_test_only' not in config.text
    mock = httpx.Request('POST', server.groq_endpoint)
    post.return_value = httpx.Response(200, request=mock, json={'choices': [
        {'message': {'content': 'Review capacity.', 'reasoning': 'excluded'}}]})
    assert client.post('/chat', json=request).json() == {'answer': 'Review capacity.'}
    assert post.call_args.args[0] == 'https://api.groq.com/openai/v1/chat/completions'
    assert post.call_args.kwargs['headers']['Authorization'] == 'Bearer gsk_test_only'
    assert 'messages' in post.call_args.kwargs['json']
    post.return_value = httpx.Response(401, request=mock)
    assert client.post('/chat', json=request).status_code == 502
    assert post.call_count == 2

with patch.object(server, 'chat_key', 'hsk_dummy'), patch.object(server.httpx, 'post') as post:
    assert client.post('/chat', json=request).status_code == 503
    post.assert_not_called()
print('Groq routing and wrong-provider checks passed')
