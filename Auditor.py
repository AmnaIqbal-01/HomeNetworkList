"""Home network auditor. Use only on a network you own or may test."""
import json
import shutil
import socket
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BASELINE = Path(__file__).with_name("baseline.json")


def find_nmap():
    found = shutil.which("nmap")
    if found:
        return found
    for path in (r"C:\Program Files (x86)\Nmap\nmap.exe", r"C:\Program Files\Nmap\nmap.exe"):
        if Path(path).exists():
            return path
    sys.exit("Nmap not found. Install it from nmap.org.")



def my_network():
    # Assumes a typical home network (/24). No data is sent by this connect.
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip = s.getsockname()[0]
    s.close()
    return ip.rsplit(".", 1)[0] + ".0/24"


def scan(network):
    out = subprocess.run([find_nmap(), "-F", "-T4", "-n", "-oX", "-", network],
                         capture_output=True, text=True, check=True).stdout
    devices = {}
    for host in ET.fromstring(out).findall("host"):
        if host.find("status").get("state") != "up":
            continue
        addr = {a.get("addrtype"): a for a in host.findall("address")}
        ip = addr["ipv4"].get("addr")
        mac = addr["mac"].get("addr") if "mac" in addr else None
        vendor = addr["mac"].get("vendor", "unknown") if "mac" in addr else "unknown"
        ports = [int(p.get("portid")) for p in host.findall("ports/port")
                 if p.find("state").get("state") == "open"]
        devices[mac or ip] = {"ip": ip, "vendor": vendor, "ports": sorted(ports)}
    return devices


def main():
    network = my_network()
    print(f"Scanning {network} (this can take a few minutes)...")
    current = scan(network)

    for key, d in current.items():
        print(f"{d['ip']:15} {key:17} {d['vendor']:20} open ports: {d['ports']}")

    if not BASELINE.exists():
        BASELINE.write_text(json.dumps(current, indent=2))
        print("\nBaseline saved. Check that you recognise every device above.")
        return

    old = json.loads(BASELINE.read_text())
    alerts = []
    for key, d in current.items():
        if key not in old:
            alerts.append(f"NEW DEVICE: {d['ip']} ({key}, {d['vendor']})")
        else:
            new_ports = sorted(set(d["ports"]) - set(old[key]["ports"]))
            if new_ports:
                alerts.append(f"NEW OPEN PORTS on {d['ip']}: {new_ports}")

    print("\n" + ("\n".join(alerts) if alerts else "No changes from baseline."))


if __name__ == "__main__":
    main()