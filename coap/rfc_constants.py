from enum import Enum

# portul default pentru coap
COAP_DEFAULT_PORT = 5683

# lungime header fixa CoAP
HEADER_LENGTH_BYTES = 4

# clase de coduri (campul code partea high din header)
REQUEST_CLASS = 0
SUCCESS_CLASS = 2
CLIENT_ERROR_CLASS = 4
SERVER_ERROR_CLASS = 5

RESPONSE_CLASSES = [SUCCESS_CLASS]

EMPTY = (0, 0)

class Type(Enum):
    CON = 0 # clientul vrea confirmare ca serverul a primit cererea
    NON = 1
    ACK = 2
    RST = 3

class ErrorCodes(Enum):
    PAYLOAD = 0
    UNKNOWN = 1
    OPTIONS = 2
    VERSION = 3
    TKN_LENGTH = 4
    CODE_CLASS = 5
    PING = 6

# request codes
CODE_GET = 1       # 0.01
CODE_POST = 2      # 0.02
CODE_PUT = 3       # 0.03
CODE_DELETE = 4    # 0.04
CODE_MOVE = 5      # 0.05

# constante pentru raspunsurile cu succes

CODE_CREATED = 65      # 2.01
CODE_DELETED = 66      # 2.02
CODE_VALID = 67        # 2.03
CODE_CHANGED = 68      # 2.04
CODE_CONTENT = 69      # 2.05

# eroare la client
CODE_BAD_REQUEST = 128     # 4.00
CODE_NOT_FOUND = 132       # 4.04
CODE_METHOD_NOT_ALLOWED = 133  # 4.05

# eroare la server
CODE_SERVER_ERROR = 160 # 5.00