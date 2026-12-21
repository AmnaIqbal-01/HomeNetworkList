# Home Network Auditor

Scans a home network with Nmap, saves a baseline, and flags new
devices and newly opened ports. Includes a local web page.

## Requirements
Windows, Python 3, Nmap (with Npcap)

## Run
Open a terminal as administrator:

    python auditor.py
    python web.py   # then open http://127.0.0.1:8000

## Limits
Scans 100 common ports on a /24 network. Sleeping devices may be missed.

## Note
Scan only networks you own or have permission to test.
![alt text](image.png)