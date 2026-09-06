import json
import logging
from typing import Any
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.presentation.schemas.api_response_schema import ApiError, ApiMeta, ApiResponse


logger = logging.getLogger(__name__)
_SKIPPED_PATHS = {"/docs", "/redoc", "/openapi.json"}


def _request_id(request: Request) -> UUID:
    current = getattr(request.state, "request_id", None)
    if current is None:
        current = uuid4()
        request.state.request_id = current
    return current


def _meta(request: Request, status_code: int) -> dict[str, Any]:
    return ApiMeta(
        request_id=_request_id(request),
        path=request.url.path,
        method=request.method,
        status_code=status_code,
    ).model_dump(mode="json")


def _error_response(
    request: Request,
    status_code: int,
    code: str,
    message: str,
    details: Any = None,
) -> JSONResponse:
    body = ApiResponse(
        success=False,
        message=message,
        data=None,
        error=ApiError(code=code, message=message, details=details),
        meta=_meta(request, status_code),
    )
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(body.model_dump()),
        headers={"X-Request-ID": str(_request_id(request))},
    )


def _validation_details(exc: RequestValidationError) -> list[dict[str, Any]]:
    return [
        {
            "field": ".".join(str(item) for item in error.get("loc", [])),
            "type": error.get("type"),
            "message": error.get("msg"),
            "input": error.get("input"),
        }
        for error in exc.errors()
    ]


async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
    detail = exc.detail
    if isinstance(detail, str):
        code = detail
        message = detail.replace("_", " ").capitalize()
        details = None
    else:
        code = "http_error"
        message = "The request could not be completed"
        details = detail
    return _error_response(request, exc.status_code, code, message, details)


async def handle_validation_exception(request: Request, exc: RequestValidationError) -> JSONResponse:
    return _error_response(
        request,
        422,
        "validation_error",
        "Request validation failed",
        _validation_details(exc),
    )


async def handle_value_error(request: Request, exc: ValueError) -> JSONResponse:
    code = str(exc) or "invalid_value"
    return _error_response(request, 400, code, code.replace("_", " ").capitalize())


async def handle_response_validation_exception(request: Request, exc: ResponseValidationError) -> JSONResponse:
    logger.exception("Response validation failed for %s %s", request.method, request.url.path)
    return _error_response(
        request,
        500,
        "response_validation_error",
        "The server returned an invalid response",
    )


async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception for %s %s", request.method, request.url.path)
    return _error_response(
        request,
        500,
        "internal_server_error",
        "An unexpected server error occurred",
    )


async def wrap_successful_response(request: Request, call_next) -> Response:
    request.state.request_id = uuid4()
    try:
        response = await call_next(request)
    except HTTPException as exc:
        return await handle_http_exception(request, exc)
    except RequestValidationError as exc:
        return await handle_validation_exception(request, exc)
    except ValueError as exc:
        return await handle_value_error(request, exc)
    except ResponseValidationError as exc:
        return await handle_response_validation_exception(request, exc)
    except Exception as exc:
        return await handle_unexpected_exception(request, exc)
    content_type = response.headers.get("content-type", "")
    if (
        response.status_code < 200
        or response.status_code >= 300
        or request.url.path in _SKIPPED_PATHS
        or not content_type.startswith("application/json")
    ):
        return response

    if hasattr(response, "body"):
        raw_body = response.body
    elif hasattr(response, "body_iterator"):
        raw_body = b"".join([chunk async for chunk in response.body_iterator])
    else:
        return response

    try:
        payload = json.loads(raw_body)
    except (TypeError, json.JSONDecodeError):
        headers = dict(response.headers)
        headers.pop("content-length", None)
        return Response(
            content=raw_body,
            status_code=response.status_code,
            headers=headers,
            media_type="application/json",
        )

    if isinstance(payload, dict) and {"success", "message", "data", "error", "meta"}.issubset(payload):
        return response

    body = ApiResponse(
        success=True,
        message="Request completed successfully",
        data=payload,
        meta=_meta(request, response.status_code),
    )
    headers = dict(response.headers)
    headers.pop("content-length", None)
    headers["X-Request-ID"] = str(_request_id(request))
    return JSONResponse(
        status_code=response.status_code,
        content=jsonable_encoder(body.model_dump()),
        headers=headers,
    )


def install_api_response_handling(app: FastAPI) -> None:
    app.middleware("http")(wrap_successful_response)
    app.add_exception_handler(HTTPException, handle_http_exception)
    app.add_exception_handler(StarletteHTTPException, handle_http_exception)
    app.add_exception_handler(RequestValidationError, handle_validation_exception)
    app.add_exception_handler(ResponseValidationError, handle_response_validation_exception)
    app.add_exception_handler(ValueError, handle_value_error)
    app.add_exception_handler(Exception, handle_unexpected_exception)