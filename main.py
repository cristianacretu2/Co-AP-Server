# main.py
from coap.server import CoAPServeR

if __name__ == "__main__":
    server = CoAPServeR()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.stop()
        print("Server stopped.")
