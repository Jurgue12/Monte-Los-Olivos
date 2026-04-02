"""Inicia ngrok y obtiene la URL pública desde la API local (puerto 4040)."""
import json
import subprocess
import time
import urllib.error
import urllib.request


def _leer_url_desde_api_ngrok():
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:4040/api/tunnels",
            headers={"User-Agent": "MonteOlivos/1"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.load(resp)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, OSError):
        return None

    tunnels = data.get("tunnels") or []
    for t in tunnels:
        if t.get("proto") == "https":
            u = (t.get("public_url") or "").strip()
            if u:
                return u.rstrip("/")
    if tunnels:
        u = (tunnels[0].get("public_url") or "").strip()
        if u:
            return u.rstrip("/")
    return None


def esperar_url_ngrok(intentos=30, pausa_seg=0.5):
    for _ in range(intentos):
        url = _leer_url_desde_api_ngrok()
        if url:
            return url
        time.sleep(pausa_seg)
    return None


def iniciar_ngrok_y_obtener_url(puerto_http=5000):
    """
    Si ya hay un túnel ngrok activo, reutiliza su URL.
    Si no, lanza 'ngrok http <puerto>' y espera la URL pública.
    """
    existente = _leer_url_desde_api_ngrok()
    if existente:
        return existente

    subprocess.Popen(
        ["ngrok", "http", str(puerto_http)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.5)
    return esperar_url_ngrok()
