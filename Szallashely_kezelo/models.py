from abc import ABC, abstractmethod
from datetime import date

FAJTAK = ("üzleti", "sport", "gyógy", "egyéb")

# Szálláshely címe saját típussal megvalósítva
class Cim:
    """Szálláshely címe, saját érvényesítéssel."""

    def __init__(self, iranyitoszam, varos, utca, hazszam):
        # A setterek fognak lefutni, tehát itt is van ellenőrzés
        self.iranyitoszam = iranyitoszam
        self.varos = varos
        self.utca = utca
        self.hazszam = hazszam

    @property
    def iranyitoszam(self):
        return self._iranyitoszam

    @iranyitoszam.setter
    def iranyitoszam(self, ertek):
        if not isinstance(ertek, int) or not 1000 <= ertek <= 9999:
            raise ValueError("Az irányítószámnak 1000 és 9999 közötti egész számnak kell lennie.")
        self._iranyitoszam = ertek

    @property
    def varos(self):
        return self._varos

    @varos.setter
    def varos(self, ertek):
        if not isinstance(ertek, str) or not ertek.strip():
            raise ValueError("A város nem lehet üres.")
        self._varos = ertek.strip()

    @property
    def utca(self):
        return self._utca

    @utca.setter
    def utca(self, ertek):
        if not isinstance(ertek, str) or not ertek.strip():
            raise ValueError("Az utca nem lehet üres.")
        self._utca = ertek.strip()

    @property
    def hazszam(self):
        return self._hazszam

    @hazszam.setter
    def hazszam(self, ertek):
        # Szövegként tároljuk, mert lehet "12/A" is
        ertek = str(ertek).strip()
        if not ertek:
            raise ValueError("A házszám nem lehet üres.")
        self._hazszam = ertek

    def __str__(self):
        return f"{self.iranyitoszam} {self.varos}, {self.utca} {self.hazszam}."

#  alkalmazásban kizárólag csak Szálloda, Panzió és Camping típusú
class Szallashely(ABC):
    """Közvetlenül nem példányosítható."""

    # 8. Időszakos ajánlatok
    kedvezmeny = 0

    def __init__(self, azonosito, fajta, cim):
        self.azonosito = azonosito
        self.fajta = fajta
        self.cim = cim

    @property
    def azonosito(self):
        return self._azonosito

    @azonosito.setter
    def azonosito(self, ertek):
        if not isinstance(ertek, str) or len(ertek) != 8:
            raise ValueError("Az azonosító pontosan 8 karakteres szöveg kell, hogy legyen.")
        self._azonosito = ertek

    @property
    def fajta(self):
        return self._fajta

    @fajta.setter
    def fajta(self, ertek):
        if ertek not in FAJTAK:
            raise ValueError(f"A fajta csak ezek egyike lehet: {', '.join(FAJTAK)}.")
        self._fajta = ertek

    @property
    def cim(self):
        return self._cim

    @cim.setter
    def cim(self, ertek):
        if not isinstance(ertek, Cim):
            raise ValueError("A cím csak Cim típusú objektum lehet.")
        self._cim = ertek

    # Minden Szálláshely rendelkezik egy aktuális árat számító funkcióval
    @abstractmethod
    def aktualis_ar(self):
        """Minden leszármazott a saját képlete szerint számol."""

    @property
    def tipus(self):
        # Az osztály nevét használva: "Szalloda", "Panzio", "Camping"
        return type(self).__name__

    # Az aktuális ár kalkulációja figyelembe veszi az érvényes kedvezményeket
    def akcios_ar(self):
        return self.aktualis_ar() * (100 - Szallashely.kedvezmeny) / 100

    # 2. Adatok listázása
    def __str__(self):
        szoveg = (f"{self.azonosito} | {self.tipus} | {self.fajta} | {self.cim} "
                  f"| Ár: {self.akcios_ar():,.0f} Ft")
        if Szallashely.kedvezmeny > 0:
            szoveg += f" (-{Szallashely.kedvezmeny:g}%)"
        return szoveg

# Minden épített szálláshelyről tudjuk az alap szobaárat egy éjszakára és csillagok számát
class EpitettSzallashely(Szallashely, ABC):

    def __init__(self, azonosito, fajta, cim, alap_ar, csillagok):
        super().__init__(azonosito, fajta, cim)
        self.alap_ar = alap_ar
        self.csillagok = csillagok

    @property
    def alap_ar(self):
        return self._alap_ar

    @alap_ar.setter
    def alap_ar(self, ertek):
        if not isinstance(ertek, (int, float)) or ertek <= 0:
            raise ValueError("Az alap szobaár pozitív szám kell, hogy legyen.")
        self._alap_ar = ertek

    @property
    def csillagok(self):
        return self._csillagok

    @csillagok.setter
    def csillagok(self, ertek):
        if not isinstance(ertek, int) or not 1 <= ertek <= 5:
            raise ValueError("A csillagok száma 1 és 5 közötti egész szám kell, hogy legyen.")
        self._csillagok = ertek

    # Minden épített szálláshelynél a képlet: alap szobaár + (Alap szobaár / 10 * Csillagok száma
    def aktualis_ar(self):
        return self.alap_ar + (self.alap_ar / 10 * self.csillagok)

# Szállodánál bekerül a wellness lehetősége
class Szalloda(EpitettSzallashely):
    def __init__(self, azonosito, fajta, cim, alap_ar, csillagok, wellness):
        super().__init__(azonosito, fajta, cim, alap_ar, csillagok)
        self.wellness = bool(wellness)

# Panziónál bekerül a reggeli lehetősége
class Panzio(EpitettSzallashely):
    def __init__(self, azonosito, fajta, cim, alap_ar, csillagok, reggeli):
        super().__init__(azonosito, fajta, cim, alap_ar, csillagok)
        self.reggeli = bool(reggeli)

# Kempingnél bekerül a vizpart lehetősége (nem épített szálláshely)
class Camping(Szallashely):
    def __init__(self, azonosito, fajta, cim, vizparti):
        super().__init__(azonosito, fajta, cim)
        self.vizparti = bool(vizparti)

    # Külön meg kell határoznunk az aktuális árat
    def aktualis_ar(self):
        return 5000 if self.vizparti else 3500


# 7. Foglalási rendszer
class Foglalas:

    def __init__(self, szallashely_azonosito, nev, telefonszam, email, kezdete, vege, id=None):
        if not isinstance(nev, str) or not nev.strip():
            raise ValueError("A név nem lehet üres.")
        if not isinstance(telefonszam, str) or not telefonszam.strip():
            raise ValueError("A telefonszám nem lehet üres.")
        if not isinstance(email, str) or "@" not in email:
            raise ValueError("Az e-mail címnek tartalmaznia kell a @ jelet.")
        if not isinstance(kezdete, date) or not isinstance(vege, date):
            raise ValueError("A kezdet és a vég dátum kell, hogy legyen.")
        if vege <= kezdete:
            raise ValueError("A foglalás végének a kezdete után kell lennie.")

        self.id = id
        self.szallashely_azonosito = szallashely_azonosito
        self.nev = nev.strip()
        self.telefonszam = telefonszam.strip()
        self.email = email.strip()
        self.kezdete = kezdete
        self.vege = vege

    def __str__(self):
        return (f"#{self.id} | {self.szallashely_azonosito} | {self.nev} | {self.telefonszam} "
                f"| {self.email} | {self.kezdete} - {self.vege}")


# 8. Időszakos ajánlatok
class Ajanlat:

    def __init__(self, szazalek, kezdete, vege, id=None):
        if not isinstance(szazalek, (int, float)) or not 0 < szazalek <= 100:
            raise ValueError("A kedvezménynek 0 és 100 százalék között kell lennie.")
        if not isinstance(kezdete, date) or not isinstance(vege, date):
            raise ValueError("A kezdet és a vég dátum kell, hogy legyen.")
        if vege < kezdete:
            raise ValueError("Az érvényesség vége nem lehet a kezdete előtt.")
        self.id = id
        self.szazalek = szazalek
        self.kezdete = kezdete
        self.vege = vege

    def __str__(self):
        return f"#{self.id} | {self.szazalek:g}% | {self.kezdete} - {self.vege}"