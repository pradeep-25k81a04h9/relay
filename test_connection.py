from unittest.mock import patch
import httpx
import launch

real = httpx.Client
for codes in ([200], [404, 200, 200], [401], [403,403], [405,200], [405,405], [429]):
    events = []
    def respond(req):
        assert req.url.host == 'api.hindsight.ai'
        base = '/v1/default/banks/relay-demo'
        if req.method == 'GET':
            assert req.url.path == base + ('/stats' if events and codes[len(events)-1] in (403,405) else '/config')
        else:
            assert req.method == 'PUT' and req.url.path == base
        assert req.headers['Authorization'] == 'Bearer dummy'
        events.append(req.method)
        return httpx.Response(codes[len(events)-1], json={'bank_id':'relay-demo'})
    with patch.object(launch.httpx,'Client',lambda **kw:real(transport=httpx.MockTransport(respond), **kw)):
        assert bool(launch.check('dummy')) == (codes[-1] != 200)
        assert events == (['GET','PUT','GET'] if len(codes)==3 else ['GET']*len(codes))
print('Connection checks passed')
