
import socket
from http.client import responses

from pkg_resources import require

from .message import Message, CON, NON, ACK
from .engine import CoAPEngine
from . import rfc_constants as const
from coap.general_use_msg import msg_type_to_str

HOST = "0.0.0.0" # adresa generala
PORT = const.COAP_DEFAULT_PORT

class CoAPServeR:

    def __init__(self, host = HOST, port = PORT):

        self.host = host
        self.port = port
        self.engine = CoAPEngine()
        # trebuie facut engine ul care are toate functiile si se ocupa de toate comenzile

        self.running = True

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # am creat socketul udp
        # af_inet reprezinta ipv4
        # sockdgram udp
        self.sock.bind((self.host, self.port))
        # am atasat socketul la adresa si portul pt coap

        print(f" SERVER: ready on {self.host}:{self.port}")

    def serve_forever(self):

        # bucla principala
        while(self.running):

           data, addr = self.sock.recvfrom(65535)
           # data - mesajul, bytes
           # addr = tuplu (id, port) al clientului
            # trebuie decodat mesajul

           request = Message.decode(data)

           print("\n-------------------------------------------------")
           print(f"[SERVER] Received {msg_type_to_str(request.msg_type)} (MID={request.message_id})")
           print(f"         Code={request.code}, Token={request.token}")
           print(f"         Payload={request.payload}")
           print("-------------------------------------------------")

           if request.msg_type == CON: # se poate si 0    adica con, 0 = con
               self._handle_con_request(request, addr)
           else:
               self._handle_non_request(request, addr)

    def _handle_con_request(self, request, addr):

        # pasul 1 - trimite ack empty imediat (confirmarea)
        empty_ack = Message(
            version=1,
            msg_type=ACK,
            code=0,  # EMPTY (0.00)
            message_id=request.message_id,
            token=request.token,
            options=[],
            payload=b""
        )

        print(f"[SERVER] Sending EMPTY ACK (MID={request.message_id})")
        self.sock.sendto(empty_ack.encode(), addr) # encode tranforma in bytes iar sendto trimite la addr

        # pasul 2, raspunsul final

        response_msg = self.engine.handle_request(request) # non cu payload
        # engineul proceseaza cererea

        print(f"[SERVER] Sending FINAL response: NON, MID={response_msg.message_id}")
        self.sock.sendto(response_msg.encode(), addr)

    def _handle_non_request(self, request, addr):
        # pasul 2 de la handle con
        response_msg = self.engine.handle_request(request)
        print(f"[SERVER] Sending NON (MID={response_msg.message_id})")
        self.sock.sendto(response_msg.encode(), addr)



        


