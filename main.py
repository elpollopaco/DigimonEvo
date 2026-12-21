# -*- coding: utf-8 -*-
"""
Enciclopedia de Digievolución · Digimon World 1 (PSX)
-----------------------------------------------------
Un solo archivo · Kivy puro (sin librerías externas) · Pydroid 3 / Android.

Qué hace
  * Lista todos los Digimon criables del juego separados por etapa
    (In-Training 1, In-Training 2, Rookie, Champion, Ultimate).
  * Buscador, filtros (etapa, tipo, dificultad) y orden.
  * Ficha de cada Digimon con TODOS los requisitos de evolución
    (stats, peso, errores de cuidado, bonus, objeto, tiempo) y su
    dificultad de obtención: Fácil / Intermedio / Difícil / Muy difícil.
  * Guía rápida con las mecánicas de evolución del juego.

Sprites
  La app los descarga sola la primera vez (hace falta internet) y los guarda
  en la carpeta  sprites  junto a este main.py; después funcionan sin conexión.
  También puedes poner tus propias imágenes con el nombre del Digimon en
  minúsculas y sin espacios (sprites/greymon.png). Si una imagen no se puede
  descargar, se muestra una insignia de color con las iniciales.

Datos: compilados de guías de la comunidad (GameFAQs: SydMontague, Alitheiaa,
IPezzini; Almar's Guides; wiki Grindosaur). Las guías difieren un poco entre
sí; los Digimon con datos parciales llevan un aviso en su ficha.
"""
import os
import threading
import unicodedata
import urllib.error
import urllib.request

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.screenmanager import NoTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

# ======================================================================
#  CONFIGURACIÓN (todo fijo en el script)
# ======================================================================
APP_TITLE = "Digimon World 1 · Evolución"
BAR_TITLE = "Digimon World 1"
SPRITES_DIR = "sprites"
SPRITE_EXTS = (".png", ".gif", ".jpg", ".jpeg", ".webp")
# Descarga automática de imágenes (se guardan en la carpeta de sprites y no
# se vuelven a bajar). {slug} = nombre en minúsculas y sin espacios.
SPRITE_AUTO_DOWNLOAD = True
SPRITE_URLS = (
    "https://www.grindosaur.com/img/games/digimon-world/digimon/{slug}.jpg",
    "https://www.grindosaur.com/img/official-artwork/digimon/{slug}.jpg",
)
SPRITE_TIMEOUT = 10          # segundos por descarga
SPRITE_THREADS = 4           # descargas simultáneas
SEARCH_DELAY = 0.12          # segundos de espera al escribir en el buscador

# ======================================================================
#  DATOS
# ======================================================================
STAGES = [("F", "In-Training 1"), ("T", "In-Training 2"), ("R", "Rookie"),
          ("C", "Champion"), ("U", "Ultimate")]
STAGE_NAME = dict(STAGES)
STAT_KEYS = [("hp", "HP"), ("mp", "MP"), ("off", "Ataque"),
             ("def", "Defensa"), ("spd", "Velocidad"), ("brn", "Cerebro")]
STAT_NAME = dict(STAT_KEYS)
DIFF_NAMES = ["Fácil", "Intermedio", "Difícil", "Muy difícil"]
DIFF_THRESHOLDS = [3.0, 6.0, 10.0]      # puntaje -> nivel 0..3
TYPES = ["Vaccine", "Data", "Virus"]

# Horas mínimas en la etapa anterior antes de poder evolucionar a la etapa
WAIT_H = {"T": 6, "R": 24, "C": 72, "U": 144}

ENTRIES = []


def S(hp=0, mp=0, off=0, df=0, spd=0, brn=0):
    """Stats requeridos (solo los que no son 0)."""
    raw = {"hp": hp, "mp": mp, "off": off, "def": df, "spd": spd, "brn": brn}
    return {k: v for k, v in raw.items() if v}


def E(name, stage, typ, frm=(), st=None, care=None, w=None, hap=None,
      dis=None, bat=None, tech=None, key=None, item=None, fin=None,
      note=None, special=None, train=None, ap=False, unk=False, diff=None,
      wait=None, egg=None, why=None):
    ENTRIES.append(dict(
        name=name, stage=stage, type=typ, frm=list(frm), st=st or {},
        care=care, w=w, hap=hap, dis=dis, bat=bat, tech=tech, key=key,
        item=item, fin=fin, note=note, special=special, train=train, ap=ap,
        unk=unk, diff=diff, wait=wait, egg=egg, why=why, to=[]))


R9 = ["Agumon", "Betamon", "Biyomon", "Elecmon", "Gabumon", "Kunemon",
      "Palmon", "Patamon", "Penguinmon"]

# ---- In-Training 1 (bebés) -------------------------------------------
E("Botamon", "F", "—", [], egg="Huevo verde con manchas")
E("Punimon", "F", "—", [], egg="Huevo azul con líneas")
E("Poyomon", "F", "—", [], egg="Huevo naranja/amarillo con líneas")
E("Yuramon", "F", "—", [], egg="Huevo rosa con manchas")

# ---- In-Training 2 ---------------------------------------------------
E("Koromon", "T", "Data", ["Botamon"])
E("Tsunomon", "T", "Data", ["Punimon"])
E("Tokomon", "T", "Data", ["Poyomon"])
E("Tanemon", "T", "Data", ["Yuramon"])

# ---- Rookies ---------------------------------------------------------
# Stats = mínimos exactos de la guía de SydMontague (datos del juego). Para un
# Rookie basta que UNO de los stats requeridos sea el más alto del Digimon.
E("Agumon", "R", "Vaccine", ["Koromon"], st=S(hp=10, mp=10, off=1), w=15,
  key="Koromon")
E("Betamon", "R", "Virus", ["Tanemon"], st=S(hp=10, mp=10, df=1), w=15,
  key="Tanemon")
E("Biyomon", "R", "Vaccine", ["Tokomon"], st=S(mp=10, df=1, spd=1), w=15,
  key="Tokomon")
E("Elecmon", "R", "Data", ["Tsunomon"], st=S(off=1, spd=1), w=15,
  key="Tsunomon")
E("Gabumon", "R", "Data", ["Koromon"], st=S(df=1, spd=1, brn=1), w=15,
  key="Koromon")
E("Kunemon", "R", "Virus", ["Koromon", "Tsunomon", "Tokomon", "Tanemon"],
  w=15, diff=1, why=["Depende del azar: solo 50% de probabilidad al dormir "
                     "en la Cama de Kunemon"],
  special="Cualquier In-Training 2 tiene un 50% de evolucionar a Kunemon "
          "si duerme en la Cama de Kunemon (Kunemon's Bed).")
E("Palmon", "R", "Vaccine", ["Tanemon"], st=S(mp=10, spd=1, brn=1), w=15,
  key="Tanemon")
E("Patamon", "R", "Data", ["Tokomon"], st=S(hp=10, off=1, brn=1), w=15,
  key="Tokomon")
E("Penguinmon", "R", "Data", ["Tsunomon"], st=S(mp=10, df=1, brn=1), w=15,
  key="Tsunomon")

# ---- Champions -------------------------------------------------------
E("Airdramon", "C", "Vaccine", ["Biyomon"],
  st=S(mp=1000, spd=100, brn=100), care=("<=", 1), w=30, dis=90, tech=35)
E("Angemon", "C", "Vaccine", ["Patamon", "Elecmon"],
  st=S(mp=1000, brn=100), care=("<=", 0), w=20, key="Patamon",
  item="White Wings", fin="Fist of Fate")
E("Bakemon", "C", "Virus", R9, st=S(mp=1000), care=(">=", 3), w=20, hap=75,
  tech=28, item="Torn Tatter", fin="Dark Claw")
E("Birdramon", "C", "Vaccine", ["Biyomon", "Agumon"], st=S(spd=100),
  care=(">=", 3), w=20, tech=35, key="Biyomon", item="Flaming Wings")
E("Centarumon", "C", "Data", ["Agumon", "Gabumon"], st=S(brn=100),
  care=("<=", 3), w=30, dis=60, item="Iron Hoof", ap=True,
  note="Los errores de cuidado (2–3) y el peso vienen de guías antiguas; "
       "el bonus de Disciplina 60% es el más citado.")
E("Coelamon", "C", "Data", ["Palmon", "Betamon", "Whamon", "Shellmon"],
  st=S(df=100), care=(">=", 3), w=30, bat=("<=", 5), tech=35,
  item="Hard Scale", fin="Ice Fist",
  special="Ruta especial: un Whamon o Shellmon al que elogias o regañas "
          "cuando su contador de evolución marca exactamente 200 h pasa "
          "a Coelamon y después evoluciona de inmediato a MegaSeadramon.")
E("Devimon", "C", "Virus", ["Angemon"], diff=2, item="Black Wings",
  why=["Primero necesitas un Angemon (0 errores de cuidado)",
       "Después depende del azar (50%) al perder una batalla con "
       "Disciplina baja"],
  fin="Death Claw",
  special="Evolución especial: un Angemon con Disciplina por debajo del 50% "
          "tiene un 50% de convertirse en Devimon cuando pierde una batalla.")
E("Drimogemon", "C", "Data", ["Gabumon", "Patamon"], st=S(off=100),
  care=(">=", 3), w=40, hap=50, tech=28, item="Steel Drill",
  fin="Drill Spin")
E("Frigimon", "C", "Vaccine", ["Penguinmon"], st=S(mp=1000, brn=100),
  care=("<=", 5), w=30, hap=50, tech=28, fin="Subzero Ice Punch")
E("Garurumon", "C", "Vaccine", ["Gabumon", "Penguinmon"],
  st=S(mp=1000, spd=100), care=("<=", 1), w=30, dis=90, tech=28,
  item="Blue Crystal")
E("Greymon", "C", "Vaccine", ["Agumon"],
  st=S(off=100, df=100, spd=100, brn=100), care=("<=", 1), w=30, dis=90,
  tech=35, item="Grey Claws", fin="Mega Flame")
E("Kabuterimon", "C", "Vaccine", ["Biyomon", "Kunemon"],
  st=S(hp=1000, off=100, df=100, spd=100), care=("<=", 1), w=30,
  key="Kunemon", item="Horn Helmet", fin="Electro Shocker")
E("Kokatorimon", "C", "Vaccine", ["Elecmon", "Biyomon"], st=S(hp=1000),
  care=(">=", 3), w=30, key="Biyomon", item="Rooster",
  fin="Frozen Fire Shot")
E("Kuwagamon", "C", "Virus", ["Kunemon", "Palmon"],
  st=S(hp=1000, mp=1000, off=100, spd=100), care=(">=", 5), w=30,
  key="Kunemon", tech=28, item="Scissor Jaw", fin="Scissor Claw")
E("Leomon", "C", "Vaccine", ["Patamon", "Elecmon"], st=S(off=100, spd=100),
  care=("<=", 1), w=20)
E("Meramon", "C", "Data", ["Agumon", "Elecmon"], st=S(off=100),
  care=(">=", 5), w=20, bat=(">=", 10), tech=28, fin="Fireball")
E("Mojyamon", "C", "Vaccine", ["Penguinmon"], st=S(hp=1000), care=(">=", 5),
  w=20, bat=("<=", 5), tech=28)
E("Monochromon", "C", "Data", ["Agumon", "Gabumon", "Drimogemon"],
  st=S(hp=1000, df=100, brn=100), care=("<=", 3), w=40, bat=("<=", 5),
  tech=35, item="Mono Stone", fin="Volcanic Strike",
  special="Ruta especial: un Drimogemon tiene 30% de pasar a Monochromon "
          "al dormir con Disciplina al 100% y Defensa de 500 o más.")
E("Nanimon", "C", "Virus", R9, diff=1, fin="Poop",
  why=["Hay que dejar Felicidad y Disciplina en 0 y regañar a tu Digimon"],
  special="Evolución especial: se obtiene al regañar (Scold) a tu Digimon "
          "cuando su Felicidad y su Disciplina están en 0.")
E("Ninjamon", "C", "Data", ["Kunemon", "Palmon"],
  st=S(mp=1000, off=100, spd=100), care=("<=", 1), w=10, bat=(">=", 15),
  tech=35)
E("Numemon", "C", "Virus", R9, diff=0,
  why=["Se obtiene sola si el Rookie no cumple ninguna otra evolución"],
  special="Evolución por defecto: si al terminar el tiempo de un Rookie no "
          "se cumple ninguna otra evolución, se convierte en Numemon.")
E("Ogremon", "C", "Virus", ["Gabumon", "Patamon"], st=S(hp=1000, off=100),
  care=(">=", 5), w=30, bat=(">=", 15), item="Spike Club",
  fin="Pummel Whack")
E("Seadramon", "C", "Data", ["Betamon"], st=S(hp=1000, mp=1000),
  care=(">=", 3), w=30, bat=("<=", 5), tech=28)
E("Shellmon", "C", "Data", ["Betamon", "Penguinmon"], st=S(hp=1000, df=100),
  care=(">=", 5), w=40, key="Betamon", tech=35, item="Red Shell")
E("Sukamon", "C", "Virus", R9, diff=0,
  why=["Se obtiene dejando que la barra de caca se llene"],
  special="Evolución especial: cualquier Digimon se convierte en Sukamon "
          "cuando su barra de caca (Vir.) se llena. Se revierte hablando "
          "con King Sukamon en Trash Mountain.")
E("Tyrannomon", "C", "Data", ["Agumon", "Gabumon", "Patamon"],
  st=S(hp=1000, df=100), care=("<=", 5), w=30, bat=("<=", 5), tech=28,
  item="White Fang", fin="Blaze Blast")
E("Unimon", "C", "Vaccine", ["Patamon", "Biyomon"], st=S(hp=1000, spd=100),
  care=("<=", 3), w=30, bat=(">=", 10), tech=35, item="Unihorn")
E("Vegiemon", "C", "Virus", ["Palmon", "Kunemon"], st=S(mp=1000), ap=True,
  item="Fertilizer",
  note="Solo se confirmó el requisito de MP; peso y errores de cuidado "
       "varían entre guías.")
E("Whamon", "C", "Vaccine", ["Penguinmon", "Betamon", "Palmon"],
  st=S(hp=1000, brn=100), care=("<=", 5), w=40, dis=60, tech=28)

# ---- Ultimates -------------------------------------------------------
E("Andromon", "U", "Vaccine",
  ["Meramon", "Centarumon", "Ogremon", "Leomon", "Angemon"],
  st=S(hp=2000, mp=4000, off=200, df=400, spd=200, brn=400), care=("<=", 5),
  w=40, dis=95, bat=(">=", 30), tech=30, item="Cyber Parts",
  fin="Spiral Sword")
E("Digitamamon", "U", "Data", ["Nanimon"],
  st=S(hp=3000, mp=3000, off=100, df=400, spd=400, brn=300), care=("<=", 0),
  w=10, bat=(">=", 100), tech=49, item="Mysty Egg", fin="Nightmare Syndrome")
E("Etemon", "U", "Virus", ["Sukamon", "Ogremon"],
  st=S(hp=2000, mp=1000, off=400, df=200, spd=400, brn=300), w=15,
  bat=(">=", 50), tech=49, ap=True,
  note="Los errores de cuidado exactos no están claros: una guía antigua "
       "dice 'sin límite'. Stats de guías antiguas.")
E("Giromon", "U", "Vaccine", ["Centarumon", "Ogremon", "Bakemon", "Unimon"],
  st=S(off=400, spd=300, brn=400), care=(">=", 15), w=5, hap=95,
  bat=(">=", 100), tech=35, item="Chainsaw", fin="Deadly Bomb")
E("HerculesKabuterimon", "U", "Data", ["Kabuterimon", "Kuwagamon", "Shellmon"],
  st=S(hp=4500, mp=3500, off=400, df=350, spd=350, brn=350), care=("<=", 5),
  w=55, bat=("<=", 0), tech=40, ap=True,
  note="Los stats provienen de guías antiguas; peso, errores, batallas y "
       "técnicas coinciden en varias fuentes.")
E("Mamemon", "U", "Data", ["Leomon", "Ninjamon", "Frigimon", "Whamon",
                           "Mojyamon"],
  st=S(off=400, df=300, spd=300, brn=400), care=(">=", 15), w=5, hap=90,
  tech=25, item="Silver Ball", fin="Smiley Bomb")
E("MegaDramon", "U", "Virus", ["Tyrannomon", "Devimon", "Airdramon",
                               "Seadramon"],
  st=S(hp=3000, mp=5000, off=500, df=300, spd=400, brn=400), care=("<=", 10),
  w=55, bat=(">=", 30), tech=30, item="Mega Hand", fin="Rocket Attack")
E("MegaSeadramon", "U", "Data", ["Seadramon", "Coelamon", "Whamon", "Shellmon",
                                 "Garurumon"],
  st=S(mp=4000, off=500, df=400, brn=400), care=("<=", 5), w=30,
  bat=("<=", 0), tech=40)
E("MetalGreymon", "U", "Virus", ["Greymon", "Monochromon", "Tyrannomon",
                                 "Drimogemon"],
  st=S(hp=4000, mp=3000, off=500, df=500, spd=300, brn=300), care=("<=", 10),
  w=65, dis=95, bat=(">=", 30), tech=30, item="Metal Parts",
  fin="Giga Scissor Claw")
E("MetalMamemon", "U", "Data", ["Monochromon", "Ninjamon", "Kabuterimon",
                                "Frigimon"],
  st=S(off=500, df=400, spd=400, brn=400), care=("<=", 15), w=10, hap=95,
  tech=30, item="Metal Armor", fin="Energy Bomb")
E("Monzaemon", "U", "Vaccine", ["Numemon"],
  st=S(hp=3000, mp=3000, off=300, df=300), care=("<=", 0), w=40,
  bat=(">=", 50), ap=True,
  note="Solo se confirmaron HP, MP, Ataque y Defensa; otros stats pueden "
       "faltar en esta ficha.")
E("Phoenixmon", "U", "Vaccine", ["Birdramon", "Airdramon", "Kokatorimon",
                                 "Angemon", "Unimon"],
  st=S(hp=4000, mp=4000, spd=400, brn=600), care=("<=", 3), w=30, dis=100,
  bat=("<=", 0), tech=40, fin="Crimson Flare", item="Red Ruby")
E("Piximon", "U", "Data", ["Kokatorimon", "Vegiemon", "Ninjamon",
                           "Kuwagamon"],
  st=S(off=350, df=350, spd=400, brn=400), care=(">=", 15), w=5, ap=True,
  note="Solo se confirmaron stats, peso y errores de cuidado; los bonus "
       "exactos no aparecen en las guías consultadas.")
E("SkullGreymon", "U", "Virus", ["Greymon", "Devimon", "Mojyamon", "Bakemon",
                                 "Garurumon"],
  st=S(hp=4000, mp=6000, off=400, df=400, spd=200, brn=500), care=(">=", 10),
  w=30, bat=(">=", 40), tech=45, item="Fatal Bone", fin="Dark Shot")
E("Vademon", "U", "Virus", [], diff=0, item="Ray Gun", fin="Abduction Beam",
  why=["Se obtiene sola: basta esperar 10–15 días como Champion sin cumplir "
       "ninguna evolución a Ultimate"],
  special="Evolución por defecto de Champion: si un Champion llega a 240 h "
          "(10 días) sin evolucionar a Ultimate, tiene un 50% de volverse "
          "Vademon al elogiarlo o regañarlo; a las 360 h (15 días) "
          "evoluciona a Vademon sí o sí.", wait=360)

# ---- Índices y relaciones --------------------------------------------
BY_NAME = {d["name"]: d for d in ENTRIES}
_champs = [d["name"] for d in ENTRIES if d["stage"] == "C"]
BY_NAME["Vademon"]["frm"] = list(_champs)
for _d in ENTRIES:
    for _f in _d["frm"]:
        if _f in BY_NAME and _d["name"] not in BY_NAME[_f]["to"]:
            BY_NAME[_f]["to"].append(_d["name"])
_order = {k: i for i, (k, _) in enumerate(STAGES)}
for _d in ENTRIES:
    _d["to"].sort(key=lambda n: (_order[BY_NAME[n]["stage"]], n))
ENTRIES.sort(key=lambda d: (_order[d["stage"]], d["name"].lower()))
DIGIS = ENTRIES


# ======================================================================
#  DIFICULTAD
# ======================================================================
def care_txt(care):
    if not care:
        return "Sin límite"
    op, n = care
    return ("≤%d" if op == "<=" else "≥%d") % n


def bat_txt(bat):
    op, n = bat
    return ("≤%d" if op == "<=" else "≥%d") % n


def weight_range(w):
    return max(0, w - 5), w + 5


def _stats_cost(st):
    c = 0.0
    for k, v in st.items():
        c += v / 2000.0 if k in ("hp", "mp") else v / 400.0
    return c


def _care_cost(care):
    if not care:
        return 0.0, None
    op, n = care
    if op == "<=":
        if n == 0:
            return 4.0, "No admite ningún error de cuidado (0)"
        if n <= 1:
            return 3.0, "Solo admite 1 error de cuidado como máximo"
        if n <= 3:
            return 1.5, "Pocos errores de cuidado permitidos (≤%d)" % n
        if n <= 5:
            return 0.5, None
        return 0.3, None
    if n >= 15:
        return 3.0, "Exige 15+ errores de cuidado (hay que descuidarlo a propósito)"
    if n >= 10:
        return 1.5, "Exige 10+ errores de cuidado"
    if n >= 5:
        return 0.7, None
    return 0.3, None


def _bonus_options(d):
    """Lista de (costo, texto). Basta cumplir UNA opción del bonus."""
    o = []
    if d["key"]:
        o.append((0.3, "tener %s como forma actual" % d["key"]))
    if d["dis"]:
        n = d["dis"]
        o.append((2.5 if n >= 95 else 2.0 if n >= 90 else 0.5,
                  "Disciplina ≥%d%%" % n))
    if d["hap"]:
        n = d["hap"]
        o.append((2.0 if n >= 95 else 1.5 if n >= 90 else 1.0 if n >= 75
                  else 0.3, "Felicidad ≥%d%%" % n))
    if d["bat"]:
        op, n = d["bat"]
        if op == ">=":
            c = 3.0 if n >= 100 else 2.0 if n >= 50 else 1.5 if n >= 30 \
                else 0.8 if n >= 15 else 0.5
        else:
            c = 2.0 if n == 0 else 1.0
        o.append((c, "Batallas %s" % bat_txt(d["bat"])))
    if d["tech"]:
        n = d["tech"]
        c = 3.0 if n >= 49 else 2.5 if n >= 45 else 2.0 if n >= 40 \
            else 1.5 if n >= 35 else 1.0 if n >= 30 else 0.8 if n >= 28 \
            else 0.5
        o.append((c, "Técnicas ≥%d" % n))
    return o


def difficulty(d):
    """Devuelve (nivel 0..3, puntaje, [razones])."""
    sc = _stats_cost(d["st"])
    cc, care_reason = _care_cost(d["care"])
    wc = 0.0
    w_reason = None
    if d["w"] is not None:
        wc = 0.5
        if d["w"] <= 10 or d["w"] >= 55:
            wc = 1.5
            lo, hi = weight_range(d["w"])
            w_reason = "Peso extremo (%d–%d g)" % (lo, hi)
    opts = _bonus_options(d)
    bc = min(o[0] for o in opts) if opts else 0.0
    score = sc + cc + wc + bc
    lvl = sum(1 for t in DIFF_THRESHOLDS if score >= t)
    reasons = []
    if sc >= 4.0:
        reasons.append("Stats muy altos: requiere muchísimo entrenamiento")
    elif sc >= 1.5:
        reasons.append("Stats altos que hay que entrenar")
    if care_reason:
        reasons.append(care_reason)
    if w_reason:
        reasons.append(w_reason)
    if opts and bc >= 2.0:
        best = min(opts, key=lambda x: x[0])
        reasons.append("Incluso el bonus más fácil es exigente (%s)" % best[1])
    if d["diff"] is not None:
        lvl = d["diff"]
    if d["why"]:
        reasons = list(d["why"])
    elif d["unk"]:
        reasons = ["Dificultad estimada: no pude verificar los requisitos "
                   "exactos en las guías consultadas"]
    elif d["stage"] in ("F", "T"):
        reasons = ["Evoluciona sola con el paso del tiempo"]
    elif d["stage"] == "R":
        reasons = ["Solo pide peso 10–20 g y que destaquen ciertos stats"]
    if not reasons:
        reasons = ["Requisitos poco exigentes"]
    return lvl, score, reasons


for _d in DIGIS:
    if _d["stage"] in ("F", "T", "R") and _d["diff"] is None:
        _d["diff"] = 0
    _d["lvl"], _d["score"], _d["why"] = difficulty(_d)


def how_to_tips(d):
    """Consejos para cumplir los requisitos (generados a partir de los datos)."""
    t = []
    if d["st"] and d["stage"] != "R":
        t.append("Stats: entrena en los gimnasios (Green Gym y otros), usa "
                 "ítems de bonus y gana peleas hasta llegar a los valores "
                 "pedidos.")
    if d["care"]:
        op, n = d["care"]
        if op == "<=":
            t.append("Errores de cuidado ≤%d: limpia la caca, aliméntalo "
                     "cuando lo pida y deja que complete su ciclo de sueño." % n)
        else:
            t.append("Necesitas %d o más errores de cuidado: deja caca en el "
                     "suelo, no lo alimentes cuando pida comida o no lo "
                     "dejes dormir. Ojo: si la barra de caca se llena se "
                     "vuelve Sukamon." % n)
    if d["w"] is not None:
        lo, hi = weight_range(d["w"])
        t.append("Peso %d–%d g: para subir, dale de comer de más (forzar "
                 "comida); para bajar, entrena y deja pasar el tiempo." % (lo, hi))
    if d["dis"]:
        t.append("Disciplina: regaña (Scold) para subirla.")
    if d["hap"]:
        t.append("Felicidad: elogia (Praise) para subirla; forzar comida de "
                 "buena calidad la baja menos.")
    if d["bat"]:
        op, n = d["bat"]
        if op == ">=":
            t.append("Batallas ≥%d con este Digimon en su etapa actual." % n)
        else:
            t.append("Batallas ≤%d: evita pelear con esta etapa." % n)
    if d["tech"]:
        t.append("Técnicas ≥%d: solo aprende una técnica si el rival la usa "
                 "durante la pelea." % d["tech"])
    if d["stage"] == "R":
        names = [STAT_NAME[k] for k in d["st"]]
        t.append("Haz que tu stat más alto sea uno de: %s (HP y MP se "
                 "comparan divididos entre 10). Mantén el peso en 10–20 g."
                 % ", ".join(names))
        if d["name"] in ("Palmon", "Betamon"):
            t.append("Tanemon: si su stat más alto es Ataque y su peso está "
                     "fuera de 10–20 g, no evoluciona. Con MP más alto "
                     "siempre evoluciona a Palmon (tiene prioridad sobre "
                     "Betamon).")
    return t


# ======================================================================
#  UI · COLORES Y WIDGETS BASE
# ======================================================================
BG = (0.063, 0.078, 0.098, 1)
CARD = (0.118, 0.141, 0.173, 1)
CARD2 = (0.157, 0.184, 0.224, 1)
PRESS = (0.20, 0.24, 0.30, 1)
TXT = (0.93, 0.95, 0.97, 1)
MUTED = (0.62, 0.68, 0.75, 1)
ACCENT = (0.25, 0.60, 0.98, 1)
STAGE_COL = {
    "F": (0.45, 0.55, 0.65, 1), "T": (0.20, 0.65, 0.62, 1),
    "R": (0.25, 0.55, 0.95, 1), "C": (0.62, 0.40, 0.92, 1),
    "U": (0.93, 0.35, 0.35, 1)}
DIFF_COL = [(0.26, 0.68, 0.31, 1), (0.98, 0.80, 0.15, 1),
            (0.98, 0.55, 0.10, 1), (0.90, 0.22, 0.22, 1)]
DIFF_FG = [(1, 1, 1, 1), (0.10, 0.10, 0.10, 1), (1, 1, 1, 1), (1, 1, 1, 1)]
WARN = (0.98, 0.80, 0.15, 1)


def fold(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


class _Bg(object):
    """Mixin: fondo redondeado que sigue a pos/size."""

    def _init_bg(self, bg, radius):
        self._base = bg
        self._rect = None
        if bg is not None:
            with self.canvas.before:
                self._col = Color(*bg)
                self._rect = RoundedRectangle(
                    pos=self.pos, size=self.size, radius=[dp(radius)])
            self.bind(pos=self._upd_bg, size=self._upd_bg)

    def _upd_bg(self, *a):
        if self._rect is not None:
            self._rect.pos = self.pos
            self._rect.size = self.size

    def set_bg(self, c):
        if self._rect is not None:
            self._col.rgba = c


class VBox(_Bg, GridLayout):
    """Columna que crece con su contenido (con fondo opcional)."""

    def __init__(self, bg=None, radius=12, pad=12, gap=6, **kw):
        kw.setdefault("cols", 1)
        kw.setdefault("size_hint_y", None)
        kw.setdefault("padding", dp(pad))
        kw.setdefault("spacing", dp(gap))
        super(VBox, self).__init__(**kw)
        self.bind(minimum_height=self.setter("height"))
        self._init_bg(bg, radius)


class HBox(_Bg, BoxLayout):
    def __init__(self, bg=None, radius=12, **kw):
        kw.setdefault("orientation", "horizontal")
        super(HBox, self).__init__(**kw)
        self._init_bg(bg, radius)


class TapBox(ButtonBehavior, HBox):
    def __init__(self, **kw):
        super(TapBox, self).__init__(**kw)
        self.bind(state=self._st)

    def _st(self, inst, s):
        self.set_bg(PRESS if s == "down" else self._base)


class WLabel(Label):
    """Etiqueta con salto de línea y altura automática."""

    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("halign", "left")
        kw.setdefault("color", TXT)
        kw.setdefault("font_size", sp(14))
        super(WLabel, self).__init__(**kw)
        self.bind(width=self._w, texture_size=self._t)
        self._w()

    def _w(self, *a):
        self.text_size = (self.width, None)

    def _t(self, *a):
        self.height = self.texture_size[1] + dp(4)


class Pill(Label):
    def __init__(self, text, bg, fg=(1, 1, 1, 1), fs=12, **kw):
        super(Pill, self).__init__(
            text=text, size_hint=(None, None), font_size=sp(fs), bold=True,
            color=fg, **kw)
        with self.canvas.before:
            Color(*bg)
            self._r = RoundedRectangle(pos=self.pos, size=self.size,
                                       radius=[dp(10)])
        self.bind(pos=self._u, size=self._u, texture_size=self._sz)
        self._sz()

    def _u(self, *a):
        self._r.pos = self.pos
        self._r.size = self.size

    def _sz(self, *a):
        self.size = (self.texture_size[0] + dp(18), self.texture_size[1] + dp(8))


class Chip(ButtonBehavior, Label):
    """Botón en forma de píldora (filtros y enlaces)."""

    def __init__(self, text, on_tap=None, active=False, base=CARD2,
                 on_col=ACCENT, fixed_h=34, stretch=False, **kw):
        super(Chip, self).__init__(
            text=text, font_size=sp(13), color=TXT, **kw)
        self._base, self._on_col, self.active = base, on_col, active
        self._fixed_h = dp(fixed_h)
        self.size_hint = (1, None) if stretch else (None, None)
        self.height = self._fixed_h
        with self.canvas.before:
            self._c = Color(*(on_col if active else base))
            self._r = RoundedRectangle(pos=self.pos, size=self.size,
                                       radius=[dp(17)])
        self.bind(pos=self._u, size=self._u)
        if not stretch:
            self.bind(texture_size=self._sz)
            self._sz()
        else:
            self.shorten = True
            self.bind(size=self._ts)
            self._ts()
        if on_tap:
            self.bind(on_release=lambda *_: on_tap())

    def _ts(self, *a):
        self.text_size = (self.width - dp(12), self.height)
        self.halign = "center"
        self.valign = "middle"

    def _u(self, *a):
        self._r.pos = self.pos
        self._r.size = self.size

    def _sz(self, *a):
        self.size = (self.texture_size[0] + dp(26), self._fixed_h)

    def set_active(self, flag):
        self.active = flag
        self._c.rgba = self._on_col if flag else self._base


_sprite_cache = {}
_dl_state = {}
_waiters = {}
_dl_sem = threading.Semaphore(SPRITE_THREADS)


def _base_dir():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except NameError:
        return os.getcwd()


def sprite_folder(create=False):
    folder = os.path.join(_base_dir(), SPRITES_DIR)
    if create:
        try:
            os.makedirs(folder, exist_ok=True)
            probe = os.path.join(folder, ".w")
            with open(probe, "w") as f:
                f.write("1")
            os.remove(probe)
        except Exception:
            try:
                alt = App.get_running_app().user_data_dir
                folder = os.path.join(alt, SPRITES_DIR)
                os.makedirs(folder, exist_ok=True)
            except Exception:
                pass
    return folder


def _slug(name):
    return name.lower().replace(" ", "")


def find_sprite(name):
    if name in _sprite_cache and _sprite_cache[name]:
        return _sprite_cache[name]
    found = None
    folders = [os.path.join(_base_dir(), SPRITES_DIR)]
    try:
        folders.append(os.path.join(App.get_running_app().user_data_dir,
                                    SPRITES_DIR))
    except Exception:
        pass
    for folder in folders:
        for ext in SPRITE_EXTS:
            p = os.path.join(folder, _slug(name) + ext)
            if os.path.isfile(p) and os.path.getsize(p) > 200:
                found = p
                break
        if found:
            break
    _sprite_cache[name] = found
    return found


def _is_image(data):
    return (data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n"
            or data[:4] == b"GIF8" or data[:4] == b"RIFF")


_dl_lock = threading.Lock()
_dl_stats = {"total": 0, "done": 0, "ok": 0, "fail": 0, "net_fail": 0}
NET_FAIL_LIMIT = 6           # tras tantos errores de red seguidos, se corta


def _fetch(name):
    """Intenta bajar el sprite. Devuelve True si quedó guardado."""
    folder = sprite_folder(create=True)
    for tpl in SPRITE_URLS:
        url = tpl.format(slug=_slug(name))
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=SPRITE_TIMEOUT) as r:
                data = r.read()
        except urllib.error.HTTPError:
            continue                       # 404 u otro: prueba la siguiente URL
        except Exception:
            with _dl_lock:
                _dl_stats["net_fail"] += 1
            return False
        with _dl_lock:
            _dl_stats["net_fail"] = 0
        if len(data) < 500 or not _is_image(data):
            continue
        ext = ".png" if data[:4] == b"\x89PNG" else ".jpg"
        path = os.path.join(folder, _slug(name) + ext)
        try:
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
        except Exception:
            return False
        _sprite_cache.pop(name, None)
        return True
    return False


def _download(name):
    _dl_sem.acquire()
    ok = False
    try:
        if _dl_stats["net_fail"] < NET_FAIL_LIMIT:
            ok = _fetch(name)
    finally:
        _dl_sem.release()
        with _dl_lock:
            _dl_state[name] = "ok" if ok else "fail"
            _dl_stats["done"] += 1
            _dl_stats["ok" if ok else "fail"] += 1
        if ok:
            Clock.schedule_once(lambda dt, n=name: _notify(n), 0)


def _notify(name):
    for w in _waiters.pop(name, []):
        try:
            w.load()
        except Exception:
            pass


def _start_download(name):
    with _dl_lock:
        if name in _dl_state:
            return
        _dl_state[name] = "pending"
        _dl_stats["total"] += 1
    threading.Thread(target=_download, args=(name,), daemon=True).start()


def queue_all_sprites():
    """Pone en cola los sprites que faltan de todos los Digimon."""
    if not SPRITE_AUTO_DOWNLOAD:
        return
    for d in DIGIS:
        if not find_sprite(d["name"]):
            _start_download(d["name"])


def request_sprite(name, widget):
    """Devuelve el archivo local o pide la descarga (una sola vez)."""
    path = find_sprite(name)
    if path or not SPRITE_AUTO_DOWNLOAD:
        return path
    _waiters.setdefault(name, []).append(widget)
    _start_download(name)
    return None


class Sprite(AnchorLayout):
    """Imagen del Digimon (local o descargada); si no hay, insignia de color."""

    def __init__(self, d, size_dp=50, **kw):
        super(Sprite, self).__init__(
            size_hint=(None, None), size=(dp(size_dp), dp(size_dp)), **kw)
        self.d = d
        self.size_dp = size_dp
        self.load()

    def _badge(self):
        d = self.d
        badge = HBox(bg=STAGE_COL[d["stage"]], radius=self.size_dp / 4.0,
                     size_hint=(1, 1))
        badge.add_widget(Label(text=d["name"][:2], bold=True,
                               color=(1, 1, 1, 1),
                               font_size=sp(self.size_dp * 0.40)))
        return badge

    def load(self):
        self.clear_widgets()
        path = request_sprite(self.d["name"], self)
        img = None
        if path:
            try:
                try:
                    img = Image(source=path, fit_mode="contain")
                except Exception:
                    img = Image(source=path, allow_stretch=True,
                                keep_ratio=True)
                img.reload()
            except Exception:
                img = None
        self.add_widget(img if img is not None else self._badge())


class Meter(BoxLayout):
    """Barra de 4 segmentos que marca la dificultad."""

    def __init__(self, lvl, **kw):
        super(Meter, self).__init__(
            orientation="horizontal", size_hint_y=None, height=dp(10),
            spacing=dp(4), **kw)
        for i in range(4):
            self.add_widget(HBox(
                bg=DIFF_COL[i] if i <= lvl else (1, 1, 1, 0.15), radius=4))


# ======================================================================
#  PANTALLAS
# ======================================================================
def top_bar(title, on_back=None, extra=None):
    bar = HBox(bg=CARD, radius=0, size_hint_y=None, height=dp(56),
               padding=(dp(8), dp(8)), spacing=dp(8))
    if on_back:
        bar.add_widget(Chip("‹ Atrás", on_tap=on_back, fixed_h=38))
    lab = Label(text=title, bold=True, font_size=sp(17), color=TXT,
                halign="left", valign="middle", shorten=True)
    lab.bind(size=lambda i, s: setattr(i, "text_size", s))
    bar.add_widget(lab)
    if extra:
        for w in extra:
            bar.add_widget(w)
    return bar


class ListScreen(Screen):
    def __init__(self, app, **kw):
        super(ListScreen, self).__init__(**kw)
        self.app = app
        self.stage_f = None
        self.type_f = None
        self.diff_f = None
        self.sort = "stage"
        self._ev = None
        self.panel_open = False
        self.chip_groups = {}

        root = BoxLayout(orientation="vertical")
        self.btn_filters = Chip("Filtros", on_tap=self.toggle_panel,
                                fixed_h=38)
        root.add_widget(top_bar(
            BAR_TITLE, extra=[self.btn_filters,
                              Chip("Guía", on_tap=app.open_guide,
                                   fixed_h=38)]))

        srow = HBox(size_hint_y=None, height=dp(54),
                    padding=(dp(10), dp(6)), spacing=dp(8))
        self.search = TextInput(
            hint_text="Buscar Digimon, tipo, etapa…", multiline=False,
            write_tab=False, font_size=sp(15),
            background_normal="", background_active="",
            background_color=CARD2, foreground_color=TXT,
            hint_text_color=MUTED, cursor_color=ACCENT,
            padding=(dp(12), dp(10)))
        self.search.bind(text=self._on_text)
        srow.add_widget(self.search)
        srow.add_widget(Chip("Borrar", on_tap=self.clear_search, fixed_h=40))
        root.add_widget(srow)

        # barra de progreso de descarga de sprites
        self.dl_box = HBox(bg=CARD, radius=0, size_hint_y=None, height=0,
                           opacity=0, padding=(dp(12), dp(6)),
                           spacing=dp(10))
        self.dl_lab = Label(text="", font_size=sp(12), color=MUTED,
                            halign="left", valign="middle", size_hint_x=0.58)
        self.dl_lab.bind(size=lambda i, sz: setattr(i, "text_size", sz))
        self.dl_pb = ProgressBar(max=1, value=0, size_hint_x=0.42)
        self.dl_box.add_widget(self.dl_lab)
        self.dl_box.add_widget(self.dl_pb)
        self._dl_hide_ev = None
        self._dl_finished = False
        root.add_widget(self.dl_box)

        # panel de filtros (colapsable)
        self.panel = VBox(pad=6, gap=2)
        self.panel.add_widget(self._chip_row(
            "Etapa", [("Todas", None)] + [(n, k) for k, n in STAGES],
            "stage_f"))
        self.panel.add_widget(self._chip_row(
            "Tipo", [("Todos", None)] + [(t, t) for t in TYPES], "type_f"))
        self.panel.add_widget(self._chip_row(
            "Dificultad", [("Todas", None)] + [(n, i) for i, n in
                                               enumerate(DIFF_NAMES)],
            "diff_f"))
        self.panel.add_widget(self._chip_row(
            "Orden", [("Por etapa", "stage"), ("A-Z", "az"),
                      ("Dificultad", "diff")], "sort"))
        self.panel_holder = BoxLayout(size_hint_y=None, height=0, opacity=0)
        self.panel.bind(height=self._panel_h)
        root.add_widget(self.panel_holder)

        self.count = WLabel(text="", color=MUTED, font_size=sp(12),
                            padding=(dp(12), 0))
        root.add_widget(self.count)

        sv = ScrollView(bar_width=dp(4), do_scroll_x=False)
        self.listbox = VBox(pad=10, gap=6)
        sv.add_widget(self.listbox)
        root.add_widget(sv)
        self.add_widget(root)
        self.refresh()

    # ---- progreso de descarga de sprites ----
    def poll_downloads(self, dt=None):
        st = dict(_dl_stats)
        total, done = st["total"], st["done"]
        if total == 0:
            return
        if done < total:
            self._dl_finished = False
            if self._dl_hide_ev is not None:
                self._dl_hide_ev.cancel()
                self._dl_hide_ev = None
            self.dl_box.height = dp(38)
            self.dl_box.opacity = 1
            self.dl_pb.max = total
            self.dl_pb.value = done
            self.dl_lab.text = "Descargando sprites… %d/%d" % (done, total)
        elif not self._dl_finished:
            self._dl_finished = True
            self.dl_pb.max = total
            self.dl_pb.value = total
            if st["fail"]:
                self.dl_lab.text = ("Sprites: %d listos, %d sin imagen"
                                    % (st["ok"], st["fail"]))
            else:
                self.dl_lab.text = "Sprites listos (%d)" % st["ok"]
            self._dl_hide_ev = Clock.schedule_once(self._hide_dl, 4)

    def _hide_dl(self, dt):
        self.dl_box.height = 0
        self.dl_box.opacity = 0
        self._dl_hide_ev = None

    # ---- filtros ----
    def _chip_row(self, label, options, attr):
        sv = ScrollView(size_hint_y=None, height=dp(42), do_scroll_y=False,
                        bar_width=0)
        row = GridLayout(rows=1, size_hint_x=None, spacing=dp(6),
                         padding=(dp(6), dp(4)))
        row.bind(minimum_width=row.setter("width"))
        row.add_widget(Label(text=label + ":", size_hint_x=None,
                             width=dp(74), color=MUTED, font_size=sp(12),
                             halign="right", valign="middle",
                             text_size=(dp(74), dp(34))))
        chips = []
        for text, val in options:
            c = Chip(text, active=(getattr(self, attr) == val))
            c.bind(on_release=lambda inst, v=val, a=attr: self._pick(a, v))
            chips.append((c, val))
            row.add_widget(c)
        self.chip_groups[attr] = chips
        sv.add_widget(row)
        return sv

    def _pick(self, attr, val):
        setattr(self, attr, val)
        for c, v in self.chip_groups[attr]:
            c.set_active(v == val)
        self.refresh()

    def _panel_h(self, inst, h):
        if self.panel_open:
            self.panel_holder.height = h

    def toggle_panel(self):
        self.panel_open = not self.panel_open
        self.panel_holder.clear_widgets()
        if self.panel_open:
            self.panel_holder.add_widget(self.panel)
            self.panel_holder.height = self.panel.height
            self.panel_holder.opacity = 1
        else:
            self.panel_holder.height = 0
            self.panel_holder.opacity = 0
        self.btn_filters.set_active(self.panel_open)

    def clear_search(self):
        self.search.text = ""

    def _on_text(self, *a):
        if self._ev is not None:
            self._ev.cancel()
        self._ev = Clock.schedule_once(self.refresh, SEARCH_DELAY)

    # ---- lista ----
    def _match(self, d, q):
        if self.stage_f and d["stage"] != self.stage_f:
            return False
        if self.type_f and d["type"] != self.type_f:
            return False
        if self.diff_f is not None and d["lvl"] != self.diff_f:
            return False
        if q:
            hay = fold(" ".join([d["name"], d["type"], STAGE_NAME[d["stage"]],
                                 DIFF_NAMES[d["lvl"]]]))
            if q not in hay:
                return False
        return True

    def refresh(self, *a):
        q = fold(self.search.text.strip())
        items = [d for d in DIGIS if self._match(d, q)]
        box = self.listbox
        box.clear_widgets()
        self.count.text = "%d de %d Digimon" % (len(items), len(DIGIS))
        if not items:
            box.add_widget(WLabel(
                text="Sin resultados. Prueba otra búsqueda o quita filtros.",
                color=MUTED, halign="center"))
            return
        if self.sort == "stage":
            for sk, sn in STAGES:
                grp = [d for d in items if d["stage"] == sk]
                if not grp:
                    continue
                box.add_widget(self._header(sk, sn, len(grp)))
                for d in grp:
                    box.add_widget(self._row(d))
        else:
            if self.sort == "az":
                items.sort(key=lambda d: fold(d["name"]))
            else:
                items.sort(key=lambda d: (d["lvl"], d["score"],
                                          fold(d["name"])))
            for d in items:
                box.add_widget(self._row(d))

    def _header(self, sk, sn, n):
        h = HBox(size_hint_y=None, height=dp(34), padding=(dp(4), dp(6)),
                 spacing=dp(8))
        h.add_widget(HBox(bg=STAGE_COL[sk], radius=3, size_hint=(None, 1),
                          width=dp(5)))
        lab = Label(text="%s  ·  %d" % (sn.upper(), n), bold=True,
                    font_size=sp(13), color=STAGE_COL[sk], halign="left",
                    valign="middle")
        lab.bind(size=lambda i, s: setattr(i, "text_size", s))
        h.add_widget(lab)
        return h

    def _row(self, d):
        r = TapBox(bg=CARD, radius=12, size_hint_y=None, height=dp(66),
                   padding=dp(8), spacing=dp(10))
        r.add_widget(Sprite(d, 50))
        col = BoxLayout(orientation="vertical")
        n = Label(text=d["name"] + ("  *" if (d["ap"] or d["unk"]) else ""),
                  bold=True, font_size=sp(16), color=TXT, halign="left",
                  valign="bottom")
        n.bind(size=lambda i, s: setattr(i, "text_size", s))
        sub = Label(text="%s · %s" % (STAGE_NAME[d["stage"]], d["type"]),
                    font_size=sp(12), color=MUTED, halign="left",
                    valign="top")
        sub.bind(size=lambda i, s: setattr(i, "text_size", s))
        col.add_widget(n)
        col.add_widget(sub)
        r.add_widget(col)
        anc = AnchorLayout(size_hint_x=None, width=dp(104),
                           anchor_x="right", anchor_y="center")
        anc.add_widget(Pill(DIFF_NAMES[d["lvl"]], DIFF_COL[d["lvl"]],
                            DIFF_FG[d["lvl"]], 12))
        r.add_widget(anc)
        r.bind(on_release=lambda *_: self.app.open_detail(d["name"]))
        return r


class KV(BoxLayout):
    def __init__(self, k, v, vcol=TXT, **kw):
        super(KV, self).__init__(orientation="horizontal", size_hint_y=None,
                                 spacing=dp(8), **kw)
        self.k = WLabel(text=k, color=MUTED, size_hint_x=0.42,
                        font_size=sp(14))
        self.v = WLabel(text=v, color=vcol, size_hint_x=0.58, bold=True,
                        halign="right", font_size=sp(14))
        self.add_widget(self.k)
        self.add_widget(self.v)
        self.k.bind(height=self._u)
        self.v.bind(height=self._u)
        self._u()

    def _u(self, *a):
        self.height = max(self.k.height, self.v.height) + dp(4)


class DetailScreen(Screen):
    def __init__(self, app, **kw):
        super(DetailScreen, self).__init__(**kw)
        self.app = app
        root = BoxLayout(orientation="vertical")
        self.title_lab = Label(text="", bold=True, font_size=sp(17),
                               color=TXT, halign="left", valign="middle",
                               shorten=True)
        self.title_lab.bind(size=lambda i, s: setattr(i, "text_size", s))
        bar = HBox(bg=CARD, radius=0, size_hint_y=None, height=dp(56),
                   padding=(dp(8), dp(8)), spacing=dp(8))
        bar.add_widget(Chip("‹ Atrás", on_tap=app.go_back, fixed_h=38))
        bar.add_widget(self.title_lab)
        root.add_widget(bar)
        self.sv = ScrollView(bar_width=dp(4), do_scroll_x=False)
        self.box = VBox(pad=10, gap=10)
        self.sv.add_widget(self.box)
        root.add_widget(self.sv)
        self.add_widget(root)

    def _section(self, title, color=ACCENT):
        s = VBox(bg=CARD, pad=12, gap=6)
        s.add_widget(WLabel(text=title, bold=True, color=color,
                            font_size=sp(15)))
        return s

    def _links(self, names):
        g = GridLayout(cols=2, size_hint_y=None, spacing=dp(6))
        g.bind(minimum_height=g.setter("height"))
        for n in names:
            d = BY_NAME[n]
            g.add_widget(Chip(n, on_tap=lambda nn=n: self.app.open_detail(nn),
                              base=CARD2, stretch=True, fixed_h=38))
        return g

    def show(self, name):
        d = BY_NAME[name]
        self.title_lab.text = name
        box = self.box
        box.clear_widgets()
        lvl = d["lvl"]

        # --- cabecera ---
        hero = VBox(bg=CARD, pad=12, gap=8)
        top = HBox(size_hint_y=None, height=dp(100), spacing=dp(12))
        top.add_widget(Sprite(d, 96))
        info = BoxLayout(orientation="vertical", spacing=dp(2))
        nm = Label(text=name, bold=True, font_size=sp(24), color=TXT,
                   halign="left", valign="middle")
        nm.bind(size=lambda i, s: setattr(i, "text_size", s))
        sb = Label(text="%s · Tipo %s" % (STAGE_NAME[d["stage"]], d["type"]),
                   font_size=sp(13), color=STAGE_COL[d["stage"]],
                   halign="left", valign="middle")
        sb.bind(size=lambda i, s: setattr(i, "text_size", s))
        info.add_widget(nm)
        info.add_widget(sb)
        top.add_widget(info)
        hero.add_widget(top)
        box.add_widget(hero)

        # --- dificultad ---
        dif = VBox(bg=DIFF_COL[lvl], pad=12, gap=6)
        dif.add_widget(WLabel(
            text="Dificultad de obtención: " + DIFF_NAMES[lvl]
                 + ("  (estimada)" if d["unk"] else ""),
            bold=True, font_size=sp(18), color=DIFF_FG[lvl]))
        dif.add_widget(Meter(lvl))
        for r in d["why"]:
            dif.add_widget(WLabel(text="• " + r, color=DIFF_FG[lvl],
                                  font_size=sp(13)))
        box.add_widget(dif)

        if d["ap"] or d["unk"]:
            warn = VBox(bg=CARD, pad=12, gap=4)
            warn.add_widget(WLabel(
                text="Datos parciales o aproximados", bold=True, color=WARN,
                font_size=sp(14)))
            warn.add_widget(WLabel(
                text=d["note"] or "No pude verificar los requisitos exactos "
                "de este Digimon en las guías consultadas. Usa la dificultad "
                "solo como referencia.", color=TXT, font_size=sp(13)))
            box.add_widget(warn)

        if d["egg"]:
            s = self._section("Cómo empezar")
            s.add_widget(WLabel(
                text="Es el Digimon con el que empiezas si eliges este "
                     "huevo: %s. Evoluciona solo tras ~%d horas." % (
                         d["egg"].lower(), WAIT_H["T"])))
            box.add_widget(s)

        if d["special"]:
            s = self._section("Evolución especial", WARN)
            s.add_widget(WLabel(text=d["special"], font_size=sp(14)))
            box.add_widget(s)

        # --- requisitos ---
        if d["stage"] in ("C", "U") and (d["st"] or not d["special"]):
            self._requirements(d)
        elif d["stage"] == "R" and d["st"]:
            self._rookie_req(d)
        elif d["stage"] == "T":
            s = self._section("Requisitos")
            s.add_widget(WLabel(
                text="Evoluciona solo tras %d horas como In-Training 1. "
                     "Consejo: sube todos los stats a 100 y HP/MP para "
                     "prepararlo." % WAIT_H["T"]))
            box.add_widget(s)

        # --- consejos ---
        tips = how_to_tips(d)
        if tips and d["stage"] in ("R", "C", "U"):
            s = self._section("Cómo conseguirlo")
            for t in tips:
                s.add_widget(WLabel(text="• " + t, font_size=sp(13)))
            box.add_widget(s)

        # --- relaciones ---
        if d["frm"]:
            s = self._section("Evoluciona desde")
            if d["name"] == "Vademon":
                s.add_widget(WLabel(text="Cualquier Champion (ver evolución "
                                         "especial)."))
            elif set(d["frm"]) == set(R9):
                s.add_widget(WLabel(text="Cualquier Rookie."))
            else:
                s.add_widget(self._links(d["frm"]))
            box.add_widget(s)
        if d["to"]:
            s = self._section("Puede evolucionar a")
            s.add_widget(self._links(d["to"]))
            box.add_widget(s)

        self.sv.scroll_y = 1

    def _stats_grid(self, d):
        g = GridLayout(cols=3, size_hint_y=None, spacing=dp(6),
                       height=dp(2 * 58 + 6))
        for k, label in STAT_KEYS:
            cell = HBox(bg=CARD2, radius=10, orientation="vertical",
                        padding=dp(6))
            v = d["st"].get(k)
            cell.add_widget(Label(text=label, font_size=sp(11), color=MUTED))
            cell.add_widget(Label(
                text=str(v) if v else "—", bold=True, font_size=sp(17),
                color=TXT if v else MUTED))
            g.add_widget(cell)
        return g

    def _rookie_req(self, d):
        s = self._section("Requisitos para evolucionar a %s" % d["name"])
        s.add_widget(WLabel(
            text="Viene de un In-Training 2 tras %d horas. Para los Rookie "
                 "basta que UNO de los stats marcados sea el más alto de tu "
                 "Digimon (HP y MP se comparan divididos entre 10); los "
                 "valores son los mínimos exactos del juego." % WAIT_H["R"],
            color=MUTED, font_size=sp(12)))
        s.add_widget(WLabel(text="Stats mínimos", bold=True,
                            font_size=sp(13), color=TXT))
        s.add_widget(self._stats_grid(d))
        s.add_widget(KV("Peso", "10–20 g"))
        s.add_widget(KV("Errores de cuidado", "Sin límite (≥0)"))
        s.add_widget(WLabel(text="Bonus (cumple al menos UNO)", bold=True,
                            font_size=sp(13), color=TXT))
        s.add_widget(WLabel(text="• Digimon actual: %s" % d["key"],
                            font_size=sp(14)))
        self.box.add_widget(s)

    def _requirements(self, d):
        s = self._section("Requisitos para evolucionar a %s" % d["name"])
        wait = d["wait"] or WAIT_H.get(d["stage"])
        s.add_widget(WLabel(
            text="Regla general: hay que cumplir 3 de 4 grupos — Stats, "
                 "Peso, Errores de cuidado y Bonus (en el bonus basta UNA "
                 "condición).", color=MUTED, font_size=sp(12)))
        if d["unk"]:
            s.add_widget(WLabel(
                text="No hay valores verificados para este Digimon en las "
                     "guías consultadas.", color=WARN, font_size=sp(13)))
            self.box.add_widget(s)
            return
        # stats
        s.add_widget(WLabel(text="Stats mínimos", bold=True,
                            font_size=sp(13), color=TXT))
        s.add_widget(self._stats_grid(d))
        # peso y cuidado
        if d["w"] is not None:
            lo, hi = weight_range(d["w"])
            s.add_widget(KV("Peso", "%d–%d g  (%d ±5)" % (lo, hi, d["w"])))
        else:
            s.add_widget(KV("Peso", "Sin requisito"))
        s.add_widget(KV("Errores de cuidado", care_txt(d["care"])))
        # bonus
        bonus = []
        if d["key"]:
            bonus.append("Digimon actual: %s" % d["key"])
        if d["dis"]:
            bonus.append("Disciplina ≥%d%%" % d["dis"])
        if d["hap"]:
            bonus.append("Felicidad ≥%d%%" % d["hap"])
        if d["bat"]:
            bonus.append("Batallas %s" % bat_txt(d["bat"]))
        if d["tech"]:
            bonus.append("Técnicas ≥%d" % d["tech"])
        if bonus:
            s.add_widget(WLabel(text="Bonus (cumple al menos UNO)", bold=True,
                                font_size=sp(13), color=TXT))
            for b in bonus:
                s.add_widget(WLabel(text="• " + b, font_size=sp(14),
                                    color=TXT))
        # extras
        if d["item"]:
            s.add_widget(KV("Objeto de digievolución", d["item"]))
        if d["fin"]:
            s.add_widget(KV("Técnica final", d["fin"]))
        if wait:
            s.add_widget(KV("Tiempo mínimo en la etapa previa",
                            "%d h (%.0f días)" % (wait, wait / 24.0)))
        self.box.add_widget(s)


GUIDE = [
    ("Cómo evoluciona un Digimon", [
        "Cada evolución pide cumplir 3 de 4 grupos: Stats, Peso, Errores de "
        "cuidado y Bonus.",
        "Stats: debes igualar o superar TODOS los stats listados (los que "
        "no aparecen no cuentan).",
        "Peso: debe estar dentro de ±5 g del objetivo.",
        "Errores de cuidado: puede ser un máximo (≤) o un mínimo (≥).",
        "Bonus: basta cumplir UNA condición (Digimon actual, Disciplina, "
        "Felicidad, Batallas o Técnicas).",
        "Si cumples los grupos pero tu Digimon aún no llegó al tiempo "
        "mínimo, evolucionará cuando llegue ese momento."]),
    ("Tiempos mínimos", [
        "In-Training 1 → In-Training 2: ~6 h.",
        "In-Training 2 → Rookie: 24 h.",
        "Rookie → Champion: 72 h (3 días).",
        "Champion → Ultimate: 144 h (6 días).",
        "El contador se reinicia con cada evolución."]),
    ("Errores de cuidado", [
        "Se cuenta 1 por: dejar caca en el suelo, no alimentar al Digimon "
        "durante unos 90 minutos de juego tras pedir comida, o no dejarlo "
        "dormir un ciclo completo.",
        "Si el contador del entrenamiento llega a 0 (o al saltarte tiempo con "
        "combates o descansos) puedes recibir 2 errores en vez de 1.",
        "El contador se reinicia con cada evolución."]),
    ("Evoluciones especiales", [
        "Numemon: es la evolución por defecto de un Rookie que no cumple "
        "nada más.",
        "Sukamon: ocurre si la barra de caca se llena; se revierte con King "
        "Sukamon en Trash Mountain.",
        "Nanimon: regaña a tu Digimon con Felicidad y Disciplina en 0.",
        "Vademon: evolución por defecto de un Champion: 50% a las 240 h "
        "al elogiar o regañar, y seguro a las 360 h sin otra evolución.",
        "Devimon: un Angemon con Disciplina <50% puede transformarse al "
        "perder un combate."]),
    ("Atajos útiles", [
        "Elogiar (Praise) sube Felicidad. Regañar (Scold) sube Disciplina.",
        "Forzar comida sube el Peso; usa buena comida para bajar menos la "
        "Felicidad.",
        "Las técnicas solo se aprenden si el rival las usa en la pelea."]),
    ("Dificultad de obtención", [
        "Fácil: requisitos poco exigentes.",
        "Intermedio: algunos requisitos estrictos (poco margen en errores de "
        "cuidado, peso o bonus).",
        "Difícil: combina varios requisitos estrictos o stats altos.",
        "Muy difícil: stats muy altos más condiciones extremas (0 errores, "
        "0 batallas, +15 errores, +100 batallas, etc.).",
        "La dificultad es una estimación calculada a partir de los "
        "requisitos de cada ficha."]),
    ("Sprites", [
        "Las imágenes se descargan solas la primera vez que abres la app "
        "(necesita internet) y quedan guardadas en la carpeta 'sprites' "
        "junto a main.py. Si alguna no se puede descargar, verás una "
        "insignia de color. También puedes poner tus propias imágenes con "
        "el nombre del Digimon en minúsculas (greymon.png)."]),
    ("Fuentes", [
        "Guías de GameFAQs (SydMontague, Alitheiaa, IPezzini), Almar's "
        "Guides y la wiki Grindosaur (datos e imágenes). Las guías pueden diferir en algunos "
        "valores; los Digimon con datos parciales llevan aviso."]),
]


class GuideScreen(Screen):
    def __init__(self, app, **kw):
        super(GuideScreen, self).__init__(**kw)
        root = BoxLayout(orientation="vertical")
        root.add_widget(top_bar("Guía de evolución", on_back=app.go_back))
        sv = ScrollView(bar_width=dp(4), do_scroll_x=False)
        box = VBox(pad=10, gap=10)
        for title, paras in GUIDE:
            s = VBox(bg=CARD, pad=12, gap=6)
            s.add_widget(WLabel(text=title, bold=True, color=ACCENT,
                                font_size=sp(15)))
            for p in paras:
                s.add_widget(WLabel(text=p, font_size=sp(13)))
            box.add_widget(s)
        sv.add_widget(box)
        root.add_widget(sv)
        self.add_widget(root)


class DigiApp(App):
    title = APP_TITLE

    def build(self):
        Window.clearcolor = BG
        Window.softinput_mode = "pan"
        self.history = []
        self.sm = ScreenManager(transition=NoTransition())
        self.list_s = ListScreen(self, name="list")
        self.detail_s = DetailScreen(self, name="detail")
        self.guide_s = GuideScreen(self, name="guide")
        for s in (self.list_s, self.detail_s, self.guide_s):
            self.sm.add_widget(s)
        Window.bind(on_keyboard=self._on_key)
        return self.sm

    def on_start(self):
        Clock.schedule_interval(self.list_s.poll_downloads, 0.25)
        Clock.schedule_once(lambda dt: queue_all_sprites(), 0.4)

    # ---- navegación ----
    def open_detail(self, name):
        self.history.append(("detail", name))
        self.detail_s.show(name)
        self.sm.current = "detail"

    def open_guide(self):
        self.history.append(("guide", None))
        self.sm.current = "guide"

    def go_back(self):
        if self.history:
            self.history.pop()
        if self.history:
            kind, name = self.history[-1]
            if kind == "detail":
                self.detail_s.show(name)
                self.sm.current = "detail"
            else:
                self.sm.current = "guide"
        else:
            self.sm.current = "list"

    def _on_key(self, window, key, *args):
        if key in (27, 1001):          # botón Atrás de Android
            if self.sm.current != "list":
                self.go_back()
                return True
            if self.list_s.panel_open:
                self.list_s.toggle_panel()
                return True
        return False


if __name__ == "__main__":
    DigiApp().run()
