"""Valida la consistencia del grafo de conocimiento (context/kg.json).

check-json solo revisa la sintaxis; este script revisa el contenido:
- cada nodo tiene los campos obligatorios y un tipo conocido;
- el ID tiene el formato de su tipo (T-01, D-20, S3, ADR-001...);
- el estado es válido para su tipo;
- no hay IDs repetidos;
- cada arista usa una relación conocida y apunta a IDs existentes.

Uso: python context/validar_kg.py [ruta]   (por omisión, context/kg.json)
Sale con código 1 si encuentra errores. Lo corre pre-commit (hook validar-kg, D-23).
Esquema documentado en context/README.md.
"""

import json
import re
import sys
from pathlib import Path

RUTA_POR_OMISION = Path(__file__).with_name("kg.json")

CAMPOS_NODO = ("id", "tipo", "titulo", "estado", "ruta", "buscar")

# tipo: (patrón del ID, estados permitidos)
TIPOS = {
    "etapa": (r"E\d", {"pendiente", "en_curso", "cerrada"}),
    "tarea": (r"T-\d{2}", {"pendiente", "en_curso", "cerrada", "descartada"}),
    "decision": (
        r"[DA]-\d{2}",
        {"abierta", "cerrada", "tomada", "reemplazada", "descartada"},
    ),
    "supuesto": (
        r"S\d+",
        {"por_verificar", "confirmado", "refutado", "resuelto", "falso_por_diseno"},
    ),
    "evidencia": (r"EV-\d{2}", {"vigente"}),
    "adr": (r"ADR-\d{3}", {"propuesto", "aceptado", "reemplazado"}),
    "desviacion": (r"DV-\d{2}", {"vigente", "retirada"}),
    "corrida": (r"[\w.-]+", {"ok", "interrupted", "failed"}),
}

RELACIONES = {
    "pertenece_a",
    "se_analiza_en",
    "depende_de",
    "afecta",
    "respalda",
    "reemplaza",
    "implementa",
    "documenta",
    "cierra",
}


def validar(kg: dict) -> list[str]:
    errores: list[str] = []
    nodos = kg.get("nodos")
    aristas = kg.get("aristas")
    if not isinstance(nodos, list) or not isinstance(aristas, list):
        return ["el grafo debe tener las listas «nodos» y «aristas»"]

    ids: set[str] = set()
    for i, nodo in enumerate(nodos):
        faltan = [c for c in CAMPOS_NODO if c not in nodo]
        if faltan:
            errores.append(f"nodo #{i} ({nodo.get('id', '?')}): faltan {faltan}")
            continue
        id_, tipo, estado = nodo["id"], nodo["tipo"], nodo["estado"]
        if id_ in ids:
            errores.append(f"{id_}: ID repetido")
        ids.add(id_)
        if tipo not in TIPOS:
            errores.append(f"{id_}: tipo desconocido «{tipo}»")
            continue
        patron, estados = TIPOS[tipo]
        if not re.fullmatch(patron, id_):
            errores.append(f"{id_}: el ID no tiene el formato de «{tipo}» ({patron})")
        if estado not in estados:
            errores.append(f"{id_}: estado «{estado}» no válido para «{tipo}»")

    for arista in aristas:
        de, rel, a = arista.get("de"), arista.get("rel"), arista.get("a")
        texto = f"{de} -{rel}-> {a}"
        if rel not in RELACIONES:
            errores.append(f"arista {texto}: relación desconocida")
        for extremo in (de, a):
            if extremo not in ids:
                errores.append(f"arista {texto}: «{extremo}» no existe")
    return errores


def main() -> int:
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA_POR_OMISION
    errores = validar(json.loads(ruta.read_text(encoding="utf-8")))
    for error in errores:
        print(f"{ruta}: {error}")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
