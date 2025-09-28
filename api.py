from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse
import logging

from unshortener import read_api_config, make_sql_data

logging.basicConfig(
    format='%(asctime)s %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

config = read_api_config("/config.json")
DATA = make_sql_data(config.conn_config.sqlconn)

cProxyIpHeader = "x-forwarded-for"

app = FastAPI()

@app.get("/{short_path}")
def resolve_short_path(short_path: str, request: Request):
    link = DATA.get_link_by_short_path(short_path)
    if link is None:
        return JSONResponse(status_code=404, content="NOT_FOUND")
    
    host = request.headers[cProxyIpHeader] if cProxyIpHeader in request.headers else request.client.host

    logging.log(logging.INFO, f"Forwarding request for link '{link.name}' for {host}")

    DATA.add_hit(link, host)
    return RedirectResponse(link.url, 302)

