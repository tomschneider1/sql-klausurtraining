UPDATE accounts SET balance = 425 WHERE id = 1;
UPDATE accounts SET balance = 136 WHERE id = 2;
INSERT INTO publishers VALUES (11,'Leseinsel','Bremen'), (12,'Neues Papier','Hamburg'), (13,'Westufer','Stuttgart');
INSERT INTO languages VALUES (6,'Italienisch');
INSERT INTO categories VALUES (7,'Radfahren',4), (8,'Archive',NULL), (9,'Analyse',2);
INSERT INTO authors VALUES (8,'Lina Ceylan',1983), (9,'Elias Hahn',1993), (10,'Leseinsel',1987);
INSERT INTO books VALUES
    (21,'Programmieren mit SQL',NULL,2020,25.00,11,1,2),
    (22,'Paket für Python',NULL,2024,25.00,11,1,3),
    (23,'SQL and Indexes',NULL,2025,44.00,12,2,2),
    (24,'Datenbank-Praxis',NULL,2025,45.00,NULL,1,2),
    (25,'Verlorene Wege',NULL,NULL,10.00,12,NULL,5),
    (26,'Routen am Wasser',NULL,2019,19.00,13,1,7),
    (27,'SQL am Abend',NULL,2024,30.00,13,1,2),
    (28,'Linux at Work',NULL,2025,40.00,2,2,3),
    (29,'Python für Daten',NULL,2025,25.00,2,1,3),
    (30,'Ruinen und Spuren',NULL,2019,19.90,13,1,6),
    (31,'Daten lesen',NULL,2026,48.00,12,1,9),
    (32,'Abfragen und Indizes',NULL,2025,44.00,12,1,2);
INSERT INTO written_by VALUES (21,8),(22,3),(23,1),(23,8),(24,8),(24,9),
    (25,9),(26,5),(27,1),(28,2),(28,4),(29,3),(30,6),(31,8);
