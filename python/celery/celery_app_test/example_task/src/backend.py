from fastapi import FastAPI
from .tasks import add


app = FastAPI()

@app.get("/")
async def hello():
    return {"results": "hello"}


@app.post("/add")
async def add(x,y):
    print("sending numbers to add")
    res = add.delay(x,y)
    print(f"results after sending {res}")
    res.get()
    return {'results': res}


