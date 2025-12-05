from fastapi import FastAPI, Request, Query
from fastapi.responses import JSONResponse
from datetime import datetime
import pymysql
import json
import uvicorn

# ----------------------------------------------------------------------
# IMPORT PLATFORM HANDLERS
# ----------------------------------------------------------------------
from Crex_current_match import crex_live_matches
from Crex_live_match import crex_current_matches
from Crex_upComing_match import crex_upcoming_matches

from match_by_id import live_match
from updated_code_with_threading import current_matches
from upcoming_matches import get_upcoming_matches

from Cricbuzz_live_match import cric_current_matches
from Cricbuzz_upComming_match import cric_upcoming_matches
from Cricbuzz_current_match import cric_live_matches


# ----------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------
VALID_API_KEYS = ["A15031998F", "A15031998FTT"]
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "actowiz",
    "database": "livescore_api",
}


# ----------------------------------------------------------------------
# DATABASE LOGGER
# ----------------------------------------------------------------------
def log_request(
    *,
    endpoint: str,
    request_url: str,
    status_code: int,
    request_time: datetime,
    elapsed: float,
    params: dict,
    payload: dict,
    data: dict,
    response_path: str,
    error_message: str = None,
):
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            sql = """
                INSERT INTO logs
                (endpoint, request_url, status_code, request_time, elapsed, params, payload, data, response_path, error_message)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                sql,
                (
                    endpoint,
                    request_url,
                    status_code,
                    request_time,
                    elapsed,
                    json.dumps(params),
                    json.dumps(payload),
                    json.dumps(data),
                    response_path,
                    error_message,
                ),
            )
        conn.commit()
    except Exception as e:
        print("Log insert error:", e)


# ----------------------------------------------------------------------
# ENDPOINT HANDLERS MAP
# ----------------------------------------------------------------------
ENDPOINT_HANDLERS = {
    "cricheroes": {
        "current_matches": lambda city, url, id: current_matches(city),
        "upcoming_matches": lambda city, url, id: get_upcoming_matches(city),
        "live_matches": lambda city, url, id: live_match(url,id),
    },
    "cricbuzz": {
        "current_matches": lambda city, url, id: cric_current_matches(),
        "upcoming_matches": lambda city, url, id: cric_upcoming_matches(),
        "live_matches": lambda city, url, id: cric_live_matches(url,id),
    },
    "crex": {
        "current_matches": lambda city, url, id: crex_current_matches(),
        "upcoming_matches": lambda city, url, id: crex_upcoming_matches(),
        "live_matches": lambda city, url, id: crex_live_matches(url,id),
    },
}


# ----------------------------------------------------------------------
# MANDATORY FIELDS MAP
# ----------------------------------------------------------------------
MANDATORY_FIELDS = {
    "cricheroes": {
        "live_matches": ["apikey", "platform", "url", "id"],
        "default": ["apikey", "city", "platform"],
    },
    "cricbuzz": {
        "live_matches": ["apikey", "platform", "url", "id"],
        "default": ["apikey", "platform"],
    },
    "crex": {
        "live_matches": ["apikey", "platform", "url", "id"],
        "default": ["apikey", "platform"],
    },
}


# ----------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------
def make_request_info(request_url: str, request_time: datetime, status_code: int, elapsed: float, apikey, url, id, city, platform):
    return {
        "endpoint": request_url,
        "time": request_time.isoformat(),
        "params": {"apikey": apikey, "url": url, "id": id, "city": city, "platform": platform},
        "elapsed": elapsed,
    }



def make_error_response(request_url, request_time, status_code, elapsed, apikey, url, city, platform, message):
    return JSONResponse(
        status_code=status_code,
        content={
            "status": status_code,
            "message": message,
            "request_info": make_request_info(request_url, request_time, status_code, elapsed, apikey, url, city, platform),
            "data": {},
        },
    )


def validate_request(platform, endpoint_name, request_time, **kwargs):
    required_fields = (
        MANDATORY_FIELDS.get(platform, {})
        .get(endpoint_name, MANDATORY_FIELDS.get(platform, {}).get("default"))
    )

    if not required_fields:
        return f"Invalid platform: {platform}"

    missing = [field for field in required_fields if not kwargs.get(field)]
    if missing:
        return f"Missing mandatory fields: {', '.join(missing)}"

    return None


def log_and_response(
    *,
    request_url,
    request_time,
    elapsed,
    endpoint_name,
    apikey,
    url,
    id,
    city,
    platform,
    status_code,
    response_message,
    data,
    error_message=None,
):
    log_request(
        endpoint=endpoint_name,
        request_url=request_url,
        status_code=status_code,
        request_time=request_time,
        elapsed=elapsed,
        params={"apikey": apikey, "url": url, "id":id, "city": city, "platform": platform},
        payload={},
        data=data,
        response_path="",
        error_message=error_message,
    )
    return JSONResponse(
        status_code=status_code,
        content={
            "status": status_code,
            "message": response_message,
            "request_info": make_request_info(request_url, request_time, status_code, elapsed, apikey, url, id, city, platform),
            "data": data,
        },
    )


# ----------------------------------------------------------------------
# SHARED HANDLER
# ----------------------------------------------------------------------
def handle_match_request(request: Request, url: str, id: str, city: str, platform: str, apikey: str, endpoint_name: str):
    request_time = datetime.utcnow()
    request_url = str(request.url)

    # API key validation
    if apikey not in VALID_API_KEYS:
        elapsed = (datetime.utcnow() - request_time).total_seconds()
        return log_and_response(
            request_url=request_url,
            request_time=request_time,
            elapsed=elapsed,
            endpoint_name=endpoint_name,
            apikey=apikey,
            url=url,
            id=id,
            city=city,
            platform=platform,
            status_code=401,
            response_message="invalid apiKey",
            data={},
            error_message="invalid apiKey",
        )

    # Input validation
    validation_error = validate_request(platform, endpoint_name, request_time, apikey=apikey, platform=platform, url=url, id=id, city=city)
    if validation_error:
        elapsed = (datetime.utcnow() - request_time).total_seconds()
        return log_and_response(
            request_url=request_url,
            request_time=request_time,
            elapsed=elapsed,
            endpoint_name=endpoint_name,
            apikey=apikey,
            url=url,
            id=id,
            city=city,
            platform=platform,
            status_code=400,
            response_message=validation_error,
            data={},
            error_message=validation_error,
        )

    try:
        handler = ENDPOINT_HANDLERS.get(platform, {}).get(endpoint_name)
        resp_json = handler(city, url, id) if handler else {"error": "invalid endpoint"}

        elapsed = (datetime.utcnow() - request_time).total_seconds()

        if "error" in resp_json:
            return log_and_response(
                request_url=request_url,
                request_time=request_time,
                elapsed=elapsed,
                endpoint_name=endpoint_name,
                apikey=apikey,
                url=url,
                id=id,
                city=city,
                platform=platform,
                status_code=503,
                response_message="Something went wrong. Please try again later",
                data={},
                error_message=resp_json.get("error"),
            )

        if "message" in resp_json:
            return log_and_response(
                request_url=request_url,
                request_time=request_time,
                elapsed=elapsed,
                endpoint_name=endpoint_name,
                apikey=apikey,
                url=url,
                id=id,
                city=city,
                platform=platform,
                status_code=404,
                response_message=resp_json.get("message"),
                data={},
                error_message=resp_json.get("message"),
            )

        # ✅ Success
        return log_and_response(
            request_url=request_url,
            request_time=request_time,
            elapsed=elapsed,
            endpoint_name=endpoint_name,
            apikey=apikey,
            url=url,
            id=id,
            city=city,
            platform=platform,
            status_code=200,
            response_message="success",
            data=resp_json,
        )

    except Exception as e:
        elapsed = (datetime.utcnow() - request_time).total_seconds()
        return log_and_response(
            request_url=request_url,
            request_time=request_time,
            elapsed=elapsed,
            endpoint_name=endpoint_name,
            apikey=apikey,
            url=url,
            id=id,
            city=city,
            platform=platform,
            status_code=503,
            response_message="Something went wrong. Please try again later",
            data={},
            error_message=str(e),
        )


# ----------------------------------------------------------------------
# APP INIT
# ----------------------------------------------------------------------
app = FastAPI(title="Match API")


# ----------------------------------------------------------------------
# ENDPOINTS
# ----------------------------------------------------------------------
@app.get("/current_matches")
def current_matches_api(request: Request,
                        url: str = Query(None),
                        id: str = Query(None),
                        city: str = Query(None),
                        platform: str = Query(None),
                        apikey: str = Query(None)):
    return handle_match_request(request,
                                url,
                                id,
                                city,
                                platform,
                                apikey,
                                "current_matches")


@app.get("/live_matches")
def live_matches_api(request: Request,
                     url: str = Query(None),
                     id: str = Query(None),
                     city: str = Query(None),
                     platform: str = Query(None),
                     apikey: str = Query(None)):
    return handle_match_request(request,
                                url,
                                id,
                                city,
                                platform,
                                apikey,
                                "live_matches")


@app.get("/upcoming_matches")
def upcoming_matches_api(request: Request,
                         url: str = Query(None),
                         id: str = Query(None),
                         city: str = Query(None),
                         platform: str = Query(None),
                         apikey: str = Query(None)):
    return handle_match_request(request,
                                url,
                                id,
                                city,
                                platform,
                                apikey,
                                "upcoming_matches")


if __name__ == "__main__":
    uvicorn.run("api:app", host="15.235.85.18", port=8007, reload=True)
