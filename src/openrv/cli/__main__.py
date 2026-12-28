"""Allow execution via `python -m openrv`."""

from openrv.cli.main import main

if __name__ == "__main__":
    raise SystemExit(main())
