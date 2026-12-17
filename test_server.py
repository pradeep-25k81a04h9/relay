from unittest.mock import patch
import httpx
import server
from fastapi.testclient import TestClient

client = TestClient(server.app)
assert client.get("/").status_code == 200
x = dict.fromkeys(server.fields, "match")
x["status"] = "Open"
fix = "Add workers"
previous = dict(x, attempts=[dict(fix=fix, ok=True)])
payload = dict(incident=x, history=[previous], approved=True, fix=fix)
assert client.post("/execute", json=payload).status_code == 200
for override in [dict(approved=False),dict(fix="arbitrary"),dict(history=[]),
                 dict(history=[dict(previous,version="older")]),
                 dict(history=[previous,dict(previous, attempts=[dict(fix=fix,ok=False)])])]:
    assert client.post("/execute", json=payload | override).status_code in (403,409)

requests=[]
def mock(request):
    requests.append(request.url.path)
    return httpx.Response(200,json={"results":[{"text":"sample"}],"text":"review"})

transport = httpx.MockTransport(mock)
real = httpx.Client
with patch.object(server,"url","https://example.invalid"), patch.object(server.httpx,"Client",lambda **kw:real(transport=transport,**kw)):
    for op, expected in [('retain',{'count':2}),('recall',{'facts':['sample']}),('reflect',{'answer':'review'})]:
        result = client.post('/memory/'+op,json=dict(incident=dict(x,id=2),history=[dict(previous,id=1)]))
        assert result.json()==expected, result.text
    assert [p.split('/')[-1] for p in requests]==['memories','recall','reflect']
    assert len(requests)==3
print("Server checks passed")
