from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

app = FastAPI(title="Fake Stream API")

@app.get("/streams/chat")
def get_chat(vod_url: str = Query(...), fail: str = Query(None)):
    """
    Fake-сервер для тестирования StreamApiAdapter.
    Параметры:
    - vod_url: ссылка на VOD
    - fail: тип сбоя (timeout, 500, 404, invalid_json, invalid_payload)
    """
    if fail == "500":
        return JSONResponse(status_code=500, content={"error": "server error"})
    if fail == "404":
        return JSONResponse(status_code=404, content={"error": "not found"})
    if fail == "invalid_json":
        return JSONResponse(status_code=200, content="not a json", media_type="text/plain")
    if fail == "invalid_payload":
        return JSONResponse(status_code=200, content={"duration": 10})  # нет messages
    if fail == "timeout":
        import time
        time.sleep(10)  # дольше таймаута адаптера (5 сек)
        return JSONResponse(status_code=200, content={"messages": [], "duration": 10})

    # Успешный ответ
    return {
        "messages": [
            {"time": 1, "message": "hi"},
            {"time": 2, "message": "ахаха"},
            {"time": 10, "message": "лол"}
        ],
        "duration": 60
    }