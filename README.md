# Szálláshely-kezelő Rendszer (Accommodation Management System)

Egy Python és PostgreSQL alapú, Docker-támogatással ellátott szálláshely-kezelő és nyilvántartó alkalmazás, amely képzési projektfeladatként készült. A rendszer célja a szálláshelyek adatainak strukturált tárolása, a felhasználói hitelesítés és az adatbázis-műveletek biztonságos kezelése.

*(English summary below)*

---

## Főbb funkciók
* **Felhasználókezelés és hitelesítés (`auth.py`)**: Regisztráció, bejelentkezés és jogosultságkezelés.
* **Szálláshelyek kezelése (`szallashely_lista.py`, `models.py`)**: Szálláshelyek listázása, szűrése és adatainak nyilvántartása.
* **Relációs adatbázis-kezelés (`database.py`, `schema.sql`)**: PostgreSQL adatbázis-kapcsolat és előre definiált táblaszerkezet.
* **Rendszernaplózás (`logger_setup.py`)**: Az alkalmazás működésének és az esetleges hibáknak a követése naplófájlba (`app.log`).

## Használt technológiák
* **Nyelv**: Python 3
* **Adatbázis**: PostgreSQL (`psycopg2-binary`)
* **Konténerizáció**: Docker & Docker Compose (PostgreSQL + pgAdmin)

## Projektstruktúra
* `main.py` – Az alkalmazás belépési pontja és fő vezérlése.
* `auth.py` – Hitelesítési és felhasználókezelési logika.
* `database.py` – Adatbázis-kapcsolat kezelése és lekérdezések futtatása.
* `models.py` – Adatmodellek és struktúrák definíciója.
* `szallashely_lista.py` – A szálláshelyekkel kapcsolatos üzleti logika és műveletek.
* `logger_setup.py` – A naplózási rendszer konfigurációja.
* `docker-compose.yml` – Konténerizált adatbázis- és pgAdmin-környezet beállításai.
* `requirements.txt` – A projekt futtatásához szükséges Python csomagok.

## Telepítés és futtatás

### 1. Előfeltételek
* Telepített **Python 3.x**
* Telepített **Docker** és **Docker Compose**

### 2. Repozitórium klónozása
```bash
git clone <https://github.com/dorareiner/szallashely-kezelo.git>
cd szallashely-kezelo
```

### 3. Adatbázis indítása Dockerrel
Indítsd el a PostgreSQL adatbázist és a pgAdmin felületet a háttérben:
```bash
docker-compose up -d
```
*(Amennyiben szükséges, futtasd a `schema_sql` fájlban található SQL parancsokat a táblák létrehozásához.)*

### 4. Virtuális környezet és függőségek telepítése
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 5. Alkalmazás indítása
```bash
python main.py
```

---

## English Summary
**Accommodation Management System** – A backend-focused training project built with **Python**, **PostgreSQL** (`psycopg2`), and **Docker**. It implements user authentication (`auth.py`), database modeling and management (`database.py`, `models.py`), accommodation listing operations (`szallashely_lista.py`), and structured application logging (`logger_setup.py`). Note: The codebase, comments, and UI prompts are written in Hungarian as part of a local training curriculum.