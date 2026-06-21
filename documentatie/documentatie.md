UNIVERSITATEA TEHNICA “Gheorghe Asachi” DIN IAȘI 
FACULTATEA DE AUTOMATICĂ ȘI CALCULATOARE
DOMENIUL: CALCULATOAREA SI TEHNOLOGIA INFORMATIEI




SERVER COAP






Coordonator:      		  						Membrii: 		
										Cretu Cristiana
Nicolae Botezatu								Radani Antonia

CUPRINS

Introducere ………………………………………………………………. 3
Mesaje …………………………………………………………………… 4
Protocoale ……………………………………………………………….. 10
Arhitectura ……………………………………………………………… 14
Comenzi ………………………………………………………………… 16
Payload ………………………………………………………………….  21
Comunicarea Server - Client in CoAP ………………………………….  25
Structura aplicatiei CoAP Server ……………………………………….. 27
Bibliografie ……………………………………………………………..  30




Introducere
Protocolul CoAP (Constrained Application Protocol) este un protocol de nivel aplicație conceput special pentru dispozitivele IoT (Internet of Things) cu resurse limitate, având o structură inspirată din modelul REST, similar cu HTTP. CoAP funcționează peste protocolul UDP, ceea ce îl face rapid, ușor și eficient energetic, potrivit pentru comunicații mașină-la-mașină (M2M).
Scopul principal al acestei lucrări este realizarea unui server CoAP capabil să primească și să proceseze fișiere de diferite tipuri (.txt, .docx, .cpp, .java etc.), afişând informațiile printr-o interfață grafică care simplifică interacțiunea utilizatorului cu aplicația.
Serverul va fi proiectat să gestioneze mesaje confirmabile și neconfirmabile, conform specificației CoAP, să răspundă cererilor clientului prin metode standard (GET, POST, PUT, DELETE) și să ofere un model de comunicare eficient, asincron și sigur între componentele sistemului.
Prin implementarea acestui proiect se urmărește înțelegerea mecanismelor de bază ale protocolului CoAP, structurarea unei arhitecturi modulare server–client și demonstrarea modului în care acesta poate fi utilizat în aplicații IoT moderne.




Mesajele 

Tipuri de mesaje
CoAP definește patru tipuri de mesaje principale:
Tip mesaj
Funcție
Confirmable (CON)
Necesită confirmare (ACK) pentru livrare fiabilă.
Non-confirmable (NON)
Nu necesită confirmare; poate fi pierdut fără consecințe grave.
Acknowledgement (ACK)
Confirmă primirea unui mesaj CON.
Reset (RST)
Semnalează imposibilitatea procesării unui mesaj CON sau NON.

Mesajul Empty (Code = 0.00) poate fi folosit pentru ACK fără payload sau pentru RST.

Mesajele confirmabile (CON)
Sunt mesaje care necesită ACK pentru a fi considerate livrate.
Dacă nu se primește ACK, mesajul este retransmis cu timeout și back-off exponențial.
Dacă destinatarul nu poate procesa mesajul, se trimite RST.
Token-ul poate fi prezent pentru a corela răspunsul cu cererea, mai ales dacă răspunsul va veni mai târziu (Separate Response).
Retransmisii standard CoAP:
ACK_TIMEOUT = 2 s
ACK_RANDOM_FACTOR = 1.5
MAX_RETRANSMIT = 4
Exemplu: retransmisii la 2s, 3s, 4.5s, 6.75s → dacă nu se primește ACK → mesaj pierdut.

Mesajele nonconfirmabile (NON)
Nu există confirmare că mesajul a ajuns la server → mai puțin fiabil.
Fiecare mesaj are un ID unic pentru a evita duplicatele.
Token-ul poate fi prezent pentru a corela răspunsul cu cererea, la nivel aplicație.

Structura mesajului CoAP (Header – 4 bytes / 32 biți)
VER | T | TKL | CODE | MESSAGE ID

Detalierea câmpurilor Header
Câmp         Dimensiue    Descriere
VER          2 biți       Versiunea CoAP (de obicei 1). Mesajele fără versiune validă sunt ignorate.
T            2 biți       Tipul mesajului: 0 = CON, 1 = NON, 2 = ACK, 3 = RST
TKL          4 biți       Lungimea Token (0–8 bytes). Generat de client. Lungimile 9–15 → eroare.
CODE         8 biți       3 biți clasă + 5 biți detalii:
                            Clasa: 0=Request, 2=Success Response, 4=Client Error, 5=Server Error
                            Cod 0.00 = Empty message
MESSAGE ID   16 biți      Detectează duplicatele și corelează mesaje CON/NON cu ACK/RST. Permite serverului să trimită ~250 mesaje/sec între două endpoint-uri.


Coduri CoAP (Code Field) – exemple
Cod      Tip                 Descriere
0.01     Request             GET
0.02     Request             POST
0.03     Request             PUT
0.04     Request             DELETE
2.05     Success/Response    Content
4.04     Client Error        Not Found
5.00     Server Error        Internal Server Error


Token și Message ID
Message ID: nivel transport, folosit pentru fiabilitate și deduplicare.
Token: nivel aplicație, corelează cerere–răspuns.
Token-ul poate fi prezent în CON, NON și ACK (dacă transportă payload).
Relație: Message ID + endpoint = unic pentru fiecare mesaj transmis.

Request / Response Messages
Serverul răspunde cererilor clientului imediat prin ACK, dacă este posibil.
Dacă răspunsul nu este disponibil imediat:
ACK gol confirmă primirea cererii (Empty Message).
Răspunsul efectiv vine ulterior într-un alt mesaj CON → ACK.
Tipuri de răspuns
Tip răspuns
Descriere
Piggybacked Response
Răspunsul este inclus în mesajul ACK (cel mai eficient).
Separate Response
ACK confirmă primirea cererii, iar răspunsul real vine ulterior într-un alt mesaj CON → ACK.


Exemple scheme ASCII

Două cereri GET cu Piggybacked Responses:

Client              Server
|                  |
|   CON [0xbc90]   |
|   GET /temperature  (Token 0x71)   |
+----------------->|
|                  |
|   ACK [0xbc90]   |
|   2.05 Content   (Token 0x71)   "22.5 C"  |
|<-----------------+
|                 	    |
|   CON [0xbc91]   |
|   GET /temperature  (Token 0x72)   |
+----------------->|
|                 	 |
|   ACK [0xbc91]   |
|   4.04 Not Found   (Token 0x72)   "Not found"  |
|<-----------------+

Cerere GET cu Separate Response:

Client              Server
|                  |
|   CON [0x7a10]   |
|   GET /temperature  (Token 0x73)   |
+----------------->|
|                  |
|   ACK [0x7a10]   |
|<-----------------+
... Time Passes ...
|                  |
|   CON [0x23bb]   |
|   2.05 Content   (Token 0x73)   "22.5 C"   |
|<-----------------+
|                  |
|   ACK [0x23bb]   |
+----------------->|

Cerere și răspuns Non-confirmable (NON):

Client              Server
|                  |
|   NON [0x7a11]   |
|   GET /temperature  (Token 0x74)   |
+----------------->|
|                  |
|   NON [0x23bc]   |
|   2.05 Content   (Token 0x74)   "22.5 C"   |
|<-----------------+


Opțiuni CoAP (Options)
Opțiune            Descriere                  Exemplu
Uri-Path           Calea resursei             /temperature
Content-Format     Tip conținut               application/json
Accept             Format dorit               text/plain
Observe            Notificări periodice       0 (abonare)

Alte opțiuni: Max-Age, ETag, If-Match etc.

Observe și notificări (IoT)
Clientul se poate abona la o resursă.
Serverul trimite actualizări periodice, folosind CON sau NON în funcție de criticitatea datelor.

Markerul de început al Payload-ului
Payloadul începe cu 0xFF dacă există.
Dacă nu există payload, markerul lipsește.

Mesaje Empty (0.00)
Poate fi folosit pentru:
Confirmarea primirii unui CON (ACK fără payload).
Semnalarea unui RST (reset).





Protocoale 

Modelul OSI

Când datele circulă printr-o rețea (de exemplu de la client la server), ele trec prin mai multe etape, fiecare având un rol specific. Pentru a organiza aceste etape, a fost creat modelul OSI, care împarte funcțiile rețelei în 7 straturi (layere).

Legatura intre CoAP si layere

Nr.   Protocol                       Layer                Rol
5     CoAP                           Application       Comunicare RESTful intre client si server
4     UDP                            Transport         Trimiterea rapida a mesajelor fara conexiune
3     IPv6/ IPv4                     Network           Rutarea pachetelor între dispozitive
2     6LoWPAN / Ethernet / Wi-Fi     Data Link         Transmiterea pachetelor între noduri fizice
1     Cabluri/ Radio                 Physical          Transmiterea efectivă a biților




CoAP
Ce este:

CoAP este un protocol de nivel aplicație (Layer 7), conceput pentru comunicația între dispozitive IoT cu resurse limitate.
Ce face:

Permite dispozitivelor IoT (senzori, controllere) să partajeze și acceseze resurse.
Folosește metode familiare: GET, POST, PUT, DELETE.
Definește propriul format compact de mesaj (header binar scurt).
Are mecanisme de confirmare a mesajelor (Confirmable / Non-confirmable).


UDP
	UDP = User Datagram Protocol
UDP este un protocol de nivel transport, responsabil de trimiterea și recepționarea datelor între două dispozitive.Este un protocol fără conexiune.
Ce face:

Transmite pachetele (datagrame) de la o adresă IP și port la alta.
Nu garantează livrarea mesajelor — CoAP gestionează acest lucru.
Are overhead minim → foarte rapid.
De ce e important:

Reduce latența, ideal pentru IoT.
Consum redus de energie și resurse.
Permite retransmisii rapide controlate la nivelul aplicației (CoAP).


IPv6
	IPv6 = Internet Protocol version 6
IPv6 este protocolul de nivel rețea care asigură rutarea pachetelor între dispozitive aflate în rețele diferite.
Ce face:

Asigură identificarea unică a fiecărui dispozitiv din rețea.
Se ocupă cu rutarea pachetelor UDP de la sursă la destinație.
Suportă mecanisme avansate de autoconfigurare, multicast și securitate.
De ce e important:

CoAP este gândit să funcționeze nativ peste IPv6.
IPv6 este compatibil cu 6LoWPAN, standardul IoT pentru rețele low-power.
Permite miliarde de dispozitive conectate, ideal pentru IoT.



6LoWPAN
	6LoWPAN = IPv6 over Low-Power Wireless Personal Area Networks
6LoWPAN este un protocol care permite rularea IPv6 peste rețele wireless de putere redusă.
Ce face:

Comprimă header-ele IPv6 și UDP, reducând dimensiunea pachetelor.
Fragmentează pachetele mari pentru a fi transmise pe canale mici.
Permite comunicație eficientă între dispozitive cu consum foarte mic de energie.
De ce e important:

Este liantul dintre IPv6 și rețelele IoT wireless.
Fără 6LoWPAN, IPv6 ar fi prea „greu” pentru rețelele de senzori.


Interacțiunea dintre protocoale si transmiterea mesajelor

Într-o comunicare CoAP tipică, un mesaj generat la nivelul aplicației este procesat și ambalat treptat de protocoalele de pe straturile inferioare.
Mai exact, CoAP construiește un mesaj RESTful (GET, POST etc.), transmis prin UDP, apoi rutat prin IPv6 și transportat fizic printr-o rețea 6LoWPAN sau Ethernet.
La destinație, procesul are loc invers: fiecare strat decapsulează pachetul până când aplicația CoAP de pe server primește datele originale.
Această ierarhie modulară permite CoAP să funcționeze eficient și sigur chiar și în rețele IoT cu resurse limitate.




ARHITECTURA

Ce face un server CoAP
Un server CoAP expune resurse (echivalentul “endpoint”-urilor REST) pe care clienții le pot interoga sau modifica prin metode CoAP (GET, POST, PUT, DELETE). Serverul primește mesaje UDP, le decodifică, execută logica pe resursa cerută și răspunde corespunzător. 


Componente ale arhitecturii

1. Rețeaua / Front-end (Listener)
Socket UDP ascultând pe portul 5683 (CoAP).
Poate exista un thread pool / event loop pentru citirea pachetelor.
2. Demultiplexer & Parser CoAP
Decodifică header-ul CoAP (Version, Type CON/NON/ACK/RST, Token, Code, Message ID, Options, Payload).
Verifică Message ID / Token pentru potrivirea răspunsurilor și detectarea retransmisiilor.
Validează opțiunile (URI-Path, Content-Format, Observe, Block1/Block2, Accept etc).
3. Scheduler / Router de Resurse
Mapează URI path la handler-ul corespunzător
 Exemplu: /sensors/temp → temp_handler
Gestionează metodele (GET, POST, PUT, DELETE) și permisiunile.

4. Handlere de Resurse (business logic)
Fiecare resursă are o funcție care:
validează cererea,
accesează/actualizează starea (memorie, DB, senzori),
construiește răspunsul (cod CoAP, payload, opțiuni).
Poate fi sincron sau asincron (preferabil asincron în sisteme reale).
5. Logger / Monitor / Metrics
Loguri (mesaje primite, erori, retransmisii).
Metrici: requests/sec, observe notifications, retransmit rate, mem usage.
6. Persistență & Config
Config (porturi, chei PSK, timeouts).
Persistență pentru resurse care trebuie păstrate după restart (fișiere, DB embeddable).


Fluxul unei cereri

Reception (socket)
	UDP packet arrives → read bytes + remote IP:port.

Parsing CoAP
	Parse header, token, message-id, options, payload.

Duplicate / Retransmission check 
	Verifică Message ID + (addr, port). Dacă este retransmisie (already processed), se poate re-trimite ACK/response.

Routing la Resource Handler
	Extrage URI Path → găsește handler → cheamă funcția potrivită cu context (client address, token, options).

Construire răspuns 
	Determină codul (2.05, 4.04, 5.00...), adaugă opțiuni (Content-Format, Max-Age, Observe etc), setează payload.

Trimitere răspuns 
Dacă request era CON → trimite ACK + payload (sau ACK urmat de separate response), altfel NON. 
Comenzile unui Server CoAP

Introducere
Serverul CoAP (Constrained Application Protocol) acceptă un set de comenzi prin care clienții pot interacționa cu resursele expuse.
Aceste comenzi se împart în trei mari categorii:
Comenzi de tip CoAP (RESTful) — operații standard asupra resurselor.
Comenzi administrative (CLI interne) — pentru control, configurare și managementul serverului.
Comenzi informative / de ajutor — pentru suport, listare și diagnoză.

Comenzi de tip CoAP (operații RESTful)
Aceste comenzi definesc modul în care un client CoAP interacționează cu resursele publicate de server.
Comandă     Descriere  Tip mesaj
GET         Solicită o resursă de la server, fără a-i modifica starea.                 CON / NON
POST        Creează o resursă nouă sau transmite date către server.                    CON / NON
PUT         Actualizează o resursă existentă sau creează una nouă, dacă nu există.     CON / NON
DELETE      Șterge o resursă de pe server.                                             CON / NON
OBSERVE     Abonează clientul la o resursă pentru a primi actualizări periodice.       CON / NON


 Metoda GET
Descriere:
Obține o reprezentare a informațiilor asociate resursei identificate de URI.
Clientul poate specifica formatul dorit prin opțiunea Accept sau poate utiliza ETag pentru validare condiționată.
Coduri de răspuns posibile:
2.05 (Content) – Răspuns cu conținut.
2.03 (Valid) – Reprezentarea este validă.
Caracteristici:
Sigură – nu modifică starea serverului.
Idempotentă – același rezultat la execuții repetate.

Metoda POST
Descriere:
Trimite o reprezentare către server pentru a fi procesată.
Poate avea ca efect:
crearea unei resurse noi, sau
actualizarea unei resurse existente.
Coduri de răspuns posibile:
2.01 (Created) – Resursa a fost creată (URI nou în Location-Path).
2.04 (Changed) – Resursa a fost actualizată.
2.02 (Deleted) – Resursa a fost ștearsă în urma cererii.
Caracteristici:
Nesigură – modifică starea serverului.
Neidempotentă – rezultatul diferă la execuții repetate.

Metoda PUT
Descriere:
Solicită actualizarea sau crearea resursei specificate prin URI.
Dacă resursa există → 2.04 (Changed)
Dacă nu există → 2.01 (Created)
Opțiuni suplimentare:
If-Match – aplică modificarea doar dacă ETag corespunde.
If-None-Match – aplică modificarea doar dacă resursa nu există.
Caracteristici:
Nesigură – poate modifica starea serverului.
Idempotentă – rezultatul este același la cereri repetate.

Metoda DELETE
Descriere:
Solicită ștergerea resursei identificate de URI.
Răspunsuri posibile:
2.02 (Deleted) – Resursa a fost ștearsă (sau nu exista deja).
Caracteristici:
Nesigură.
Idempotentă.

Metoda OBSERVE
Descriere:
Permite clientului să se aboneze la o resursă și să primească actualizări periodice atunci când aceasta se modifică.
Este o extensie CoAP destinată aplicațiilor IoT (publish/subscribe).

Erori posibile
Dacă serverul primește o metodă necunoscută sau neacceptată, acesta răspunde cu:
4.05 (Method Not Allowed)
4.04 (Not Found) dacă resursa nu există.




Comenzi administrative (CLI interne serverului)

Aceste comenzi nu fac parte din protocolul CoAP, ci sunt utilizate pentru controlul, configurarea și monitorizareaserverului.
Sunt utile pentru dezvoltatori și operatori.
Comandă          Descriere                                                                        Scop
start            Pornește serverul CoAP și inițializează socket-ul UDP (port implicit 5683).      Management
stop             Oprește serverul și eliberează resursele.                                        Management
set              Configurează parametri interni (port, timeout, retransmisii, formate).           Configurare
parameters       Afișează parametrii actuali ai serverului (ex: ACK_TIMEOUT, MAX_RETRANSMIT).     Diagnostic
resource         Listează sau definește resurse disponibile (endpoint-uri).                       Informații
cancel           Anulează o observație activă (OBSERVE).                                          Control client
done             Închide sesiunea de comandă / interfața CLI.                                     Management

Exemplu de sesiune CLI:
> start
Server CoAP started on port 5683
> parameters
ACK_TIMEOUT=2.0s
MAX_RETRANSMIT=4
> stop
Server stopped.


Comenzi de ajutor / informare
Comandă              Descriere
coap help            Listează toate comenzile suportate de serverul CoAP.
help [comandă]       Afișează informații detaliate despre o comandă specifică.


Răspunsuri tipice ale serverului CoAP
Cod răspuns                   Descriere
2.01 Created                  Resursa a fost creată cu succes.
2.02 Deleted                  Resursa a fost ștearsă sau nu exista.
2.04 Changed                  Resursa a fost actualizată.
2.05 Content                  Cererea GET a avut succes.
4.04 Not Found                Resursa nu a fost găsită.
4.05 Method Not Allowed       Metoda nu este suportată.
5.00 Internal Server Error    Eroare internă pe server.




Payload 


Fiecare mesaj CoAP trimis între client și server are următorul format fix de 4 câmpuri: 

File_type | action | path | content;

File_type - tipul resursei (file sau directory) 
Action - operația făcută (GET, CREATE, UPLOAD, DOWNLOAD, DELETE, MOVE) 
Path - calea completă către resursă 
Content - (opțional) conținutul fișierului sau alte date relevante 

Câmpurile sunt separate de caracterul |. Pentru operația MOVE se folosește un nou delimitator în câmpul path (~) pentru a separa calea veche de cea nouă. Fiecare mesaj se termină cu marker-ul de final ;. 

Comanda GET:
 [header]file_type | GET | path_to_file | content; 

--> file_type = {file, directory} 
--> în cazul unui GET pe folder, câmpul content din răspuns va conține toate numele fișierelor conținute de folder 


Comanda CREATE: 
[header]file_type | CREATE | path_nou | content; 

--> file_type = {file, directory} 
--> content = {nume folder, nume fișier} 


Comanda UPLOAD: 
[header]file | UPLOAD | path_nou | content; 

Comanda DOWNLOAD:
 [header]file | DOWNLOAD | path_to_file|; 

--> câmpul content lipsește 


Comanda DELETE:
 [header]file_type | DELETE | path_to_file|; 

--> câmpul content lipsește 
--> file_type = {file, directory} 


Comanda MOVE: 
[header]file_type | MOVE | path_compus | content; 

--> file_type = {file, directory}

 
Toate răspunsurile vor fi de forma: 

[header]file | action | path_to_file | content; 

Pentru DOWNLOAD, câmpul content poate fi gol în cerere, dar obligatoriu completat în răspuns cu datele fișierului.
Pentru confirmarea sau negarea stării unei acțiuni se vor folosi codurile de răspuns din Header amintite anterior.

Observații finale
Comenzile GET, POST, PUT, DELETE definesc modelul RESTful al CoAP.
Comanda OBSERVE adaugă funcționalitate de tip publish/subscribe, specifică mediilor IoT.
Comenzile administrative (start, stop, parameters, resource, etc.) nu fac parte din protocolul standard, dar sunt esențiale pentru funcționarea practică a serverului.







Comanda MOVE

Descriere generală
Comanda MOVE este o extensie personalizată a setului de metode CoAP (GET, POST, PUT, DELETE), având scopul de a muta un fișier existent dintr-un director sursă într-un director destinație, pe serverul CoAP.
Operația este utilă pentru administrarea resurselor stocate și menținerea unei structuri ordonate a fișierelor gestionate de server.

Codificare CoAP
 Cod numeric (Code Field)

Metodă     Cod      Descriere

MOVE      0.05      Mută o resursă între directoare


 Format mesaj cerere
Mesajul MOVE este un Confirmable (CON) request, trimis de client către server.
Conține următoarele câmpuri:
Câmp                     Exemplu
Type   CON               0 (Confirmable)
Code   0.05              MOVE
Message ID   0xB231      ID unic al mesajului
Token   0x7A             Identifică cererea
Options               Uri-Path: /files, Source-Path: /docs/a.txt, Destination-Path: /archive/a.txt


 Format mesaj răspuns
Serverul răspunde cu un mesaj de tip ACK, conținând codul rezultat:

Cod răspuns                       Descriere
2.04 (Changed)                    Fișierul a fost mutat cu succes
4.04 (Not Found)                  Fișierul sursă nu există
5.00 (Internal Server Error)      Eroare la mutare sau drepturi insuficiente




Comunicarea Server–Client în CoAP

Introducere
Comunicarea dintre serverul CoAP și client se bazează pe modelul cerere–răspuns (request–response), similar cu HTTP, dar optimizat pentru rețele cu resurse limitate (IoT).
Transferul se realizează deasupra protocolului UDP, ceea ce asigură o latență scăzută și un consum redus de energie.

Fluxul general al comunicării
Clientul CoAP inițiază o cerere (request) către un URI de resursă găzduit de server.
Cererea este transmisă ca un pachet CoAP, conținând:
antetul (header-ul) cu identificator de mesaj, tip (CON / NON), cod de metodă (GET, POST etc.),
opțiuni (URI-Path, Content-Format etc.),
și, opțional, un payload (datele efective).
Serverul CoAP primește cererea, o interpretează și generează un răspuns corespunzător (acknowledgement + payload, dacă este cazul).
Răspunsul este trimis înapoi clientului folosind același format de mesaj CoAP.

Tipuri de mesaje

Tip mesaj               Descriere                                                                      Confirmare
CON (Confirmable)       Necesită confirmare de la destinatar. Serverul trimite un mesaj de tip ACK.       Da
NON (Non-confirmable)   Mesaj transmis fără confirmare (pentru date necritice sau periodice).             Nu
ACK (Acknowledgement)   Confirmă primirea unui mesaj CON.                                                  –
RST (Reset)             Indică faptul că mesajul primit nu a fost înțeles sau procesat.                    –


Diagrama simplificată a interacțiunii
Client                      Server
  |                           |
  |---- CON GET /temp  ------>|   (Cerere de resursă)
  |<--- ACK 2.05 Content -----|   (Răspuns cu valoare)
  |                           |


Exemple tipice de interacțiune
Scenariu
Acțiune client
Răspuns server
Citire resursă
GET /temperature
2.05 Content: "22.5°C"
Actualizare configurare
PUT /config threshold=25
2.04 Changed
Creare resursă nouă
POST /sensorData
2.01 Created
Ștergere resursă
DELETE /oldData
2.02 Deleted


Observații
Comunicarea este stateless, fiecare cerere este tratată independent.
CoAP permite funcționalități OBSERVE, prin care clientul se abonează la o resursă și primește notificări periodice.
Pentru aplicații IoT, acest model asigură un echilibru între eficiență și simplitate.




Structura aplicației CoAP Server – Versiune demo minimală
Aplicația noastră este organizată modular, urmărind separarea clară între componentele de rețea, logica de procesare a mesajelor și gestionarea resurselor.
Structura de directoare este prezentată mai jos, împreună cu descrierea fiecărui fișier.
coap_server/
│
├── main.py                 
│
├── coap/                   
│   ├── __init__.py
│   ├── server.py           
│   ├── message.py          
│   ├── resources.py        
│   ├── utils.py            
│   └── engine.py           
│
│
└── tests/                  
    ├── test_message.py
    ├── test_server.py
    └── test_resources.py
main.py
  ↓
coap/server.py
  ↓
coap/engine.py
  ↙            ↘
coap/message.py   coap/resources.py
          ↓              ↓
         coap/utils.py

Descrierea componentelor
main.py
Reprezintă punctul de pornire al aplicației.
În acest fișier se inițializează serverul CoAP, se definesc resursele disponibile și se lansează procesul de ascultare pentru conexiuni UDP.
Este responsabil pentru configurarea generală a aplicației și pornirea efectivă a execuției.

 Directorul coap/ — Pachetul principal al aplicației
Acest pachet conține implementarea de bază a protocolului CoAP și logica asociată procesării mesajelor.
 __init__.py
Fișier de inițializare al pachetului.
Permite importul modular al componentelor interne (from coap import server, message, resources).
În versiunea demo nu conține logică suplimentară.
server.py
Conține implementarea serverului CoAP.
Este responsabil pentru:
Crearea și gestionarea unui socket UDP.
Recepția și transmiterea mesajelor CoAP.
Gestionarea tabelelor de resurse disponibile.
Coordonarea procesului de interpretare a cererilor și generarea răspunsurilor.
Acest modul este nucleul aplicației, prin care se realizează comunicarea efectivă între client și server.
 message.py
Gestionează structura și procesarea mesajelor CoAP.
Include logica pentru:
Descompunerea pachetelor binare primite (parsarea mesajelor).
Crearea de mesaje CoAP valide pentru transmitere.
Validarea câmpurilor din header, coduri și opțiuni.
Asigură conformitatea formatului de mesaj cu specificația protocolului CoAP.
resources.py
Definește resursele accesibile prin server (de exemplu: /temperature, /light, /humidity).
Pentru fiecare resursă se stabilesc operațiile permise (GET, POST, PUT, DELETE) și răspunsurile asociate.
Aceste resurse pot fi considerate echivalentul endpoint-urilor dintr-un server HTTP.
utils.py
Conține constante, coduri, tipuri de mesaje și funcții auxiliare.
Este utilizat pentru maparea codurilor CoAP (ex. 0.01 → GET), generarea ID-urilor de mesaj, precum și alte operații comune între module.
Scopul său este de a centraliza informațiile tehnice utilizate de mai multe componente ale aplicației.
engine.py 
Acest modul poate gestiona logica de coordonare între server și resurse, adică partea de „motor” al aplicației.
Poate include rutarea cererilor către resurse, gestionarea sesiunilor, logarea, sau implementarea funcționalității Observe(pentru notificări periodice).
În versiunea minimală, acest fișier rămâne opțional și poate fi dezvoltat ulterior.

Directorul tests/ — Teste unitare și funcționale
Include fișiere de test care verifică funcționalitatea principalelor module.
test_message.py – testează corectitudinea parsării și construirii mesajelor CoAP.
test_server.py – verifică funcționarea serverului și gestionarea cererilor.
test_resources.py – testează comportamentul resurselor definite.
Scopul acestui director este asigurarea stabilității și corectitudinii codului în etapele de dezvoltare.














BIBLIOGRAFIE

1. RFC 7252 – The Constrained Application Protocol (CoAP)
2. RFC 7641 – Observing Resources in CoAP
3. Rajkumar Buyya, Amir Vahid Dastjerdi – Internet of Things: Principles and Paradigms, 2016
4. James F. Kurose, Keith W. Ross – Computer Networking: A Top-Down Approach, Pearson, 2020
5. OpenThread CoAP CLI Reference – https://openthread.io/reference/cli/concepts/coap







