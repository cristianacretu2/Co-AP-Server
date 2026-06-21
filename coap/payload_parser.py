def parse_payload(payload_str : str):

    # parsam in formatul file_type|action|path|content
    # returnam filte_type, action, path, content

    # pas 1 - eliminam ultimul caracter ;
    payload_str = payload_str.strip()
    if payload_str.endswith(";"):
        payload_str = payload_str[ : -1 ]

    # pas 2 - separam
    parts = payload_str.split("|")
    if len(parts) != 4:
        raise ValueError("payload invalid -> trebuie 4 campuri")

    file_type = parts[0].strip()
    action = parts[1].strip()
    path = parts[2].strip()
    content = parts[3].strip() # poate fi gol

    return file_type, action, path, content

def build_payload(file_type: str, action: str, path: str, content: str) -> str:

    #    file_type | action | path | content
    return f"{file_type}|{action}|{path}|{content};"