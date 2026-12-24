from fastapi import FastAPI, Request, Response
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware
from server import dispatch, LIMIT

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['localhost','127.0.0.1'])


@app.get("/")
@app.get("/api/checkins")
@app.post("/api/checkins")
@app.post("/api/import")
@app.post("/api/demo")
async def route(request: Request):
    if request.method == 'POST':
        origin = 'http://' + request.headers['host']
        if request.headers.get('x-pulse') != '1' or request.headers.get('origin', origin) != origin:
            return Response(status_code=403)
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body)>LIMIT:
            return Response(status_code=413)
    status, mime, data = await run_in_threadpool(dispatch, request.method, request.url.path, bytes(body))
    return Response(data, status, media_type=mime, headers={'Cache-Control':'no-store','X-Frame-Options':'DENY'})
