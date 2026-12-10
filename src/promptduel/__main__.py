"""Allow `python -m promptduel` as well as the `promptduel` command."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
