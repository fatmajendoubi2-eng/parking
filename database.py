import sqlite3
from datetime import datetime

DB = "parking.db"
FMT = "%Y-%m-%d %H:%M:%S"
CAPACITE = 30


def init_db():
    con = sqlite3.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS pointages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plaque TEXT NOT NULL,
            entree TEXT NOT NULL,
            sortie TEXT,
            duree TEXT,
            statut TEXT
        )
    """)
    con.commit()
    con.close()


def enregistrer_entree(plaque):
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT id FROM pointages WHERE plaque=? AND sortie IS NULL", (plaque,))
    if cur.fetchone():
        con.close()
        return False, "Véhicule déjà dans le parking"
    now = datetime.now().strftime(FMT)
    cur.execute("INSERT INTO pointages (plaque, entree, statut) VALUES (?,?,?)",
                (plaque, now, "En cours"))
    con.commit()
    con.close()
    return True, f"Entrée enregistrée à {now}"


def enregistrer_sortie(plaque):
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT id, entree FROM pointages WHERE plaque=? AND sortie IS NULL "
                "ORDER BY id DESC LIMIT 1", (plaque,))
    row = cur.fetchone()
    if not row:
        con.close()
        return False, "Aucune entrée trouvée pour cette plaque"
    id_, entree = row
    now = datetime.now()
    duree = now - datetime.strptime(entree, FMT)
    minutes = int(duree.total_seconds() // 60)
    duree_txt = f"{minutes // 60}h {minutes % 60:02d}min"
    cur.execute("UPDATE pointages SET sortie=?, duree=?, statut=? WHERE id=?",
                (now.strftime(FMT), duree_txt, "Terminée", id_))
    con.commit()
    con.close()
    return True, f"Sortie enregistrée. Durée: {duree_txt}"


def historique():
    con = sqlite3.connect(DB)
    rows = con.execute("SELECT id, plaque, entree, sortie, duree, statut "
                       "FROM pointages ORDER BY id DESC").fetchall()
    con.close()
    return rows


def places_occupees():
    con = sqlite3.connect(DB)
    n = con.execute("SELECT COUNT(*) FROM pointages WHERE sortie IS NULL").fetchone()[0]
    con.close()
    return n