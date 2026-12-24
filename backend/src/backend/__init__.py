from backend.main import app, run
from backend.HMI_Parsing import parse_xml

def main() -> None:
    run()

__all__ = ["app", "main", "run"]

if __name__ == "__main__":
    main()