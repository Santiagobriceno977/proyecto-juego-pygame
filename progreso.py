import json
from pathlib import Path


RUTA_SAVE = Path(__file__).resolve().parent / "save.json"
NIVELES_POR_DEFECTO = (1,)


def cargar_progreso(ruta=RUTA_SAVE):
    """Devuelve el conjunto de niveles desbloqueados; el Nivel 1 siempre está abierto."""
    ruta = Path(ruta)
    desbloqueados = set(NIVELES_POR_DEFECTO)
    if not ruta.is_file():
        return desbloqueados
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        valores = datos.get("niveles_desbloqueados", ())
        for valor in valores:
            if isinstance(valor, int) and not isinstance(valor, bool) and valor >= 1:
                desbloqueados.add(valor)
    except (OSError, ValueError, TypeError, AttributeError):
        return desbloqueados
    return desbloqueados


def guardar_progreso(niveles_desbloqueados, ruta=RUTA_SAVE):
    """Guarda los niveles desbloqueados en formato JSON UTF-8."""
    ruta = Path(ruta)
    ordenados = sorted({
        int(n) for n in niveles_desbloqueados
        if isinstance(n, int) and not isinstance(n, bool) and n >= 1
    } | set(NIVELES_POR_DEFECTO))
    datos = {"niveles_desbloqueados": ordenados}
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return set(ordenados)


def desbloquear_nivel(numero, ruta=RUTA_SAVE):
    """Añade un nivel al archivo de progreso si todavía no está desbloqueado."""
    desbloqueados = cargar_progreso(ruta)
    if isinstance(numero, int) and not isinstance(numero, bool) and numero >= 1:
        desbloqueados.add(numero)
    return guardar_progreso(desbloqueados, ruta)
