from datetime import datetime

# 6. Hibakezelés és naplózás

class Naplo:

    def __init__(self, fajlnev="app.log"):
        self.fajlnev = fajlnev

    def _ir(self, szint, uzenet):
        ido = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.fajlnev, "a", encoding="utf-8") as fajl:
            fajl.write(f"{ido} | {szint} | {uzenet}\n")

    def info(self, uzenet):
        self._ir("INFO", uzenet)

    def warning(self, uzenet):
        self._ir("WARNING", uzenet)

    def error(self, uzenet):
        self._ir("ERROR", uzenet)

# Ezt importálja a többi fájl
naplo = Naplo()