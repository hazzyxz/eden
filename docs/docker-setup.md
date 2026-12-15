# Docker Setup and Deployment Guide

Based on `docker-dev-setup` (commit `e520ab036`), using `Dockerfile`, `compose.yaml`, and `RUNNING.md`.

## Overview

- **Runtime:** Built from `python:3.13-slim` with `git` and `web2py` pinned to commit `9005306` (web2py 3.3.3).
- **Dependencies:** Installs `requirements.txt` plus `pyparsing`, `shapely`, `geopy`, `xlrd`, `xlwt`, `openpyxl`, `reportlab`, and `Pillow`.
- **Bind mount & port:** `compose.yaml` mounts `.` to `/web2py/applications/eden` and exposes `127.0.0.1:8000:8000` so edits apply live without rebuilding.
- **First-run setup:** `/start.sh` creates `applications/eden/models/000_config.py` from `applications/eden/modules/templates/000_config.py` if missing, runs `noop.py` to initialize the database and demo data, and starts web2py on port `8000`.

## Run with Docker Compose

From the repository root, run `docker compose up --build` and open `[http://127.0.0.1:8000/eden](http://127.0.0.1:8000/eden)` (demo accounts use password `testing`: `admin@example.com` and `normaluser@example.com`). Stop with `Ctrl+C` or `docker compose down`.

## Notes

- web2py admin is not exposed externally; check error tickets in `errors/`.
- Reset the DB by stopping, clearing `databases/`, and starting again.
- Never commit `databases/` or `sessions/`.
