# Proyecto Final NetDevOps - Automatizacion de Infraestructura Cisco

Solucion integral de automatizacion de redes bajo enfoque **NetDevOps**, desarrollada sobre **Cisco DEVASC VM (Ubuntu Linux)** como evaluacion final de la unidad didactica *Fundamentos de DevOps en Linux*.

## Arquitectura y Tecnologias
- **Python 3 (`src/cisco_apis/dnac_inventory.py`):** Consumo autenticado de **Cisco DNA Center API** sobre HTTPS (`X-Auth-Token`) y generacion de reportes estructurados en JSON.
- **RESTCONF / NETCONF y YANG (`src/netconf_restconf/iosxe_manager.py`):** Gestion programable de interfaces IOS-XE y validacion del modelo estandar `ietf-interfaces.yang` con `pyang`.
- **Ansible (`ansible/playbooks/linux_automation.yml`):** Aprovisionamiento y auditoria idempotente en Linux (`changed=0` en ejecuciones sucesivas).
- **Docker (`Dockerfile` y `.dockerignore`):** Contenerizacion segura con imagen `python:3.9-slim-bullseye` ejecutada bajo usuario sin privilegios (`USER netops`).
- **CI/CD y Calidad (`Jenkinsfile`, `.github/workflows/ci.yml`, `pytest`, `flake8`):** Validacion sintactica, analisis estatico PEP 8, pruebas unitarias automatizadas y verificacion de imagen Docker.
- **Seguridad:** Gestion de variables sensibles mediante `.env` excluido del control de versiones (`.gitignore`) y del contexto de construccion (`.dockerignore`).

## Ejecucion Rapida
1. `cp .env.example .env`
2. `docker build -t netdevops-app:v1 .`
3. `docker run --rm --env-file .env netdevops-app:v1`
4. `docker run --rm netdevops-app:v1 pytest -v`
