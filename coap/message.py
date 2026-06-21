# coap tipuri mesaje
CON = 0
NON = 1
ACK = 2
RST = 3

class Message:

    # header + options + payload
    def __init__(
            self,
            version = 1,
            msg_type = CON,
            token: bytes = b"",
            code: int = 0,
            message_id: int = 0,
            options = None,
            payload: bytes = b"",
    ):
        self.version = version
        self.msg_type = msg_type
        self.token = token
        self.code = code
        self.message_id = message_id
        self.options = options if options is not None else []
        self.payload = payload


    # getters

    def get_version(self):
        return self.version

    def get_type(self):
        return self.msg_type

    def get_code(self):
        return self.code

    def get_message_id(self):
        return self.message_id

    def get_token(self):
        return self.token

    def get_payload(self):
        return self.payload

    # setters

    def set_version(self, v):
        self.version = v

    def set_type(self, t):
        self.msg_type = t

    def set_code(self, c):
        self.code = c

    def set_message_id(self, mid):
        self.message_id = mid

    def set_token(self, token):
        self.token = token

    def set_payload(self, payload):
        self.payload = payload

    # creare pachet coap
    def encode(self) -> bytes:

        # construim header (4 bytes)
        # byte 1 = ver | type | tkn len ( 7 6 | 5 4 | 3 2 1 0)
        # byte 2 = code
        # byte 3 = msg id (high)
        # byte 4 = msg id (low)

        token_length = len(self.token)

        # inmultesc cu 0x03 / 0x0F ca sa pastrez doar bitii necesari pentru a evita erorile
        # byte 1 din header
        byte_1_hdr = (
                ((self.version & 0x03) << 6)
                | ((self.msg_type & 0x03) << 4)
                | (token_length & 0x0F)
        )

        byte_2_hdr = self.code
        # message_id = 0x1234 12 -> byte 3 si 34 -> byte 4
        byte_3_hdr = (self.message_id >> 8) & 0xFF # pastram exact 8 biti
        byte_4_hdr = self.message_id & 0xFF

        header = bytes([byte_1_hdr, byte_2_hdr, byte_3_hdr, byte_4_hdr])

        packet = header + self.token

        # optiuni
        last_option_number = 0
        for number, value in self.options:
            delta = number - last_option_number
            length = len(value)
            packet += bytes([(delta << 4) | (length & 0x0F)])
            packet += value
            last_option_number = number

        if self.payload:
            packet += b"\xFF"  # payload marker
            packet += self.payload

        return packet

    # tranforma pachetul intr un obiect de tip Message
    @staticmethod
    def decode(data: bytes) -> "Message":

        if len(data) < 4:
            raise ValueError("Mesajul este prea scurt pentru a fi CoAP valid")

        # header
        # byte 1 = ver | type | tkn len ( 7 6 | 5 4 | 3 2 1 0)
        # byte 2 = code
        # byte 3 = msg id (high)
        # byte 4 = msg id (low)

        byte_1_hdr = data[0]
        version = (byte_1_hdr & 0xC0) >> 6
        msg_type = (byte_1_hdr & 0x30) >> 4
        token_length = byte_1_hdr & 0x0F

        byte_2_hdr = data[1]
        code = byte_2_hdr

        byte_3_hdr = data[2]
        byte_4_hdr = data[3]
        message_id = (byte_3_hdr << 8) | byte_4_hdr

        index = 4

        # token (0–8 bytes)
        token = data[index:index + token_length]
        index += token_length

        # options
        options = []
        last_option_number = 0

        while index < len(data) and data[index] != 0xFF:  # pana la payload marker
            delta = (data[index] & 0xF0) >> 4
            length = data[index] & 0x0F
            index += 1

            option_number = last_option_number + delta
            option_value = data[index:index + length]
            index += length

            options.append((option_number, option_value))
            last_option_number = option_number

        # payload
        payload = b""
        if index < len(data) and data[index] == 0xFF: # verificam daca avem payload si payload marker
            payload = data[index + 1:]

        return Message(
            version = version,
            msg_type = msg_type,
            token = token,
            code = code,
            message_id = message_id,
            options = options,
            payload = payload,
        )

    def __str__(self):
        return (
            f"Message(version={self.version}, "
            f"type={self.msg_type}, "
            f"code={self.code}, "
            f"mid={self.message_id}, "
            f"token={self.token}, "
            f"payload={self.payload})"
        )