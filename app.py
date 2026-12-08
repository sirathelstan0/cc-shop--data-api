from flask import Flask, jsonify, request, send_from_directory
import requests
import random
import re
import os
import time
import json
import sqlite3
import hashlib
import threading
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor, as_completed

app = Flask(__name__)

# ============================================================
# CONFIG
# ============================================================
CC_GEN_API = "https://cc-gen-api.invalidjack0.workers.dev/bin/{bin}/{count}"
BIN_API    = "https://bins.antipublic.cc/bins/{bin}"

# Render ke liye — /data persistent disk, local pe ./data
DATA_DIR = os.environ.get("DATA_DIR", os.path.join(os.path.dirname(__file__), "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "bin_cache.db")

WORKER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/plain, application/json, */*",
}

# ============================================================
# 1000+ NAMES — deterministically assigned
# ============================================================
NAMES = """
Thaddeus Whitmore
Bartholomew Hayes
Cornelius Blackwood
Silas Redford
Ambrose Kensington
Anselm Fairchild
Barnabas Stone
Clement Ashford
Cyprian Lowe
Damian Cross
Erasmus Vale
Fabian Mercer
Gideon Thorne
Ignatius Barrett
Jethro Callahan
Lazarus Grey
Linus Holloway
Malachi Brennan
Nicodemus Reed
Obadiah Frost
Phineas Wilder
Quentin Marsh
Rufus Langley
Silvanus Pierce
Tobias Langford
Urban Sinclair
Valerian Croft
Zebedee Nash
Zephaniah Boone
Alaric Prescott
Benedict Sullivan
Casper Ellington
Desmond Gallagher
Edmund Radcliffe
Felix Monroe
Gregory Dalton
Hugo Pemberton
Isidore Vance
Julius Hartley
Leopold Crawford
Matthias Farrow
Norbert Ellison
Oswald Kincaid
Percival Dunmore
Reginald Holt
Sebastian York
Theodore Briggs
Vincent Carver
Wilfred Stanton
Xavier Lockhart
Absalom Merrick
Alistair Bowen
Augustus Hearst
Basil Whitaker
Cedric Mallory
Claudius Renshaw
Cyril Davenport
Declan Oakes
Dominic Sterling
Edgar Winslow
Elijah Barrow
Emmanuel Crest
Ezekiel Dunbar
Francis Bellamy
Gabriel Stroud
Harold Keating
Humphrey Vale
Isaac Prentiss
Jerome Ashby
Josiah Calloway
Julian Merritt
Lambert Doyle
Laurence Beckett
Marcus Holloway
Martin Whitfield
Nathaniel Crane
Nicholas Ashcombe
Oliver Bancroft
Patrick Rowley
Raphael Sorenson
Reuben Carrington
Roland Fitzgerald
Samson Wheeler
Solomon Drake
Stephen Marlowe
Timothy Hargrove
Titus Beaumont
Valentine Brooks
Walter Granger
Zachariah Poole
Adrian Fairfax
Baldwin Thorpe
Caleb Stanton
Crispin Lockridge
Duncan McBride
Everett Shaw
Frederick Lang
Gilbert Ramsey
Henry Caldwell
Justin Thorne
Noam Goldberg
Eitan Rosenberg
Yosef Ben-Ami
Ariel Shapiro
Moshe Katz
Itai Levi
Lior Mizrahi
Oren Peretz
Ronen Adler
Shai Cohen
Amir Weiss
Avi Feldman
Boaz Stern
Dov Ashkenazi
Erez Barak
Gilad Roth
Ilan Golan
Meir Segal
Nadav Zohar
Omri Dayan
Ran Avraham
Shahar Ben-David
Tal Harel
Uri Shalev
Yair Amar
Ziv Nahum
Asher Koren
Barak Eitan
Eli Talmon
Yaniv Sasson
Yonatan Gilboa
Reuven Margalit
Shimon Barzilai
Yehuda Alon
Nachum Eisenberg
Tzvi Halperin
Mordechai Dvir
Avner Shemesh
Elior Malka
Doron Paz
Hillel Raviv
Yaron Barkan
Zohar Tavor
Amit Ben-Shimon
Eyal Regev
Guy Armoni
Nir Peres
Oded Kaplan
Roi Nissim
Tomer Azoulay
Aviad Bar-Lev
Benzion Friedman
Dvir Cohen
Elad Shtern
Efraim Kessler
Gershon Moyal
Gur Weinberg
Idan Shapira
Ido Bachar
Lior Ben-Haim
Matan Goldfarb
Menachem Begin
Naftali Rothschild
Nitzan Harari
Ofir Levi
Ori Yadin
Oshri Cohen
Peleg Tamir
Rafi Eitan
Rami Gershon
Roee Fuchs
Sagiv Avraham
Shlomo Barak
Shmuel Agnon
Sivan Rahav
Tamir Pardo
Udi Angel
Uri Geller
Yael Arad
Yigal Amir
Yishai Sarid
Yossi Cohen
Zeev Jabotinsky
Zohar Argov
Amos Oz
Avi Dichter
Ben-Gurion
Dan Meridor
Ehud Barak
Eli Yishai
Gideon Sa'ar
Haim Weizman
Itzhak Rabin
Moshe Dayan
Naftali Bennett
Reuven Rivlin
Shimon Peres
Yair Lapid
Yitzhak Shamir
Zalman Shazar
Ivan Volkov
Dmitri Sokolov
Alexei Morozov
Nikolai Petrov
Sergei Kuznetsov
Vladimir Popov
Mikhail Smirnov
Andrei Novikov
Pavel Fedorov
Yuri Mikhailov
Alexander Ivanov
Boris Kozlov
Fyodor Stepanov
Grigori Nikolaev
Igor Orlov
Konstantin Andreev
Leonid Makarov
Maxim Nikitin
Oleg Zaitsev
Pyotr Pavlov
Roman Semenov
Semyon Golubev
Stepan Vinogradov
Vadim Bogdanov
Valery Vorobyov
Vasily Frolov
Viktor Zhukov
Vitaly Komarov
Yakov Belov
Zakhar Lebedev
Artem Tarasov
Denis Belyaev
Egor Gromov
Kirill Saveliev
Matvey Antonov
Timur Isaev
Ruslan Kiselev
Anatoly Baranov
Arkady Kudryavtsev
Gennady Yakovlev
Ilya Sorokin
Lev Tikhomirov
Mstislav Zorin
Rodion Krylov
Svyatoslav Panov
Tikhon Yermolov
Vsevolod Samoylov
Yaroslav Drozdov
Zinovy Gusev
Afanasy Karpov
Anton Abrosimov
Bogdan Chernov
Daniil Ovchinnikov
Eduard Yefimov
Filipp Titov
Gavriil Krupin
German Lazarev
Ignat Ponomarev
Innokenty Danilov
Iosif Kagan
Klim Voroshilov
Lavrenty Beria
Makar Nagibin
Maximilian Voloshin
Miroslav Zhdanov
Nazar Petrenko
Nikita Khrushchev
Oleg Tinkov
Ostap Bender
Platon Lebedev
Potap Kuzmin
Prokhor Chaliapin
Radomir Pavlenko
Ratmir Shishkin
Rostislav Yudin
Samuil Marshak
Saveliy Govorov
Semyon Budyonny
Serafim Tulikov
Spartak Mishulin
Stanislav Govorukhin
Svyatopolk Izyaslavich
Taras Shevchenko
Trofim Lysenko
Varlaam Shalamov
Veniamin Kaverin
Vissarion Belinsky
Vladislav Tretyak
Vlas Chubar
Vsevolod Meyerhold
Yefim Shifrin
Yegor Gaidar
Yemelyan Pugachev
Yeremey Parnov
Yevgeny Yevtushenko
Yulian Semyonov
Zahar Prilepin
Zinovy Gerdt
Zosima Smirnov
Zurab Tsereteli
Alasdair MacLeod
Callum Fraser
Ewan MacDonald
Hamish Campbell
Lachlan Stewart
Malcolm Ross
Niall Cameron
Owen MacIntyre
Rory Sinclair
Stuart Grant
Angus Duncan
Blair Anderson
Douglas MacKenzie
Fionn O'Brien
Declan Murphy
Cillian Kelly
Padraig Byrne
Seamus Doyle
Ronan Walsh
Aidan Fitzpatrick
Cormac McCarthy
Dermot Kavanagh
Eamon Gallagher
Niall Donnelly
Lorcan Kennedy
Oisin Lynch
Fionnuala Brennan
Cian O'Sullivan
Tadhg Ryan
Cathal Moran
Alfonse Dubois
Bertrand Leclerc
Christophe Moreau
Didier Laurent
Etienne Rousseau
Francois Girard
Gaston Beaumont
Henri Fontaine
Jacques Mercier
Laurent Dupont
Marcel Chevalier
Nicolas Lambert
Olivier Bonnet
Pascal Renard
Quentin Delacroix
Remy Marchand
Sebastien Voisin
Thierry Gauthier
Ulysse Carpentier
Vincent Leroy
Wilhelm Fischer
Friedrich Wagner
Heinrich Becker
Johann Hoffmann
Klaus Schäfer
Ludwig Koch
Manfred Bauer
Niklaus Richter
Otto Klein
Peter Wolf
Rainer Schmidt
Siegfried Neumann
Thomas Schwarz
Ulrich Zimmermann
Volker Braun
Wolfgang Krüger
Dieter Hartmann
Eberhard Lange
Gerhard Werner
Helmut Krause
Alessandro Rossi
Benedetto Ricci
Carlo Marino
Dario Greco
Emilio Bruno
Fabrizio Gallo
Giovanni Conti
Lorenzo De Luca
Marco Ferrari
Niccolo Esposito
Orlando Russo
Pietro Bianchi
Raffaele Colombo
Salvatore Romano
Tommaso Moretti
Umberto Ricci
Vincenzo Costa
Antonio Rizzo
Domenico Lombardi
Francesco Barbieri
Alejandro Garcia
Bernardo Lopez
Carlos Martinez
Diego Rodriguez
Eduardo Fernandez
Fernando Gomez
Gonzalo Diaz
Hector Moreno
Ignacio Alvarez
Javier Romero
Luis Navarro
Manuel Torres
Nicolas Ruiz
Oscar Hernandez
Pablo Jimenez
Rafael Molina
Sergio Ortega
Tomas Delgado
Vicente Castro
Andres Vargas
Bjorn Lindqvist
Erik Johansson
Gunnar Andersson
Henrik Nilsson
Ingvar Larsson
Johan Eriksson
Karl Gustafsson
Lars Persson
Magnus Svensson
Nils Berglund
Olof Strand
Per Lindberg
Ragnar Holm
Sigurd Dahl
Torsten Lund
Ulf Ekman
Valdemar Holm
Axel Norberg
Sven Aberg
Oskar Hedlund
Willem De Vries
Pieter Van Dijk
Jan Bakker
Hendrik Visser
Daan Smit
Bram De Boer
Lucas Mulder
Sem De Groot
Finn Bos
Ruben Vos
Cas Van Leeuwen
Ties Brouwer
Joost De Wit
Sven Bakker
Thijs Van Den Berg
Koen Peters
Noud Hendriks
Mees Dekker
Levi Van Dam
Joris Kok
Piotr Kowalski
Jan Nowak
Andrzej Wisniewski
Krzysztof Wojcik
Tomasz Kaminski
Marek Lewandowski
Michal Zielinski
Jakub Szymanski
Lukasz Wozniak
Mateusz Dabrowski
Pawel Kozlowski
Adam Jankowski
Grzegorz Mazur
Dariusz Krawczyk
Radoslaw Piotrowski
Zbigniew Grabowski
Wojciech Nowicki
Sebastian Pawlak
Bartosz Michalski
Damian Krol
Jiri Novak
Petr Svoboda
Jan Dvorak
Martin Cerny
Tomas Prochazka
Lukas Kucera
David Vesely
Jakub Horak
Ondrej Nemec
Pavel Marek
Radek Pospisil
Miroslav Hasek
Zdenek Pokorny
Vojtech Jelinek
Karel Ruzicka
Josef Benes
Antonin Fiala
Bohumil Sedlacek
Vaclav Dolezal
Stanislav Zeman
Stefan Popescu
Andrei Ionescu
Mihai Dumitru
Ion Constantin
Vasile Radu
Nicolae Stan
Gheorghe Matei
Florin Barbu
Bogdan Nistor
Catalin Marin
Lucian Petrescu
Sorin Moldovan
Adrian Popa
Dragos Stoica
Razvan Sandu
Cristian Voicu
Marius Tudor
Emil Dobre
Octavian Lungu
Constantin Serban
Dimitris Papadopoulos
Nikos Georgiou
Yannis Konstantinou
Kostas Dimitriou
Stavros Alexiou
Andreas Petrou
Christos Markou
Panagiotis Vlachos
Spiros Angelopoulos
Theodoros Nikolaou
Vasilis Karas
Giorgos Antoniou
Petros Stavrou
Michalis Economou
Alexandros Rallis
Leonidas Mavros
Stefanos Karras
Ioannis Sarris
Konstantinos Doukas
Athanasios Petrakis
Mehmet Yilmaz
Ahmet Kaya
Mustafa Demir
Ali Celik
Hasan Sahin
Ibrahim Yildiz
Osman Aydin
Yusuf Ozturk
Emre Arslan
Burak Dogan
Kerem Koc
Selim Kurt
Tariq Aslan
Cemal Polat
Baris Erdogan
Deniz Tekin
Eren Kocaman
Hakan Yavuz
Levent Karaca
Murat Ozkan
Reza Hosseini
Amir Tehrani
Cyrus Farahani
Darius Shirazi
Farhad Rezaei
Hassan Moradi
Jamshid Nouri
Kaveh Sadeghi
Mehdi Rahimi
Navid Kazemi
Omid Jafari
Parsa Ahmadi
Ramin Ebrahimi
Saeed Hashemi
Shahin Akbari
Tariq Salimi
Vahid Mousavi
Yashar Ghorbani
Zahir Karimi
Behrouz Naderi
Arjun Sharma
Vikram Patel
Rahul Singh
Amit Kumar
Sanjay Gupta
Rajesh Verma
Deepak Joshi
Manoj Yadav
Anil Mishra
Ravi Pandey
Suresh Tiwari
Naveen Rao
Kiran Nair
Ajay Menon
Vijay Pillai
Rohan Kapoor
Aditya Malhotra
Karan Chopra
Siddharth Bansal
Varun Mehta
Kenji Tanaka
Hiroshi Yamamoto
Takeshi Nakamura
Yuki Kobayashi
Haruto Watanabe
Sota Ito
Ren Takahashi
Daiki Matsumoto
Kaito Inoue
Riku Kimura
Wei Zhang
Ming Chen
Jian Li
Hao Wang
Lei Liu
Jun Zhao
Feng Huang
Tao Zhou
Bo Wu
Chao Xu
Min Sun
Peng Ma
Qiang Hu
Rui Guo
Sheng He
Tian Lin
Xiang Gao
Yong Luo
Zheng Song
Zhi Tang
Min-jun Kim
Ji-hoon Park
Seung-woo Lee
Dong-hyun Choi
Jae-won Jung
Hyun-woo Kang
Sung-min Cho
Tae-yang Yoon
Jin-woo Jang
Seo-jun Lim
Ji-hun Han
Min-seok Oh
Jun-ho Seo
Sang-hoon Shin
Young-ho Kwon
Dae-sung Hwang
Won-jun Ahn
Kyung-soo Song
Byung-ho Yoo
Chang-min Bae
Somchai Prasert
Anan Chaiyaporn
Kittisak Wongthai
Niran Srisai
Pravat Thongchai
Somsak Ratanakul
Wichai Phrom
Arthit Saelim
Chaiwat Boonmee
Ekkachai Suwan
Pongsak Intharat
Surasak Charoen
Thanawat Kijsiri
Weerapong Nakhon
Yutthana Srisuk
Adisak Panyawai
Bundit Chantra
Chatree Pimpa
Decha Sombat
Ekapol Wongsiri
Thabo Nkosi
Sipho Dlamini
Kwame Mensah
Kofi Asante
Chidi Okonkwo
Emeka Nwosu
Tunde Adeyemi
Femi Okafor
Chinedu Eze
Ifeanyi Obi
Olumide Balogun
Adebayo Ogunleye
Segun Adeleke
Kehinde Ajayi
Rotimi Olawale
Bamidele Adesina
Chukwudi Nnamdi
Obinna Ibe
Uchenna Eke
Nnamdi Azikiwe
Omar Benali
Youssef El Amrani
Karim Haddad
Samir Khalil
Rashid Mansour
Tarek Nasser
Walid Farouk
Ziad Saleh
Bassam Hamdan
Fadi Khoury
Gassan Saab
Hisham Barakat
Ibrahim Qasim
Jamal Aziz
Khalil Rahimi
Mahmoud Sharif
Nabil Toufik
Rami Haddad
Said Benjelloun
Yasin Al-Rashid
Liam O'Connor
Noah Sullivan
Ethan Murphy
Mason Kelly
Logan Byrne
Aiden Doyle
Jackson Walsh
Lucas Ryan
Oliver Kennedy
Elijah Lynch
Benjamin McCarthy
James Gallagher
William Donnelly
Henry Brennan
Alexander Fitzpatrick
Daniel Kavanagh
Matthew O'Sullivan
Samuel Moran
Joseph Nolan
David Sheridan
Caleb Montgomery
Isaac Chamberlain
Owen Fitzgerald
Nathan Prescott
Zachary Ashworth
Gabriel Whitfield
Nathaniel Carrington
Dominic Blackwood
Sebastian Fairfax
Theodore Lockhart
Everett Sinclair
Jasper Kingston
Silas Marlow
Atticus Reed
Felix Langston
Leo Whitaker
Miles Davenport
Roman Caldwell
Sawyer Bennett
Weston Hale
Graham Foster
Everett Hayes
Cole Preston
Blake Monroe
Chase Radcliffe
Grant Sterling
Reid Callahan
Wade Holloway
Dean Sutherland
Trent Beaumont
Eliana Brooks
Ariana Fitzgerald
Savannah Whitmore
Amelia Carrington
Isabella Monroe
Mia Davenport
Harper Blackwood
Evelyn Fairfax
Abigail Lockhart
Emily Sinclair
Elizabeth Marlow
Sofia Kingston
Victoria Reed
Natalie Langston
Grace Whitaker
Chloe Caldwell
Penelope Bennett
Layla Hale
Nora Foster
Hazel Hayes
Aurora Preston
Stella Monroe
Violet Radcliffe
Ruby Sterling
Alice Callahan
Clara Holloway
Ivy Sutherland
Rose Beaumont
Lily Whitfield
Daisy Carrington
Maximilian Frost
Constantine Wolfe
Damian Blackthorne
Lucian Ashford
Alistair Grimshaw
Benedict Holloway
Caspian Thorne
Evander Locke
Gideon Sterling
Harrison Croft
Isidore Blackwood
Julian Fairfax
Kingsley Barrett
Leopold Winslow
Montgomery Shaw
Nikolai Petrov
Octavius Reed
Percival Vance
Quentin Ashby
Reginald Thorne
Sebastian Croft
Tobias Merrick
Ulysses Grant
Valentine Cross
Winston Churchill
Xavier Montague
Zachariah Steele
Adrian Blackwood
Baldwin Ashford
Cedric Langley
Dominic Radcliffe
Edmund Fairfax
Frederick Locke
Gregory Thornton
Hugo Sinclair
Alaric Frost
Bartholomew Stone
Cornelius Reed
Desmond Thorne
Everett Blackwood
Finnian O'Malley
Griffin Ashford
Holden Caulfield
Ian MacGregor
Jasper Whitfield
Keiran Doyle
Landon Brooks
Maddox Sterling
Nolan Hayes
Orson Welles
Preston Carver
Quinlan Frost
Rowan Blackwood
Sullivan Reed
Tristan Ashford
Ulric Thorne
Victor Langley
Wyatt Carrington
Xander Fairfax
York Sinclair
Zane Holloway
Adrianne Whitmore
Beatrice Carrington
Cassandra Blackwood
Delilah Fairfax
Evangeline Thorne
Florence Ashford
Genevieve Reed
Helena Sterling
Isadora Frost
Josephine Locke
Katherine Langley
Lillian Carver
Margaret Sinclair
Nadia Holloway
Ophelia Blackwood
Priscilla Fairfax
Rosalind Thorne
Seraphina Reed
Theodora Ashford
Ursula Sterling
Vivienne Frost
Wilhelmina Locke
Yvonne Langley
Zara Carver
Anastasia Sinclair
Bianca Holloway
Celeste Blackwood
Dorothea Fairfax
Eleanora Thorne
Felicity Reed
Gabriella Ashford
Henrietta Sterling
Imogen Frost
Jessamine Locke
Katarina Langley
Luciana Carver
Mirabelle Sinclair
Natalia Holloway
Olympia Blackwood
Philippa Fairfax
Rowena Thorne
Sabrina Reed
Tatiana Ashford
Valeria Sterling
Wren Frost
Yasmine Locke
Zinnia Langley
Arabella Carver
Bryony Sinclair
Cordelia Holloway
Daphne Blackwood
Emmeline Fairfax
Freya Thorne
Gwendolyn Reed
Hyacinth Ashford
Iris Sterling
Juniper Frost
Keziah Locke
Lavinia Langley
Magnus Blackwood
Nikolai Volkov
Osric Thorne
Piers Fairfax
Quintus Reed
Rufus Ashford
Sirius Sterling
Tiberius Frost
Ulric Locke
Vesper Langley
Wolfram Carver
Xenophon Sinclair
Yorick Holloway
Zephyr Blackwood
Alistair Thorne
Brennan Fairfax
Caelan Reed
Darian Ashford
Elric Sterling
Fintan Frost
Garrick Locke
Hadrian Langley
Istvan Carver
Jarek Sinclair
Kieran Holloway
Lorcan Blackwood
Malachy Thorne
Niall Fairfax
Oisin Reed
Padraig Ashford
Quillan Sterling
Ronan Frost
Seamus Locke
Tiernan Langley
Ultan Carver
Viggo Sinclair
Wystan Holloway
Cillian Blackwood
Dermot Thorne
Eamon Fairfax
Fionn Reed
Cormac Ashford
Aidan Sterling
Cathal Frost
Tadhg Locke
Cian Langley
Oisin Carver
Lorcan Sinclair
Niall Holloway
Padraig Blackwood
Azariah Thorne
Balthazar Fairfax
Cassius Reed
Darius Ashford
Evander Sterling
Fabian Frost
Gaius Locke
Horatio Langley
Ignatius Carver
Julius Sinclair
Lucius Holloway
Magnus Blackwood
Nero Thorne
Octavian Fairfax
Pontius Reed
Quintus Ashford
Remus Sterling
Seneca Frost
Titus Locke
Urban Langley
Valerius Carver
Augustus Sinclair
Brutus Holloway
Cicero Blackwood
Decimus Thorne
Emilianus Fairfax
Faustus Reed
Germanicus Ashford
Hadrian Sterling
Julius Frost
Konstantin Locke
Lucius Langley
Marcus Carver
Nerva Sinclair
Octavius Holloway
Publius Blackwood
Quintilian Thorne
Rufus Fairfax
Severus Reed
Trajan Ashford
Ulpius Sterling
Vespasian Frost
Vitellius Locke
Aurelius Langley
Cassian Carver
Dominicus Sinclair
Eleutherius Holloway
Florentius Blackwood
Gratian Thorne
Honorius Fairfax
""".strip().splitlines()

# Clean + dedupe (order preserve)
_seen = set()
NAMES = [n.strip() for n in NAMES if n.strip() and not (n.strip() in _seen or _seen.add(n.strip()))]
print(f"[names] loaded {len(NAMES)} unique names")

# ============================================================
# PRICE LOGIC
# ============================================================
def get_bin_price(bin_number, cvv=None):
    # Agar CVV diya hai to price = $2.XX jahan XX = CVV ke last 2 digit
    if cvv is not None:
        cvv_str = re.sub(r"\D", "", str(cvv))
        if len(cvv_str) >= 2:
            decimal = int(cvv_str[-2:])
        elif len(cvv_str) == 1:
            decimal = int(cvv_str)
        else:
            decimal = 0
        return f"$2.{decimal:02d}"

    # CVV nahi diya to purana BIN-based formula (fallback for /bins route)
    digits = [int(d) for d in str(bin_number) if d.isdigit()]
    if not digits:
        return "$2.00"
    total = sum(digit * (index + 3) for index, digit in enumerate(digits))
    price = 2 + (total % 101) / 100
    return f"${price:.2f}"
# ============================================================
# VALIDATION
# ============================================================
def is_valid_bin(bin_number):
    if not bin_number.isdigit():
        return False, "BIN must contain only digits"
    if len(bin_number) != 6:
        return False, "BIN must be exactly 6 digits"
    if bin_number[0] not in ("2", "4", "5"):
        return False, "Only VISA and MASTERCARD BINs are supported"
    return True, None

# ============================================================
# BIN LOOKUP
# ============================================================
@lru_cache(maxsize=4096)
def fetch_bin_data(bin_number):
    try:
        r = requests.get(BIN_API.format(bin=bin_number), timeout=6)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None

# ============================================================
# SQLITE CACHE
# ============================================================
_lock = threading.Lock()

def _init_db():
    with _lock, sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bin_cache (
                bin TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

_init_db()

def cache_get(bin_number):
    with _lock, sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT payload FROM bin_cache WHERE bin = ?", (bin_number,)).fetchone()
        return json.loads(row[0]) if row else None

def cache_set(bin_number, cards_list):
    with _lock, sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO bin_cache (bin, payload) VALUES (?, ?)",
            (bin_number, json.dumps(cards_list)),
        )
        conn.commit()

def cache_clear(bin_number=None):
    with _lock, sqlite3.connect(DB_PATH) as conn:
        if bin_number:
            conn.execute("DELETE FROM bin_cache WHERE bin = ?", (bin_number,))
        else:
            conn.execute("DELETE FROM bin_cache")
        conn.commit()

# ============================================================
# WORKER PARSING (plain text)
# ============================================================
def _parse_worker_body(text):
    text = (text or "").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("cards", "data", "result", "results", "ccs", "list"):
                if key in data and isinstance(data[key], list):
                    return data[key]
        if isinstance(data, list):
            return data
    except Exception:
        pass
    cards = []
    for line in text.splitlines():
        line = line.strip().strip(",").strip('"').strip("'")
        if not line or line.startswith("<"):
            continue
        norm = re.sub(r"[\s:;,]+", "|", line)
        digits = re.sub(r"\D", "", norm.split("|")[0])
        if len(digits) >= 13:
            cards.append(norm)
    return cards

def generate_cc_from_bin(bin_number, count):
    url = CC_GEN_API.format(bin=bin_number, count=count)
    try:
        r = requests.get(url, timeout=20, headers=WORKER_HEADERS)
        print(f"[worker] {url} -> {r.status_code} ({len(r.text)}B)")
        if r.status_code != 200:
            return []
        cards = _parse_worker_body(r.text)
        print(f"[worker] parsed {len(cards)}")
        return cards[:count]
    except Exception as e:
        print(f"[worker] ERROR {type(e).__name__}: {e}")
        return []

# ============================================================
# NAME ASSIGNMENT (deterministic + collision-safe)
# ============================================================
def _stable_hash(s):
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest(), 16)

def assign_name(bin_number, card_number, attempt=0):
    key = f"{bin_number}:{card_number}:{attempt}"
    return NAMES[_stable_hash(key) % len(NAMES)]

def _card_number_string(card):
    if isinstance(card, str):
        return card.split("|")[0].strip()
    if isinstance(card, dict):
        for k in ("card", "cc", "number", "cc_number", "pan"):
            if k in card and card[k]:
                return str(card[k]).replace(" ", "").replace("-", "")
    return ""

def _normalize_year(year_str):
    if not year_str:
        return None
    y = re.sub(r"\D", "", str(year_str))
    if not y:
        return None
    if len(y) == 4:
        return y[-2:]
    if len(y) == 1:
        return "0" + y
    return y[-2:]

# ============================================================
# MERGED CARD BUILDER (cache-aware)
# ============================================================
def build_merged_cards(bin_number, count=30):
    cached = cache_get(bin_number) or []
    bin_data = fetch_bin_data(bin_number) or {}
    brand = (bin_data.get("brand") or "").upper()

    need = count - len(cached)
    if need > 0:
        print(f"[cache] MISS {len(cached)}/{count} for {bin_number} — fetching {need}")
        raw_cards = generate_cc_from_bin(bin_number, need)
        used_names = {c.get("name") for c in cached if c.get("name")}

        for c in raw_cards[:need]:
            entry = {
                "bin": bin_number,
                "brand": brand or None,
                "bank": bin_data.get("bank"),
                "country": bin_data.get("country"),
                "country_name": bin_data.get("country_name"),
                "country_flag": bin_data.get("country_flag"),
                "level": bin_data.get("level"),
                "type": bin_data.get("type"),
                # price/amount neeche CVV parse ke baad set honge
            }

            cvv = None

            if isinstance(c, str):
                parts = [p.strip() for p in c.split("|")]
                card_num = parts[0] if len(parts) > 0 else c
                exp_month = parts[1] if len(parts) > 1 else None
                exp_year_raw = parts[2] if len(parts) > 2 else None
                cvv = parts[3] if len(parts) > 3 else None
                if exp_month and len(exp_month) == 1:
                    exp_month = "0" + exp_month
                entry["card"] = card_num
                entry["exp_month"] = exp_month
                entry["exp_year"] = _normalize_year(exp_year_raw)
                entry["cvv"] = cvv
                entry["cc_string"] = f"{card_num}|{exp_month}|{entry['exp_year']}|{cvv}"
            elif isinstance(c, dict):
                entry.update(c)
                card_num = _card_number_string(c)
                entry["card"] = card_num
                entry.setdefault("cc_string", card_num)
                cvv = c.get("cvv") or c.get("CVV")
            else:
                entry["cc_string"] = str(c)
                card_num = str(c)

            # ----- PRICE: CVV ke last 2 digit se -----
            card_price = get_bin_price(bin_number, cvv=cvv)
            entry["price"] = card_price
            entry["amount"] = card_price

            # Unique deterministic name
            attempt = 0
            name = assign_name(bin_number, card_num, attempt)
            while name in used_names and attempt < len(NAMES) * 2:
                attempt += 1
                name = assign_name(bin_number, card_num, attempt)
            used_names.add(name)
            entry["name"] = name

            cached.append(entry)

        if raw_cards:
            cache_set(bin_number, cached)
    else:
        print(f"[cache] HIT {len(cached)}/{count} for {bin_number}")

    # Return ke liye overall price (pehle card ka, ya fallback)
    overall_price = cached[0]["price"] if cached else get_bin_price(bin_number)
    return cached[:count], bin_data, overall_price
# ============================================================
# RANDOM BIN (explore)
# ============================================================
def random_visa_bin():
    return "4" + "".join(str(random.randint(0, 9)) for _ in range(5))

def random_mastercard_bin():
    first = random.choice(["5", "2"])
    return first + "".join(str(random.randint(0, 9)) for _ in range(5))

def random_bin():
    return random.choice([random_visa_bin, random_mastercard_bin])()

def fetch_one_card(bin_num):
    data = fetch_bin_data(bin_num)
    if not data:
        return None
    brand = (data.get("brand") or "").upper()
    if brand not in ("VISA", "MASTERCARD"):
        return None
    price = get_bin_price(bin_num)
    data["price"] = price
    data["amount"] = price
    return data

def get_random_cards(count=10, max_workers=20, deadline_seconds=4.0):
    start = time.time()
    cards, seen = [], set()
    candidate_pool = []
    while len(candidate_pool) < count * 4:
        b = random_bin()
        if b not in seen:
            seen.add(b)
            candidate_pool.append(b)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_one_card, b): b for b in candidate_pool}
        for fut in as_completed(futures, timeout=deadline_seconds + 2):
            if time.time() - start > deadline_seconds and len(cards) >= count // 2:
                break
            try:
                result = fut.result(timeout=0.1)
            except Exception:
                continue
            if result:
                cards.append(result)
                if len(cards) >= count:
                    break
    return cards[:count]

# ============================================================
# ROUTES
# ============================================================

@app.route("/", methods=["GET"])
def index():
    """Serve dashboard UI."""
    return send_from_directory("static", "index.html")

@app.route("/bins/<bin_number>", methods=["GET"])
def bin_with_price(bin_number):
    ok, reason = is_valid_bin(bin_number)
    if not ok:
        return jsonify({"status": "not_found", "message": reason, "bin": bin_number}), 404
    data = fetch_bin_data(bin_number)
    if not data:
        return jsonify({"status": "not_found", "message": "BIN not found", "bin": bin_number}), 404
    brand = (data.get("brand") or "").upper()
    if brand not in ("VISA", "MASTERCARD"):
        return jsonify({"status": "not_found", "message": "Only VISA and MASTERCARD BINs are supported", "bin": bin_number}), 404
    price = get_bin_price(bin_number)
    data["price"] = price
    data["amount"] = price
    return jsonify(data)

@app.route("/explore", methods=["GET"])
def explore():
    try:
        page = int(request.args.get("page", 1))
    except ValueError:
        page = 1
    if page < 1:
        page = 1
    cards = get_random_cards(count=10)
    return jsonify({"status": "ok", "page": page, "count": len(cards), "cards": cards})

@app.route("/gen/<bin_number>", methods=["GET"])
def gen_cards(bin_number):
    ok, reason = is_valid_bin(bin_number)
    if not ok:
        return jsonify({"status": "error", "message": reason, "bin": bin_number}), 400
    try:
        count = int(request.args.get("count", 30))
    except ValueError:
        count = 30
    count = max(1, min(count, 100))

    merged, bin_data, price = build_merged_cards(bin_number, count)
    return jsonify({
        "status": "ok",
        "bin": bin_number,
        "requested": count,
        "generated": len(merged),
        "price": price,
        "bin_info": {
            "brand": (bin_data.get("brand") or "").upper() or None,
            "bank": bin_data.get("bank"),
            "country": bin_data.get("country"),
            "country_name": bin_data.get("country_name"),
            "level": bin_data.get("level"),
            "type": bin_data.get("type"),
        },
        "cards": merged,
    })

@app.route("/cache/clear/<bin_number>", methods=["POST", "GET"])
def cache_clear_one(bin_number):
    cache_clear(bin_number)
    return jsonify({"status": "ok", "cleared": bin_number})

@app.route("/cache/clear", methods=["POST", "GET"])
def cache_clear_all():
    cache_clear()
    return jsonify({"status": "ok", "cleared": "all"})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "names_loaded": len(NAMES), "db": DB_PATH})

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True)
