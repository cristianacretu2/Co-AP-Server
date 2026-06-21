import socket
import random

from coap.message import Message, CON, NON
from coap import rfc_constants as const

SERVER_IP = "127.0.0.1"
SERVER_PORT = const.COAP_DEFAULT_PORT


def msg_type_to_str(t: int) -> str:
    return {
        0: "CON",
        1: "NON",
        2: "ACK",
        3: "RST"
    }.get(t, f"UNKNOWN({t})")


class CoAPPayloadClient:

    def __init__(self, server_ip: str, server_port: int = SERVER_PORT, timeout: float = 5.0):
        self.server = (server_ip, server_port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(timeout)

    # -------------------------------------------------------
    #  SEND REQUEST + RECEIVE RESPONSE
    # -------------------------------------------------------
    def send(self, payload_txt: str, use_non: bool = False):
        msg_type = NON if use_non else CON
        mid = random.randint(0, 0xFFFF)
        token = bytes([random.randint(0, 255)])

        req = Message(
            version=1,
            msg_type=msg_type,
            token=token,
            code=const.CODE_POST,
            message_id=mid,
            options=[],
            payload=payload_txt.encode("utf-8")
        )

        print(f"\n>>> Sending {msg_type_to_str(msg_type)} MID={mid} Payload={payload_txt}")
        self.sock.sendto(req.encode(), self.server)

        # ----------------------------------------
        # STEP 1 — EXPECT EMPTY ACK if CON
        # ----------------------------------------
        if msg_type == CON:
            ack_bytes, _ = self.sock.recvfrom(65535)
            ack = Message.decode(ack_bytes)

            print(f"<< Received EMPTY ACK MID={ack.message_id} Code={ack.code}")

            # MUST have no payload:
            if ack.payload not in (b"", None):
                print("!! Warning: ACK should be empty")

        # ----------------------------------------
        # STEP 2 — Receive FINAL RESPONSE
        # ----------------------------------------
        resp_bytes, _ = self.sock.recvfrom(65535)
        resp = Message.decode(resp_bytes)

        print(f"<< FINAL RESPONSE {msg_type_to_str(resp.msg_type)} MID={resp.message_id}")
        print(f"   Payload: {resp.payload.decode()}\n")

        return resp.payload.decode()

    # -------------------------------------------------------
    #  AUTOMATED FULL TEST SUITE (CON + NON)
    # -------------------------------------------------------
    def full_test(self):
        print("\n*************** FULL TEST (CON + NON) ***************\n")

        tests = [
            "directory|GET|./|;",
            "directory|CREATE|./newDir|newDir;",
            "file|UPLOAD|./newDir/test.txt|Hello from client!;",
            "file|DOWNLOAD|./newDir/test.txt|;",
            "file|DELETE|./newDir/test.txt|;",
            "directory|MOVE|./newDir~./renamedDir|;"
        ]

        # ----------------- CON TESTS -----------------
        print("\n===== TESTING CONFIRMABLE (CON) MESSAGES =====")
        for t in tests:
            self.send(t, use_non=False)

        # ----------------- NON TESTS -----------------
        print("\n===== TESTING NON-CONFIRMABLE (NON) MESSAGES =====")
        for t in tests:
            self.send(t, use_non=True)

        print("\n*************** END OF TEST ***************\n")


if __name__ == "__main__":
    client = CoAPPayloadClient(SERVER_IP)

    client.full_test()

