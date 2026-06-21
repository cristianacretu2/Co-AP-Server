# functii utile la debug
from . import rfc_constants as const


def msg_type_to_str(t):
    return {0: "CON", 1: "NON", 2: "ACK", 3: "RST"}.get(t, f"UNK({t})")

def code_to_text(code: int) -> str:
    mapping = {
        const.CODE_GET: "0.01 GET",
        const.CODE_POST: "0.02 POST",
        const.CODE_PUT: "0.03 PUT",
        const.CODE_DELETE: "0.04 DELETE",
        const.CODE_MOVE: "0.05 MOVE",

        const.CODE_CREATED: "2.01 Created",
        const.CODE_DELETED: "2.02 Deleted",
        const.CODE_VALID: "2.03 Valid",
        const.CODE_CHANGED: "2.04 Changed",
        const.CODE_CONTENT: "2.05 Content",

        const.CODE_BAD_REQUEST: "4.00 Bad Request",
        const.CODE_NOT_FOUND: "4.04 Not Found",
        const.CODE_METHOD_NOT_ALLOWED: "4.05 Method Not Allowed",
        const.CODE_SERVER_ERROR: "5.00 Internal Server Error",
    }
    return mapping.get(code, f"Unknown({code})")
