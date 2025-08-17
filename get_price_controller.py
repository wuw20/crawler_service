from fastapi import FastAPI
from pydantic import BaseModel

from gmgn3 import parse_gmgn, Result

app = FastAPI()


@app.get("/coin/price/{coin_address}")
def hello(coin_address: str) -> Result:
    print("请求代币的地址为coin_address:{}", coin_address)
    result: Result = parse_gmgn(coin_address)
    print("返回请求代币的结果为result:{}", result.json)
    return result
