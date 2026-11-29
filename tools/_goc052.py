"""052 migrationini uygular; kolon varsa dokunmaz."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pymysql

from worker import ayar

SORGU = ("ALTER TABLE keyword ADD COLUMN azami_sayfa "
         "TINYINT UNSIGNED NOT NULL DEFAULT 3 AFTER mobil")
b = pymysql.connect(
    host=ayar.oku("MYSQL_HOST", "127.0.0.1"),
    port=int(ayar.oku("MYSQL_PORT", "3306")),
    user=ayar.oku("MYSQL_USER", "request"),
    password=ayar.oku("MYSQL_PASSWORD"),
    database=ayar.oku("MYSQL_DATABASE", "unique_request_bot"),
    charset="utf8mb4", autocommit=True,
)
try:
    with b.cursor() as i:
        i.execute("SHOW COLUMNS FROM keyword LIKE 'azami_sayfa'")
        if i.fetchone():
            print("kolon zaten var")
        else:
            i.execute(SORGU)
            print("kolon eklendi")
        i.execute("SELECT id, text, azami_sayfa FROM keyword")
        for satir in i.fetchall():
            print(satir)
finally:
    b.close()
