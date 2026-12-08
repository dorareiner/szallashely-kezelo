import psycopg2
from models import Cim, EpitettSzallashely, Szalloda, Panzio, Camping, Foglalas, Ajanlat
from logger_setup import naplo

# Kapcsolódási adatokk (docker-comose)
DB_BEALLITASOK = {
    "host": "localhost",
    "port": 5432,
    "dbname": "szallashely_kezelo",
    "user": "user-name",
    "password": "strong-password",
}


class AdatbazisHiba(Exception):
    """Adatbázis-művelet sikertelen."""

# 6. Csatlakozás az adatbázishoz. A sikertelen művelet naplóuv lesz
class Adatbazis:
    def __init__(self):
        try:
            self.kapcsolat = psycopg2.connect(**DB_BEALLITASOK)
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen csatlakozás az adatbázishoz: {e}")
            raise AdatbazisHiba(f"Nem sikerült csatlakozni az adatbázishoz: {e}")

    def bezar(self):
        self.kapcsolat.close()

    # Segédfüggvények
    def _vegrehajt(self, sql, parameterek=()):

        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(sql, parameterek)
                sorok = kurzor.rowcount
            self.kapcsolat.commit()
            return sorok
        except psycopg2.Error as e:
            self.kapcsolat.rollback()
            naplo.error(f"Sikertelen adatbázis-művelet: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

    def _adatok(self, sz):

        alap_ar = None
        csillagok = None
        wellness = None
        reggeli = None
        vizparti = None

        if isinstance(sz, EpitettSzallashely):
            alap_ar = sz.alap_ar
            csillagok = sz.csillagok
        if isinstance(sz, Szalloda):
            wellness = sz.wellness
        elif isinstance(sz, Panzio):
            reggeli = sz.reggeli
        elif isinstance(sz, Camping):
            vizparti = sz.vizparti

        return (sz.fajta, sz.cim.iranyitoszam, sz.cim.varos, sz.cim.utca, sz.cim.hazszam,
                alap_ar, csillagok, wellness, reggeli, vizparti)

    # Betöltés
    def betolt(self):

        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "SELECT azonosito, tipus, fajta, iranyitoszam, varos, utca, hazszam, "
                    "alap_ar, csillagok, wellness, reggeli, vizparti "
                    "FROM szallashely ORDER BY azonosito"
                )
                sorok = kurzor.fetchall()
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen betöltés: {e}")
            raise AdatbazisHiba(f"Betöltési hiba: {e}")

        szallashelyek = []
        for (azonosito, tipus, fajta, irsz, varos, utca, hazszam,
             alap_ar, csillagok, wellness, reggeli, vizparti) in sorok:
            cim = Cim(irsz, varos, utca, hazszam)
            if tipus == "Szalloda":
                # A NUMERIC oszlopot Decimal-ként kapjuk, ezért float()-tá alakítjuk
                szallashelyek.append(Szalloda(azonosito, fajta, cim, float(alap_ar), csillagok, wellness))
            elif tipus == "Panzio":
                szallashelyek.append(Panzio(azonosito, fajta, cim, float(alap_ar), csillagok, reggeli))
            elif tipus == "Camping":
                szallashelyek.append(Camping(azonosito, fajta, cim, vizparti))
        return szallashelyek

    # Hozzáadás, módosítás, törlés
    def hozzaad(self, sz):
        self._vegrehajt(
            "INSERT INTO szallashely (azonosito, tipus, fajta, iranyitoszam, varos, utca, hazszam, "
            "alap_ar, csillagok, wellness, reggeli, vizparti) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (sz.azonosito, sz.tipus) + self._adatok(sz)
        )

    def modosit(self, sz):
        sorok = self._vegrehajt(
            "UPDATE szallashely SET fajta = %s, iranyitoszam = %s, varos = %s, utca = %s, "
            "hazszam = %s, alap_ar = %s, csillagok = %s, wellness = %s, reggeli = %s, "
            "vizparti = %s WHERE azonosito = %s",
            self._adatok(sz) + (sz.azonosito,)
        )
        if sorok == 0:
            naplo.error(f"Az adatbázisban nincs ilyen azonosító: {azonosito}")
            raise AdatbazisHiba(f"Az adatbázisban nincs ilyen azonosító: {azonosito}")

    def torol(self, azonosito):
        sorok = self._vegrehajt("DELETE FROM szallashely WHERE azonosito = %s", (azonosito,))
        if sorok == 0:
            naplo.error(f"Az adatbázisban nincs ilyen azonosító: {azonosito}")
            raise AdatbazisHiba(f"Az adatbázisban nincs ilyen azonosító: {azonosito}")

    # Foglalások
    def foglalas_hozzaad(self, f):

        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "INSERT INTO foglalas (szallashely_azonosito, nev, telefonszam, email, kezdete, vege) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (f.szallashely_azonosito, f.nev, f.telefonszam, f.email, f.kezdete, f.vege)
                )
                kurzor.execute("SELECT MAX(id) FROM foglalas")
                f.id = kurzor.fetchall()[0][0]
            self.kapcsolat.commit()
        except psycopg2.Error as e:
            self.kapcsolat.rollback()
            naplo.error(f"Sikertelen foglalás-mentés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

    def foglalas_torol(self, id):
        sorok = self._vegrehajt("DELETE FROM foglalas WHERE id = %s", (id,))
        if sorok == 0:
            naplo.error(f"Nincs ilyen foglalás: {id}")
            raise AdatbazisHiba(f"Nincs ilyen foglalás: {id}")

    def szabad_e(self, azonosito, kezdete, vege):

        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "SELECT COUNT(*) FROM foglalas "
                    "WHERE szallashely_azonosito = %s AND kezdete < %s AND vege > %s",
                    (azonosito, vege, kezdete)
                )
                darab = kurzor.fetchone()[0]
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen elérhetőség-ellenőrzés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")
        return darab == 0

    def foglalasok(self, tol, ig):
        """A megadott időszakba eső (azt érintő) foglalások listája."""
        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "SELECT id, szallashely_azonosito, nev, telefonszam, email, kezdete, vege "
                    "FROM foglalas WHERE kezdete <= %s AND vege >= %s ORDER BY kezdete",
                    (ig, tol)
                )
                sorok = kurzor.fetchall()
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen foglalás-lekérdezés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

        eredmeny = []
        for id, az, nev, tel, email, kezdete, vege in sorok:
            eredmeny.append(Foglalas(az, nev, tel, email, kezdete, vege, id))
        return eredmeny

    # 8. Időszakos ajánlatok
    def ajanlat_hozzaad(self, a):
        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "INSERT INTO idoszakos_ajanlat (kedvezmeny_szazalek, kezdete, vege) "
                    "VALUES (%s, %s, %s)",
                    (a.szazalek, a.kezdete, a.vege)
                )
                kurzor.execute("SELECT MAX(id) FROM idoszakos_ajanlat")
                a.id = kurzor.fetchall()[0][0]
            self.kapcsolat.commit()
        except psycopg2.Error as e:
            self.kapcsolat.rollback()
            naplo.error(f"Sikertelen ajánlat-mentés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

    def ajanlat_torol(self, id):
        sorok = self._vegrehajt("DELETE FROM idoszakos_ajanlat WHERE id = %s", (id,))
        if sorok == 0:
            naplo.error(f"Nincs ilyen ajánlat: {id}")
            raise AdatbazisHiba(f"Nincs ilyen ajánlat: {id}")

    def ajanlatok(self):
        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "SELECT id, kedvezmeny_szazalek, kezdete, vege "
                    "FROM idoszakos_ajanlat ORDER BY kezdete"
                )
                sorok = kurzor.fetchall()
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen ajánlat-lekérdezés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

        eredmeny = []
        for id, szazalek, kezdete, vege in sorok:
            eredmeny.append(Ajanlat(float(szazalek), kezdete, vege, id))
        return eredmeny

    def aktualis_kedvezmeny(self):

        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "SELECT COALESCE(MAX(kedvezmeny_szazalek), 0) FROM idoszakos_ajanlat "
                    "WHERE kezdete <= CURRENT_DATE AND vege >= CURRENT_DATE"
                )
                return float(kurzor.fetchone()[0])
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen kedvezmény-lekérdezés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

    # 9. Felhasználók
    def felhasznalok_szama(self):
        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute("SELECT COUNT(*) FROM felhasznalo")
                return kurzor.fetchone()[0]
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen felhasználó-lekérdezés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

    def felhasznalo_lekerdez(self, nev):

        try:
            with self.kapcsolat.cursor() as kurzor:
                kurzor.execute(
                    "SELECT jelszo_hash, jogosultsag FROM felhasznalo WHERE felhasznalonev = %s",
                    (nev,)
                )
                return kurzor.fetchone()
        except psycopg2.Error as e:
            naplo.error(f"Sikertelen felhasználó-lekérdezés: {e}")
            raise AdatbazisHiba(f"Adatbázis-hiba: {e}")

    def felhasznalo_hozzaad(self, nev, hash_szoveg, jogosultsag):
        self._vegrehajt(
            "INSERT INTO felhasznalo (felhasznalonev, jelszo_hash, jogosultsag) VALUES (%s, %s, %s)",
            (nev, hash_szoveg, jogosultsag)
        )