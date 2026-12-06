CREATE TABLE publishers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(60) NOT NULL
);
CREATE TABLE languages (
    id INTEGER PRIMARY KEY,
    name VARCHAR(40) NOT NULL UNIQUE
);
CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    parent_id INTEGER REFERENCES categories(id)
);
CREATE TABLE authors (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    birth_year INTEGER
);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    subtitle VARCHAR(150),
    publ_year INTEGER,
    price DECIMAL(6,2) NOT NULL,
    publisher_id INTEGER REFERENCES publishers(id),
    language_id INTEGER REFERENCES languages(id),
    category_id INTEGER REFERENCES categories(id)
);
CREATE TABLE written_by (
    book_id INTEGER NOT NULL REFERENCES books(id),
    author_id INTEGER NOT NULL REFERENCES authors(id),
    PRIMARY KEY (book_id, author_id)
);
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    balance DECIMAL(8,2) NOT NULL
);

INSERT INTO publishers VALUES
    (1,'Nordstern','Hamburg'), (2,'Campusblatt','Stuttgart'),
    (3,'Zeilenwerk','Hamburg'), (4,'Bergdruck','Freiburg'),
    (5,'Tintenfisch','Köln'), (6,'Papierhafen','Stuttgart');
INSERT INTO languages VALUES (1,'Deutsch'), (2,'Englisch'), (3,'Französisch'), (4,'Spanisch');
INSERT INTO categories VALUES (1,'Informatik',NULL), (2,'Datenbanken',1),
    (3,'Programmierung',1), (4,'Reisen',NULL), (5,'Wandern',4), (6,'Geschichte',NULL);
INSERT INTO authors VALUES (1,'Mira Vogel',1988), (2,'Noah Brandt',1979),
    (3,'Lea Winter',1992), (4,'Amir Keller',1985), (5,'Eva Marin',NULL), (6,'Jona Hart',1990);
INSERT INTO books VALUES
    (1,'SQL im Alltag','Abfragen Schritt für Schritt',2022,29.90,1,1,2),
    (2,'Python in Projekten',NULL,2023,34.90,2,1,3),
    (3,'Learning SQL','A hands-on guide',2024,42.00,1,2,2),
    (4,'Wandern im Süden','25 Touren',2021,19.90,4,1,5),
    (5,'Data Modeling',NULL,2023,39.00,3,2,2),
    (6,'Les Alpes',NULL,2020,21.00,5,3,4),
    (7,'SQL für Einsteiger',NULL,2024,24.90,2,1,2),
    (8,'Linux kompakt',NULL,2022,22.00,3,1,3),
    (9,'Spuren der Stadt',NULL,2023,18.00,4,NULL,6),
    (10,'Projekt SQL','Queries in practice',2024,29.90,NULL,2,2),
    (11,'Kleine Alpenroute',NULL,NULL,15.00,4,1,5),
    (12,'Practical Linux',NULL,2025,36.00,2,2,3),
    (13,'SQL-Archiv',NULL,2019,14.00,5,1,2),
    (14,'Python unterwegs',NULL,2025,23.00,2,1,3),
    (15,'Stadt ohne Karte',NULL,2024,19.90,NULL,NULL,4);
INSERT INTO written_by VALUES
    (1,1),(1,2),(2,3),(3,1),(3,4),(4,5),(5,4),(6,5),(7,1),
    (8,2),(9,6),(10,4),(11,5),(12,3),(12,4),(13,2),(14,3);
INSERT INTO accounts VALUES (1,'Nordstern',240.00), (2,'Campusblatt',85.00), (3,'Zeilenwerk',310.00);
