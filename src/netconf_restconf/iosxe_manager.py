"""Automatización RESTCONF y NETCONF en Cisco IOS-XE."""
import json
import os
from datetime import datetime, timezone
import requests
import urllib3
from dotenv import load_dotenv
from ncclient import manager

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
load_dotenv()


def restconf_get_interfaces(host: str, port: str, auth: tuple) -> list:
    """Consulta las interfaces actuales vía RESTCONF."""
    url = f"https://{host}:{port}/restconf/data/ietf-interfaces:interfaces"
    headers = {
        "Accept": "application/yang-data+json",
        "Content-Type": "application/yang-data+json",
    }
    resp = requests.get(
        url, auth=auth, headers=headers, verify=False, timeout=20
    )
    resp.raise_for_status()
    return (
        resp.json()
        .get("ietf-interfaces:interfaces", {})
        .get("interface", [])
    )


def restconf_create_loopback(
    host: str, port: str, auth: tuple, name: str, ip: str, mask: str
) -> int:
    """Crea o actualiza una interfaz Loopback validando el payload JSON."""
    if not name.startswith("Loopback"):
        raise ValueError("El nombre de interfaz debe iniciar con Loopback")
    url = (
        f"https://{host}:{port}/restconf/data/"
        f"ietf-interfaces:interfaces/interface={name}"
    )
    payload = {
        "ietf-interfaces:interface": {
            "name": name,
            "description": "Configurado por RESTCONF",
            "type": "iana-if-type:softwareLoopback",
            "enabled": True,
            "ietf-ip:ipv4": {"address": [{"ip": ip, "netmask": mask}]},
        }
    }
    headers = {
        "Accept": "application/yang-data+json",
        "Content-Type": "application/yang-data+json",
    }
    resp = requests.put(
        url, auth=auth, headers=headers, json=payload, verify=False, timeout=20
    )
    resp.raise_for_status()
    return resp.status_code


def netconf_get_interfaces(
    host: str, port: int, user: str, password: str
) -> str:
    """Consulta interfaces vía NETCONF usando filtro XML subtree."""
    xml_filter = """
    <filter>
      <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
    </filter>
    """
    with manager.connect(
        host=host,
        port=port,
        username=user,
        password=password,
        hostkey_verify=False,
        device_params={"name": "csr"},
        timeout=20,
    ) as conn:
        reply = conn.get_config(source="running", filter=xml_filter)
        return reply.xml


def main() -> None:
    """Flujo principal RESTCONF y NETCONF."""
    host = os.getenv("IOSXE_HOST")
    user = os.getenv("IOSXE_USER")
    password = os.getenv("IOSXE_PASS")
    r_port = os.getenv("IOSXE_RESTCONF_PORT", "443")
    n_port = int(os.getenv("IOSXE_NETCONF_PORT", "830"))
    if not all([host, user, password]):
        raise ValueError("Faltan variables IOSXE en el archivo .env")
    auth = (user, password)
    before = restconf_get_interfaces(host, r_port, auth)
    status = restconf_create_loopback(
        host, r_port, auth, "Loopback99", "10.99.99.1", "255.255.255.0"
    )
    after = restconf_get_interfaces(host, r_port, auth)
    verified = any(i.get("name") == "Loopback99" for i in after)
    netconf_xml = netconf_get_interfaces(host, n_port, user, password)
    report = {
        "host": host,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "restconf_status": status,
        "interfaces_before": len(before),
        "interfaces_after": len(after),
        "loopback99_verified": verified,
        "netconf_connected": "Loopback99" in netconf_xml,
    }
    os.makedirs("reports", exist_ok=True)
    with open("reports/iosxe_automation.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    print("Reporte guardado en: reports/iosxe_automation.json")


if __name__ == "__main__":
    main()
