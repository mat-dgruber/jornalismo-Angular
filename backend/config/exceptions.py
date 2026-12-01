"""RFC 9457 Problem Details handler for API error responses."""
from http import HTTPStatus

from rest_framework.views import exception_handler as drf_exception_handler


def _flatten_errors(detail):
    """Convert DRF field error payloads into the RFC 9457 ``errors`` array."""
    if isinstance(detail, dict):
        items = []
        for field, messages in detail.items():
            for message in messages if isinstance(messages, list) else [messages]:
                items.append({"field": field, "message": str(message)})
        return items
    if isinstance(detail, list):
        return [{"field": None, "message": str(message)} for message in detail]
    return []


def problem_details_exception_handler(exc, context):
    """Translate DRF exceptions into ``application/problem+json`` responses."""
    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    status = response.status_code
    data = response.data
    title = HTTPStatus(status).phrase
    detail = str(data.get("detail", title)) if isinstance(data, dict) else title

    problem = {
        "type": "about:blank",
        "title": title,
        "status": status,
        "detail": detail,
        "instance": context["request"].path,
    }
    if status in (400, 422):
        errors = _flatten_errors(data)
        if errors:
            problem["errors"] = errors

    response.data = problem
    response.content_type = "application/problem+json"
    return response
