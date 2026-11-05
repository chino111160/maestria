import argparse
import json

from .config import Settings
from .db import Conflict, NotFound, Store
from .models import State


def main():
    parser = argparse.ArgumentParser(description="Operaciones MES sin arranque de la celda")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init-db", help="Inicializar SQLite sin borrar datos")
    recover = sub.add_parser("mark-interrupted", help="RUNNING -> UNCERTAIN, manteniendo bloqueo")
    recover.add_argument("job_id")
    recover.add_argument("--workers-stopped", action="store_true", required=True,
                         help="Confirma que todos los workers fueron detenidos")
    recover.add_argument("--note", required=True)
    args = parser.parse_args()
    store = Store(Settings().database_path)
    store.initialize()
    try:
        if args.command == "mark-interrupted":
            if len(args.note.strip()) < 10:
                parser.error("--note necesita al menos 10 caracteres")
            store.finish(args.job_id, State.UNCERTAIN, f"Recuperación offline: {args.note}")
            print(json.dumps(store.get(args.job_id), ensure_ascii=False, indent=2))
        else:
            print("SQLite inicializada")
    except (Conflict, NotFound) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()

