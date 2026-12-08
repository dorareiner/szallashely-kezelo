from models import Cim, Szallashely, Szalloda, Panzio, Camping

# Kizárólag Szálláshely objektumokat tároló, egyedi azonosítókat biztosító lista
class SzallashelyLista(list):

    def __init__(self, elemek=(), db=None):
        super().__init__()
        self.db = db
        self.extend(elemek)

    #Ellenőrzés, minden hozzáadás során ellenőri
    def _ellenoriz(self, elem):
        """Típus és azonosító-egyediség ellenőrzése."""
        if not isinstance(elem, Szallashely):
            raise TypeError("A listába csak Szallashely típusú objektum kerülhet.")
        for meglevo in self:
            if meglevo.azonosito == elem.azonosito:
                raise ValueError(f"Már létezik szálláshely ezzel az azonosítóval: {elem.azonosito}")

    # A beépített list metódusainak testreszabása
    def append(self, elem):
        self._ellenoriz(elem)
        super().append(elem)

    def insert(self, index, elem):
        self._ellenoriz(elem)
        super().insert(index, elem)

    def extend(self, elemek):
        for elem in elemek:
            self.append(elem)

    # Alkalmazás-specifikus funkciók
    def hozzaad(self, szallashely):
        """Ellenőrzés, mentés az adatbázisba, majd hozzáadás a listához."""
        self._ellenoriz(szallashely)
        if self.db is not None:
            self.db.hozzaad(szallashely)
        self.append(szallashely)

    # Azonosoító alapján keres
    def keres(self, azonosito):

        for sz in self:
            if sz.azonosito == azonosito:
                return sz
        return None

    def szures(self, feltetel):

        talalatok = SzallashelyLista()
        for sz in self:
            if feltetel(sz):
                talalatok.append(sz)
        return talalatok

    # Azonosító alapján töröl
    def torol(self, azonosito):

        sz = self.keres(azonosito)
        if sz is None:
            raise ValueError(f"Az azonosító nem létezik: {azonosito}")
        if self.db is not None:
            self.db.torol(azonosito)
        self.remove(sz)
        return sz

    def modosit(self, azonosito, fajta=None, iranyitoszam=None, varos=None, utca=None,
                hazszam=None, alap_ar=None, csillagok=None,
                wellness=None, reggeli=None, vizparti=None):

        sz = self.keres(azonosito)
        if sz is None:
            raise ValueError(f"Az azonosító nem létezik: {azonosito}")

        # Ahol nem kaptunk új értéket, marad a régi
        if fajta is None:
            fajta = sz.fajta
        if iranyitoszam is None:
            iranyitoszam = sz.cim.iranyitoszam
        if varos is None:
            varos = sz.cim.varos
        if utca is None:
            utca = sz.cim.utca
        if hazszam is None:
            hazszam = sz.cim.hazszam

        uj_cim = Cim(iranyitoszam, varos, utca, hazszam)

        if isinstance(sz, Camping):
            if alap_ar is not None or csillagok is not None:
                raise ValueError("Az alap szobaár és a csillagok száma csak szállodánál és panziónál módosítható.")
            if wellness is not None:
                raise ValueError("A wellness csak szállodánál módosítható.")
            if reggeli is not None:
                raise ValueError("A reggeli csak panziónál módosítható.")
            if vizparti is None:
                vizparti = sz.vizparti
            uj = Camping(sz.azonosito, fajta, uj_cim, vizparti)

        else:
            # Szálloda vagy panzió
            if vizparti is not None:
                raise ValueError("A vízparti csak campingnél módosítható.")
            if alap_ar is None:
                alap_ar = sz.alap_ar
            if csillagok is None:
                csillagok = sz.csillagok

            if isinstance(sz, Szalloda):
                if reggeli is not None:
                    raise ValueError("A reggeli csak panziónál módosítható.")
                if wellness is None:
                    wellness = sz.wellness
                uj = Szalloda(sz.azonosito, fajta, uj_cim, alap_ar, csillagok, wellness)
            else:
                if wellness is not None:
                    raise ValueError("A wellness csak szállodánál módosítható.")
                if reggeli is None:
                    reggeli = sz.reggeli
                uj = Panzio(sz.azonosito, fajta, uj_cim, alap_ar, csillagok, reggeli)

        # Ha minden érvényes volt
        if self.db is not None:
            self.db.modosit(uj)
        index = self.index(sz)
        self[index] = uj
        return uj

    # Összes tárolt szálláshely kiírása
    def listaz(self):
        if not self:
            print("Nincs tárolt szálláshely.")
        for sz in self:
            print(sz)