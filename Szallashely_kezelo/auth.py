import hashlib
import random

# 9. Felhasználói jogosultságkezelés

def jelszo_hash(jelszo, veletlen_szoveg=None):

    if veletlen_szoveg is None:
        veletlen_szoveg = ""
        for i in range(16):
            veletlen_szoveg += random.choice("abcdefghijklmnopqrstuvwxyz0123456789")
    h = hashlib.sha256((veletlen_szoveg + jelszo).encode("utf-8")).hexdigest()
    return veletlen_szoveg + "$" + h


def jelszo_ellenoriz(jelszo, tarolt):

    veletlen_szoveg = tarolt.split("$")[0]
    return jelszo_hash(jelszo, veletlen_szoveg) == tarolt

