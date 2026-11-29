-- 052: kelime basina azami sayfa. Varsayilan 3, ust sinir 10.
ALTER TABLE keyword
  ADD COLUMN azami_sayfa TINYINT UNSIGNED NOT NULL DEFAULT 3 AFTER mobil;
