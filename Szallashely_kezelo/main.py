from models import Cim, EpitettSzallashely, Szalloda, Panzio, Camping, FAJTAK, Foglalas,Szallashely, Ajanlat
from szallashely_lista import SzallashelyLista
from database import Adatbazis, AdatbazisHiba
from logger_setup import naplo
from datetime import date
from auth import jelszo_hash, jelszo_ellenoriz

# 12. Szűrési lehetőség, szótárban a szabályok, itt tudom kiegészíteni további szűrési feltételekkel, alább a szures_menu kódja
SZURESEK = {
    "1": ("Azonosító", lambda sz, ertek: sz.azonosito == ertek),
    "2": ("Fajta",     lambda sz, ertek: sz.fajta == ertek),
}

# 13. Rendezési lehetőség, szótárban a szabályok, szintén itt tudom kiegészíteni további rendezési feltételekkel
RENDEZESEK = {
    "1": ("Azonosító", lambda sz: sz.azonosito),
    "2": ("Fajta",     lambda sz: sz.fajta),
}

# 9. Felhasználói jogosultságkezelés, ezeket a menüpontokat látja a sima felhasználó
FELHASZNALO_MENU = ("1", "5", "6", "7", "8", "11", "0")


# Bekérő segédfüggvények
def szoveg_beker(kerdes):
    return input(kerdes).strip()


def egesz_beker(kerdes):
    szoveg = input(kerdes).strip()
    try:
        return int(szoveg)
    except ValueError:
        raise ValueError(f"A(z) '{szoveg}' nem egész szám.")


def szam_beker(kerdes):
    szoveg = input(kerdes).strip().replace(",", ".")
    try:
        return float(szoveg)
    except ValueError:
        raise ValueError(f"A(z) '{szoveg}' nem szám.")


def igen_nem_beker(kerdes):
    valasz = input(kerdes + " (i/n): ").strip().lower()
    return valasz == "i"


# Enter esetén None, a felhasználó tovább tud lépni, nem változik az érték
def szoveg_vagy_none(kerdes):
    szoveg = input(kerdes + " (Enter = marad): ").strip()
    if szoveg == "":
        return None
    return szoveg


def egesz_vagy_none(kerdes):
    szoveg = input(kerdes + " (Enter = marad): ").strip()
    if szoveg == "":
        return None
    try:
        return int(szoveg)
    except ValueError:
        raise ValueError(f"A(z) '{szoveg}' nem egész szám.")


def szam_vagy_none(kerdes):
    szoveg = input(kerdes + " (Enter = marad): ").strip().replace(",", ".")
    if szoveg == "":
        return None
    try:
        return float(szoveg)
    except ValueError:
        raise ValueError(f"A(z) '{szoveg}' nem szám.")


def igen_nem_vagy_none(kerdes):
    valasz = input(kerdes + " (i/n, Enter = marad): ").strip().lower()
    if valasz == "":
        return None
    return valasz == "i"

def datum_beker(kerdes):
    szoveg = input(kerdes + " (ÉÉÉÉ-HH-NN): ").strip()
    reszek = szoveg.split("-")
    if len(reszek) != 3:
        raise ValueError(f"A(z) '{szoveg}' nem érvényes dátum (formátum: 2026-12-24).")
    try:
        return date(int(reszek[0]), int(reszek[1]), int(reszek[2]))
    except ValueError:
        raise ValueError(f"A(z) '{szoveg}' nem érvényes dátum (formátum: 2026-12-24).")

# Menüpontok

# 4. Új szálláshelyek kezelése
def uj_szallashely(lista):
    print("\n--- Új szálláshely felvitele ---")
    print("Típus: 1 - Szálloda, 2 - Panzió, 3 - Camping")
    tipus = szoveg_beker("Választás: ")
    if tipus not in ("1", "2", "3"):
        raise ValueError("A típus csak 1, 2 vagy 3 lehet.")

    azonosito = szoveg_beker("Azonosító (pontosan 8 karakter): ")
    print("Fajták:", ", ".join(FAJTAK))
    fajta = szoveg_beker("Fajta: ")

    iranyitoszam = egesz_beker("Irányítószám (1000-9999): ")
    varos = szoveg_beker("Város: ")
    utca = szoveg_beker("Utca: ")
    hazszam = szoveg_beker("Házszám: ")
    cim = Cim(iranyitoszam, varos, utca, hazszam)

    if tipus == "1":
        alap_ar = szam_beker("Alap szobaár egy éjszakára: ")
        csillagok = egesz_beker("Csillagok száma (1-5): ")
        wellness = igen_nem_beker("Van wellness?")
        sz = Szalloda(azonosito, fajta, cim, alap_ar, csillagok, wellness)
    elif tipus == "2":
        alap_ar = szam_beker("Alap szobaár egy éjszakára: ")
        csillagok = egesz_beker("Csillagok száma (1-5): ")
        reggeli = igen_nem_beker("Van reggeli?")
        sz = Panzio(azonosito, fajta, cim, alap_ar, csillagok, reggeli)
    else:
        vizparti = igen_nem_beker("Vízparti?")
        sz = Camping(azonosito, fajta, cim, vizparti)

    lista.hozzaad(sz)
    naplo.info(f"Új szálláshely felvéve: {sz.azonosito}")
    print("A szálláshely sikeresen elmentve.")


# 5. Szálláshelyek módosítása, Enter esetén változatlan marad az érték
def modosit_szallashely(lista):
    print("\n--- Szálláshely módosítása ---")
    azonosito = szoveg_beker("A módosítandó szálláshely azonosítója: ")
    sz = lista.keres(azonosito)
    if sz is None:
        raise ValueError(f"Az azonosító nem létezik: {azonosito}")

    print("Jelenlegi adatok:", sz)
    print("Hagyd üresen (Enter) azt a mezőt, amit nem akarsz változtatni.")

    fajta = szoveg_vagy_none("Új fajta " + str(FAJTAK))
    iranyitoszam = egesz_vagy_none("Új irányítószám")
    varos = szoveg_vagy_none("Új város")
    utca = szoveg_vagy_none("Új utca")
    hazszam = szoveg_vagy_none("Új házszám")

    alap_ar = None
    csillagok = None
    wellness = None
    reggeli = None
    vizparti = None

    if isinstance(sz, EpitettSzallashely):
        alap_ar = szam_vagy_none("Új alap szobaár")
        csillagok = egesz_vagy_none("Új csillagszám")
    if isinstance(sz, Szalloda):
        wellness = igen_nem_vagy_none("Van wellness?")
    elif isinstance(sz, Panzio):
        reggeli = igen_nem_vagy_none("Van reggeli?")
    elif isinstance(sz, Camping):
        vizparti = igen_nem_vagy_none("Vízparti?")

    uj = lista.modosit(azonosito, fajta=fajta, iranyitoszam=iranyitoszam, varos=varos,
                       utca=utca, hazszam=hazszam, alap_ar=alap_ar, csillagok=csillagok,
                       wellness=wellness, reggeli=reggeli, vizparti=vizparti)
    naplo.info(f"Szálláshely módosítva: {azonosito}")
    print("A módosítás sikeres:", uj)

# 10. Szálláshelyek törlése
def torol_szallashely(lista):
    print("\n--- Szálláshely törlése ---")
    azonosito = szoveg_beker("A törlendő szálláshely azonosítója: ")
    sz = lista.keres(azonosito)
    if sz is None:
        raise ValueError(f"Az azonosító nem létezik: {azonosito}")

    print(sz)
    if igen_nem_beker("Biztosan törölni szeretnéd?"):
        lista.torol(azonosito)
        naplo.info(f"Szálláshely törölve: {azonosito}")
        print("A szálláshely törölve.")
    else:
        print("A törlés megszakítva.")

# 11. Épített szálláshelyek adatainak részletes megjelenítése
def reszletes_adatlap(lista):
    print("\n--- Épített szálláshely adatlapja ---")
    azonosito = szoveg_beker("Szálláshely azonosítója: ")
    sz = lista.keres(azonosito)
    if sz is None:
        raise ValueError(f"Az azonosító nem létezik: {azonosito}")
    if not isinstance(sz, EpitettSzallashely):
        raise ValueError("Részletes adatlap csak szállodához és panzióhoz érhető el.")

    print(f"Azonosító:     {sz.azonosito}")
    print(f"Típus:         {sz.tipus}")
    print(f"Fajta:         {sz.fajta}")
    print(f"Cím:           {sz.cim}")
    print(f"Alap szobaár:  {sz.alap_ar:,.0f} Ft")
    print(f"Csillagok:     {sz.csillagok}")
    if isinstance(sz, Szalloda):
        print(f"Wellness:      {'van' if sz.wellness else 'nincs'}")
    else:
        print(f"Reggeli:       {'van' if sz.reggeli else 'nincs'}")
    print(f"Aktuális ár:   {sz.aktualis_ar():,.0f} Ft")
    print(f"Akciós ár:     {sz.akcios_ar():,.0f} Ft")

# 3. Statisztikák készítése
def statisztika(lista):
    print("\n--- Statisztikák ---")
    if not lista:
        print("Nincs tárolt szálláshely.")
        return

    # 1. Hány szálláshely található típusonként
    darab = {}
    for sz in lista:
        if sz.tipus in darab:
            darab[sz.tipus] += 1
        else:
            darab[sz.tipus] = 1

    print(f"\n{'Típus':<15}{'Darab':>6}")
    print("-" * 21)
    for tipus, db in darab.items():
        print(f"{tipus:<15}{db:>6}")

    # 2. Átlagos szobaár épített szálláshelyek esetén
    osszeg = 0
    szamlalo = 0
    for sz in lista:
        if isinstance(sz, EpitettSzallashely):
            osszeg += sz.alap_ar
            szamlalo += 1

    if szamlalo > 0:
        print(f"\nÁtlagos alap szobaár (épített): {osszeg / szamlalo:,.0f} Ft")
    else:
        print("\nNincs épített szálláshely, az átlagár nem számolható.")

    # 3. Leggyakoribb szálláshely típus
    leggyakoribb = max(darab, key=darab.get)
    print(f"Leggyakoribb típus: {leggyakoribb} ({darab[leggyakoribb]} db)")

    # 4. Adott városban található szálláshelyek száma
    varos = szoveg_beker("\nMelyik városban keresed a szálláshelyeket? ")
    talalat = 0
    for sz in lista:
        if sz.cim.varos.lower() == varos.lower():
            talalat += 1
    print(f"{varos}: {talalat} szálláshely")

# 12. Szűrési lehetőség
def szures_menu(lista):
    print("\n--- Szűrés ---")

    for kulcs, (nev, fuggveny) in SZURESEK.items():
        print(kulcs, "-", nev)

    valasztas = szoveg_beker("Melyik szempont szerint? (szám): ")
    if valasztas not in SZURESEK:
        raise ValueError("Nincs ilyen szűrési lehetőség.")

    nev, fuggveny = SZURESEK[valasztas]
    ertek = szoveg_beker(f"{nev}: ")

    talalatok = lista.szures(lambda sz: fuggveny(sz, ertek))
    print(f"\nTalálatok száma: {len(talalatok)}")
    talalatok.listaz()

# 13. Rendezési lehetőség
def rendezes_menu(lista):
    print("\n--- Rendezés ---")

    for kulcs, (nev, kulcs_fuggveny) in RENDEZESEK.items():
        print(kulcs, "-", nev)

    valasztas = szoveg_beker("Melyik szempont szerint? (szám): ")
    if valasztas not in RENDEZESEK:
        raise ValueError("Nincs ilyen rendezési lehetőség.")

    nev, kulcs_fuggveny = RENDEZESEK[valasztas]
    rendezett = sorted(lista, key=kulcs_fuggveny)

    for sz in rendezett:
        print(sz)


# 7. Foglalási rendszer
def uj_foglalas(lista, db):
    print("\n--- Új foglalás ---")
    azonosito = szoveg_beker("Szálláshely azonosítója: ")
    if lista.keres(azonosito) is None:
        raise ValueError(f"Az azonosító nem létezik: {azonosito}")

    nev = szoveg_beker("Foglaló neve: ")
    telefon = szoveg_beker("Telefonszám: ")
    email = szoveg_beker("E-mail cím: ")
    kezdete = datum_beker("Foglalás kezdete")
    vege = datum_beker("Foglalás vége")

    f = Foglalas(azonosito, nev, telefon, email, kezdete, vege)

    if not db.szabad_e(azonosito, kezdete, vege):
        raise ValueError("A szálláshely a megadott időszakban nem elérhető.")

    db.foglalas_hozzaad(f)
    naplo.info(f"Új foglalás: #{f.id} ({azonosito}, {kezdete} - {vege})")
    print("A foglalás elmentve:", f)


def foglalas_torles(db):
    print("\n--- Foglalás törlése ---")
    id = egesz_beker("A törlendő foglalás azonosítója (szám): ")
    if igen_nem_beker("Biztosan törölni szeretnéd?"):
        db.foglalas_torol(id)
        naplo.info(f"Foglalás törölve: #{id}")
        print("A foglalás törölve.")
    else:
        print("A törlés megszakítva.")


def foglalasok_listazasa(db):
    print("\n--- Foglalások listázása időszak szerint ---")
    tol = datum_beker("Időszak kezdete")
    ig = datum_beker("Időszak vége")
    if ig < tol:
        raise ValueError("Az időszak vége nem lehet a kezdete előtt.")

    talalatok = db.foglalasok(tol, ig)
    if not talalatok:
        print("Ebben az időszakban nincs foglalás.")
    for f in talalatok:
        print(f)

# 8. Időszakos ajánlatok
def kedvezmeny_frissit(db):
    """Beállítja az osztályszintű kedvezményt az adatbázis alapján."""
    Szallashely.kedvezmeny = db.aktualis_kedvezmeny()


def uj_ajanlat(db):
    print("\n--- Új időszakos ajánlat ---")
    szazalek = szam_beker("Kedvezmény (%): ")
    kezdete = datum_beker("Érvényesség kezdete")
    vege = datum_beker("Érvényesség vége")

    a = Ajanlat(szazalek, kezdete, vege)
    db.ajanlat_hozzaad(a)
    kedvezmeny_frissit(db)
    naplo.info(f"Új ajánlat: #{a.id} ({szazalek}%, {kezdete} - {vege})")
    print("Az ajánlat elmentve:", a)


def ajanlat_torles(db):
    print("\n--- Ajánlat törlése ---")
    id = egesz_beker("A törlendő ajánlat azonosítója (szám): ")
    if igen_nem_beker("Biztosan törölni szeretnéd?"):
        db.ajanlat_torol(id)
        kedvezmeny_frissit(db)
        naplo.info(f"Ajánlat törölve: #{id}")
        print("Az ajánlat törölve.")
    else:
        print("A törlés megszakítva.")


def ajanlatok_listazasa(db):
    print("\n--- Ajánlatok ---")
    ajanlatok = db.ajanlatok()
    if not ajanlatok:
        print("Nincs rögzített ajánlat.")
    for a in ajanlatok:
        print(a)



def elso_admin(db):
    """Ha még nincs felhasználó, az első indításkor létrehozunk egy admint."""
    print("\n--- Első indítás: admin felhasználó létrehozása ---")
    nev = szoveg_beker("Admin felhasználónév: ")
    jelszo = szoveg_beker("Admin jelszó (legalább 4 karakter): ")
    if nev == "" or len(jelszo) < 4:
        raise ValueError("A név nem lehet üres, a jelszó legalább 4 karakter legyen.")
    db.felhasznalo_hozzaad(nev, jelszo_hash(jelszo), "admin")
    naplo.info(f"Első admin létrehozva: {nev}")
    print("Az admin létrejött.")

# 9. Felhasználói jogosultságkezelés
def bejelentkezes(db):
    """Három próbálkozás."""
    print("\n--- Bejelentkezés ---")
    for probalkozas in range(3):
        nev = szoveg_beker("Felhasználónév: ")
        jelszo = szoveg_beker("Jelszó: ")
        adat = db.felhasznalo_lekerdez(nev)
        if adat is not None and jelszo_ellenoriz(jelszo, adat[0]):
            naplo.info(f"Sikeres bejelentkezés: {nev} ({adat[1]})")
            return nev, adat[1]
        print("Hibás felhasználónév vagy jelszó.")
        naplo.warning(f"Sikertelen bejelentkezés: {nev}")
    return None


def uj_felhasznalo(db):
    print("\n--- Új felhasználó felvétele ---")
    nev = szoveg_beker("Felhasználónév: ")
    if nev == "":
        raise ValueError("A felhasználónév nem lehet üres.")
    if db.felhasznalo_lekerdez(nev) is not None:
        raise ValueError(f"Már létezik ilyen felhasználó: {nev}")
    jelszo = szoveg_beker("Jelszó (legalább 4 karakter): ")
    if len(jelszo) < 4:
        raise ValueError("A jelszó legalább 4 karakter legyen.")
    jog = szoveg_beker("Jogosultság (admin / felhasznalo): ")
    if jog not in ("admin", "felhasznalo"):
        raise ValueError("A jogosultság csak 'admin' vagy 'felhasznalo' lehet.")

    db.felhasznalo_hozzaad(nev, jelszo_hash(jelszo), jog)
    naplo.info(f"Új felhasználó: {nev} ({jog})")
    print("A felhasználó elmentve.")


# Főprogram
def menu_kiir(jog):
    print("\n===== SZÁLLÁSHELY-KEZELŐ =====")
    print("1 - Szálláshelyek listázása")
    if jog == "admin":
        print("2 - Új szálláshely felvitele")
        print("3 - Szálláshely módosítása")
        print("4 - Szálláshely törlése")
    print("5 - Épített szálláshely részletes adatlapja")
    print("6 - Statisztikák")
    print("7 - Szűrés")
    print("8 - Rendezés")
    if jog == "admin":
        print("9 - Új foglalás")
        print("10 - Foglalás törlése")
    print("11 - Foglalások listázása")
    if jog == "admin":
        print("12 - Új időszakos ajánlat")
        print("13 - Ajánlat törlése")
        print("14 - Ajánlatok listázása")
        print("15 - Új felhasználó felvétele")
    print("0 - Kilépés")

def main():
    naplo.info("A program elindult.")

    try:
        db = Adatbazis()
        lista = SzallashelyLista(db.betolt(), db)
        kedvezmeny_frissit(db)
        if db.felhasznalok_szama() == 0:
            elso_admin(db)
        felhasznalo = bejelentkezes(db)
    except AdatbazisHiba as e:
        print("Hiba:", e)
        naplo.info("A program leállt (az adatbázis nem érhető el).")
        return
    except ValueError as e:
        print("Hiba:", e)
        naplo.warning(f"Helytelen bemenet: {e}")
        naplo.info("A program leállt.")
        return

    if felhasznalo is None:
        print("Háromszor hibás belépés, a program leáll.")
        db.bezar()
        naplo.info("A program leállt (sikertelen bejelentkezés).")
        return

    nev, jog = felhasznalo
    print(f"\nÜdv, {nev}! Jogosultság: {jog}")

    print("\nBetöltött szálláshelyek:")
    lista.listaz()

    while True:
        menu_kiir(jog)
        valasztas = input("Választás: ").strip()

        try:
            if jog != "admin" and valasztas not in FELHASZNALO_MENU:
                raise ValueError("Ehhez a művelethez nincs jogosultságod.")

            if valasztas == "1":
                lista.listaz()
            elif valasztas == "2":
                uj_szallashely(lista)
            elif valasztas == "3":
                modosit_szallashely(lista)
            elif valasztas == "4":
                torol_szallashely(lista)
            elif valasztas == "5":
                reszletes_adatlap(lista)
            elif valasztas == "6":
                statisztika(lista)
            elif valasztas == "7":
                szures_menu(lista)
            elif valasztas == "8":
                rendezes_menu(lista)
            elif valasztas == "9":
                uj_foglalas(lista, db)
            elif valasztas == "10":
                foglalas_torles(db)
            elif valasztas == "11":
                foglalasok_listazasa(db)
            elif valasztas == "12":
                uj_ajanlat(db)
            elif valasztas == "13":
                ajanlat_torles(db)
            elif valasztas == "14":
                ajanlatok_listazasa(db)
            elif valasztas == "15":
                uj_felhasznalo(db)
            elif valasztas == "0":
                if igen_nem_beker("Biztosan ki szeretnél lépni?"):
                    print("Minden módosítás már az adatbázisban van mentve.")
                    break
            else:
                raise ValueError(f"Ismeretlen menüpont: '{valasztas}'")
        except (ValueError, TypeError) as e:
            print("Hiba:", e)
            naplo.warning(f"Helytelen bemenet: {e}")
        except AdatbazisHiba as e:
            print("Adatbázis-hiba:", e)

    db.bezar()
    naplo.info("A program leállt.")
    print("Viszlát!")


if __name__ == "__main__":
    main()