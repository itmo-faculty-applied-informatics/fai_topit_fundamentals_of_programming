"""Единая точка запуска лабораторной: python lab.py"""
from labtools.check import main

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, ImportError, EOFError) as error:
        print(f"Действие не завершено: {type(error).__name__}: {error}")
        raise SystemExit(2)
