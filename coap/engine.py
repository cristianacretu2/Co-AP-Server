
import os # pt operatiile cu fisierele
import random

from typing import Optional # pt parametrii csre pot fi none
from . import payload_parser as pp
from .message import Message, NON
from . import rfc_constants as const

SANDBOX_ROOT = "share" # constanta care simbolizeaza rootul pt fisiere -> toate operatiile se fac in acest root




class CoAPEngine:

    def __init__(self, sandbox_root : Optional[str] = None):

        self.root = os.path.abspath(sandbox_root or SANDBOX_ROOT)  # transforma in cale absoluta /Users/cristianacretu/Desktop/proiectrcp2025-nemo/share
        # salveaza pathul

        os.makedirs(self.root, exist_ok= True) # creaza directorul daca nu exista iar existok ca sa nu arunce eroare daca exista deja

    def _abs_path(self, rel_path : str) -> str: # metoda ajutatoare pt cale

        safe_path = rel_path.strip().lstrip("/")
        # am eliminat spatiile si / din fata

        full_path = os.path.join(self.root, safe_path) # am construit pathul calea completa
        # am adaugat in fata pathul folderului share, rootul serverului
        # este o masura de securitate minimala

        if not full_path.startswith(self.root):
            raise ValueError("eroare la abs_path ")

        return full_path

    # trebuie facuta procesarea de comenzi

    def  _process_payload(self, payload: str):
        # payload : file_type|action|path|content

        try:
            file_type, action, path, content = pp.parse_payload(payload)
        except Exception:
            return "error payload invalid"

        abs_path = self._abs_path(path)

        # GET
        if action == "GET":
            if file_type == "directory": # get pe director
                if not os.path.isdir(abs_path): # verificam daca exista si daca este director
                    return f"directory|GET|{path}|not_found;"

                # pt listare GET ls (content)

                if content == "ls":
                    dirs = []
                    files = []

                    for entry in os.listdir(abs_path):
                        full = os.path.join(abs_path, entry)
                        if os.path.isdir(full):
                            dirs.append(entry + "/")
                        else:
                            files.append(entry)

                    dirs_str = ",".join(dirs)
                    files_str = ",".join(files)

                    return (
                        f"directory|GET|{path}|"
                        f"dirs:[{dirs_str}]|files:[{files_str}];"
                    )

                    # terminare ls

                items = ", ".join(os.listdir(abs_path)) # listam continutul directorului
                return F"directory|GET{path}|{items};"

            else: # get pe fisier
                if not os.path.isfile(abs_path): # verificam daca exsita fisierul
                    return f"file|GET|{path}|not_found;"
                with open(abs_path , "r") as f: #deschidem fisierul pt citire , se inchide automat
                    data = f.read()
                return f"file|GET|{path}|{data};"

        # terminare GET

        # CREATE
        if action == "CREATE":
            if file_type == "directory": # director
                try:
                    os.makedirs(abs_path, exist_ok = True) # cream directorul daca nu exista
                    return f"directory|CREATE|{path}|OK;"
                except:
                    return f"directory|CREATE|{path}|ERR;"
            else: # fisier
                if os.path.exists(abs_path): # verificam daca exista deja
                    return f"file|CREATE|{path}|already_exists;"

                try:
                    with open(abs_path, "w") as f: # deschidem fisierul pt scriere
                        f.write(content) # scriem continutul din payload
                    return f"file|CREATE|{path}|OK;"
                except:
                    return f"file|CREATE|{path}|ERR;"

        # terminare CREATE

        # UPLOAD -> fisierele trebuie sa existe deja !
        if action == "UPLOAD":

            if not os.path.isfile(abs_path): # verificam daca exista
                return f"file|UPLOAD|{path}|not_found;"

            try:
                with open(abs_path, "w") as f: # suprascriem continutul nou
                    f.write(content)
                return f"file|UPLOAD|{path}|OK;"
            except:
                return f"file|UPLOAD|{path}|ERR;"

        # terminare UPLOAD

        # DOWNLOAD
        if action == "DOWNLOAD":
            if not os.path.isfile(abs_path):
                return f"file|DOWNLOAD|{path}|not_found;"
            with open(abs_path, "r") as f:
                data = f.read()
            return f"file|DOWNLOAD|{path}|{data};"

        # terminare DOWNLOAD

        # DELETE
        if action == "DELETE":
            try:
                if os.path.isdir(abs_path):
                    os.rmdir(abs_path)
                else:
                    os.remove(abs_path)
                return f"{file_type}|DELETE|{path}|OK;"
            except:
                return f"{file_type}|DELETE|{path}|ERR;"

        # terminare DELETE

        # MOVE - metoda noua
        # path = old~new
        if action == "MOVE":
            try:
                old_path, new_path = path.split("~")
                old_abs = self._abs_path(old_path)
                new_abs = self._abs_path(new_path)
                os.rename(old_abs, new_abs)
                return f"{file_type}|MOVE|{path}|OK;"
            except:
                return f"{file_type}|MOVE|{path}|ERR;"

        return "error|unknown|action|;" # comanda care nu e recunoascuta


    # construire raspuns

    def handle_request(self, request_msg : Message) -> Message:

        # serverul trimite mai intai un empty ack
        # engine ul creeaza un non cu payloadul rezultat

        playload_text = request_msg.payload.decode("utf-8", errors = "ignore" ) # transforma din bytes in string
        output_payload = self._process_payload(playload_text) # executa comanda -> raspunsul este in string

        if "not_found" in output_payload:
            tmp_code = const.CODE_NOT_FOUND  # 4.04
        elif "ERR" in output_payload:
            tmp_code = const.CODE_SERVER_ERROR  # 5.00
        else:
            tmp_code = const.CODE_CONTENT  # 2.05
        response = Message(
            version = 1,
            msg_type = NON,
            token = request_msg.token,
            code = const.CODE_CONTENT,
            message_id = random.randint(0 , 0xFFFF),
            options = [],
            payload = output_payload.encode("utf-8")

        )

        return response



