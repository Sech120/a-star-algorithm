import networkx as nx
import heapq
import itertools
import math
import unicodedata
from flask import Flask, render_template, request, session, make_response, url_for, redirect
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path
import json
import os

# Coordenadas (latitud, longitud) de cada estacion, obtenidas de Wikidata.
# Se usan para calcular la heuristica: la distancia en linea recta hasta el destino.
COORDENADAS = {
    "Kungstradgarden": (59.330833, 18.070994),
    "T-Centralen": (59.331667, 18.060833),
    "Radhuset": (59.330150, 18.044240),
    "Fridhemsplan": (59.333721, 18.029047),
    "Stadshagen": (59.337222, 18.017778),
    "Vastra Skogen": (59.347500, 18.003889),
    "Solna Centrum": (59.359090, 17.998630),
    "Huvudsta": (59.349444, 17.985556),
    "Solna Strand": (59.354167, 17.973889),
    "Sundbybergs Centrum": (59.360833, 17.970556),
    "Abrahamsberg": (59.336400, 17.954200),
    "Stora Mossen": (59.334722, 17.965000),
    "Alvik": (59.333430, 17.982050),
    "Kristineberg": (59.332500, 18.004167),
    "Thorildsplan": (59.331389, 18.014722),
    "S:t Eriksplan": (59.340544, 18.037215),
    "Odenplan": (59.342778, 18.048889),
    "Radmansgatan": (59.340278, 18.058611),
    "Hotorget": (59.335500, 18.063600),
    "Gamla Stan": (59.323320, 18.066980),
    "Slussen": (59.319444, 18.072222),
    "Medborgarplatsen": (59.315200, 18.072800),
    "Skanstull": (59.307778, 18.075833),
    "Gullmarsplan": (59.298333, 18.080833),
    "Globen": (59.294167, 18.077222),
    "Skarmirbrink": (59.295639, 18.089806),
    "Ropsten": (59.357222, 18.101667),
    "Gardet": (59.345833, 18.098889),
    "Karlaplan": (59.338611, 18.090556),
    "Ostermalmstorg": (59.335000, 18.074028),
    "Bergshmarma": (59.381500, 18.036528),
    "Universitet": (59.365694, 18.054722),
    "Tekniska Hogskolan": (59.345833, 18.071389),
    "Stadion": (59.343056, 18.081111),
    "Mariatorget": (59.317120, 18.060490),
    "Zinkensdamm": (59.317778, 18.050000),
    "Liljeholmen": (59.310278, 18.022500),
    "Aspudden": (59.305556, 18.000833),
    "Axelsberg": (59.304333, 17.974722),
    "Midsommarkransen": (59.301700, 18.011100),
    "Telefonplan": (59.298056, 17.996944),
    "Solna Stadion": (59.365000, 18.010278),
    "Solna Business Park": (59.359222, 17.979861),
    "Karlsbodavagen": (59.355972, 17.961528),
    "Trekanten": (59.314278, 18.018056),
    "Arstadal": (59.305833, 18.025556),
    "Arstaberg": (59.299250, 18.029640),
    "Valla Torg": (59.295000, 18.048611),
    "Luma": (59.304167, 18.095900),
    "Sickla Udde": (59.306250, 18.108889),
    "Sickla": (59.306806, 18.121250),
    "Stockholm Sodra": (59.313690, 18.062450),
}

# Clase que albergara todos los nodos de nuestro grafo. Siempre que se trabaje con nodos, se trabajará con esta clase.
class Node:
    def __init__(self, name, f=0, g=0, h=0, padre=None, linea="", gAcumulada=0, coste=0, transbordos=0):
        self.name = name
        self.f = f                      # f(n) = coste(n) + h(n)
        self.g = g                      # distancia del ultimo tramo recorrido (metros)
        self.h = h                      # heuristica: distancia estimada hasta el destino (metros)
        self.padre = padre
        self.linea = linea              # linea por la que se llega a esta estacion
        self.gAcumulada = gAcumulada    # distancia real recorrida desde el origen (metros)
        self.coste = coste              # g(n) de A*: gAcumulada + penalizaciones por transbordo
        self.transbordos = transbordos  # cambios de linea hechos hasta llegar aqui

    def __lt__(self, other):
        return self.f < other.f

# Crear aristas en el grafo bidireccionales.
# Se usa la linea como clave porque un mismo tramo puede pertenecer a varias lineas
# (por ejemplo, T-Centralen - Gamla Stan es de la linea verde y de la roja).
def agregar_arista(G, u, v, g, h, linea):
    G.add_edge(u, v, key=linea, g=g, h=h, l=linea)
    G.add_edge(v, u, key=linea, g=g, h=h, l=linea)

def agregar_nodo(name, f=0, g=0, h=0, padre=None, linea="", gAcumulada=0):
    return Node(name, f, g, h, padre, linea, gAcumulada)

# Crea el grafo de cero cada vez que se inicia la aplicacion. Se encuentran todos los nodos y aristas con sus respectivos valores
def crear_grafo():
    # MultiDiGraph permite varias aristas (una por linea) entre el mismo par de estaciones
    G = nx.MultiDiGraph()
    nodes = [
        agregar_nodo("Kungstradgarden"), agregar_nodo("T-Centralen"),
        agregar_nodo("Radhuset"), agregar_nodo("Fridhemsplan"),
        agregar_nodo("Stadshagen"), agregar_nodo("Vastra Skogen"), agregar_nodo("Solna Centrum"),
        agregar_nodo("Huvudsta"), agregar_nodo("Solna Strand"),
        agregar_nodo("Sundbybergs Centrum"), agregar_nodo("Abrahamsberg"),
        agregar_nodo("Stora Mossen"), agregar_nodo("Alvik"),
        agregar_nodo("Kristineberg"), agregar_nodo("Thorildsplan"),
        agregar_nodo("S:t Eriksplan"), agregar_nodo("Odenplan"),
        agregar_nodo("Radmansgatan"), agregar_nodo("Hotorget"),
        agregar_nodo("Gamla Stan"), agregar_nodo("Slussen"),
        agregar_nodo("Medborgarplatsen"), agregar_nodo("Skanstull"),
        agregar_nodo("Gullmarsplan"), agregar_nodo("Globen"),
        agregar_nodo("Skarmirbrink"), agregar_nodo("Ropsten"),
        agregar_nodo("Gardet"), agregar_nodo("Karlaplan"),
        agregar_nodo("Ostermalmstorg"), agregar_nodo("Bergshmarma"),
        agregar_nodo("Universitet"), agregar_nodo("Tekniska Hogskolan"),
        agregar_nodo("Stadion"), agregar_nodo("Mariatorget"),
        agregar_nodo("Zinkensdamm"), agregar_nodo("Liljeholmen"),
        agregar_nodo("Aspudden"), agregar_nodo("Axelsberg"),
        agregar_nodo("Midsommarkransen"), agregar_nodo("Telefonplan"),
        agregar_nodo("Solna Stadion"), agregar_nodo("Solna Business Park"),
        agregar_nodo("Karlsbodavagen"), agregar_nodo("Trekanten"),
        agregar_nodo("Arstadal"), agregar_nodo("Arstaberg"),
        agregar_nodo("Valla Torg"), agregar_nodo("Luma"),
        agregar_nodo("Sickla Udde"), agregar_nodo("Sickla"),
        agregar_nodo("Stockholm Sodra")
    ]

    # Las aristas tendran como atributos en origen, destino, la g, la h y la linea a la que pertenece
    edges = [
        agregar_arista(G, "Kungstradgarden", "T-Centralen", 570.65, 574, "Azul"),
        agregar_arista(G, "T-Centralen", "Radhuset", 1001, 990, "Azul"),
        agregar_arista(G, "Radhuset", "Fridhemsplan", 983.52, 952.28, "Azul"),
        agregar_arista(G, "Fridhemsplan", "Stadshagen", 1118, 1115, "Azul"),
        agregar_arista(G, "Stadshagen", "Vastra Skogen", 1120, 1118, "Azul"),
        agregar_arista(G, "Vastra Skogen", "Solna Centrum", 1410, 1330, "Azul"),
        agregar_arista(G, "Vastra Skogen", "Huvudsta", 1130, 1120, "Azul"),
        agregar_arista(G, "Huvudsta", "Solna Strand", 876.02, 859.76, "Azul"),
        agregar_arista(G, "Solna Strand", "Sundbybergs Centrum", 806.14, 790.85, "Azul"),
        agregar_arista(G, "Abrahamsberg", "Stora Mossen", 715.91, 715.91, "Verde"),
        agregar_arista(G, "Stora Mossen", "Alvik", 980.96, 906.67, "Verde"),
        agregar_arista(G, "Alvik", "Kristineberg", 1220, 1190, "Verde"),
        agregar_arista(G, "Kristineberg", "Thorildsplan", 704.64, 696.74, "Verde"),
        agregar_arista(G, "Thorildsplan", "Fridhemsplan", 942.02, 926.57, "Verde"),
        agregar_arista(G, "Fridhemsplan", "S:t Eriksplan", 844.16, 842.72, "Verde"),
        agregar_arista(G, "S:t Eriksplan", "Odenplan", 937.32, 816.62, "Verde"),
        agregar_arista(G, "Odenplan", "Radmansgatan", 657.47, 592.1, "Verde"),
        agregar_arista(G, "Radmansgatan", "Hotorget", 612.52, 611.89, "Verde"),
        agregar_arista(G, "Hotorget", "T-Centralen", 374.72, 367.65, "Verde"),
        agregar_arista(G, "T-Centralen", "Gamla Stan", 1220, 1020, "Verde"),
        agregar_arista(G, "Gamla Stan", "Slussen", 498.97, 496.7, "Verde"),
        agregar_arista(G, "Slussen", "Medborgarplatsen", 566.99, 565.31, "Verde"),
        agregar_arista(G, "Medborgarplatsen", "Skanstull", 739.74, 739.63, "Verde"),
        agregar_arista(G, "Skanstull", "Gullmarsplan", 1021, 1020, "Verde"),
        agregar_arista(G, "Gullmarsplan", "Globen", 615.4, 583.88, "Verde"),
        agregar_arista(G, "Gullmarsplan", "Skarmirbrink", 686.07, 655.42, "Verde"),
        agregar_arista(G, "Ropsten", "Gardet", 1210, 1060, "Roja"),
        agregar_arista(G, "Gardet", "Karlaplan", 1100, 1050, "Roja"),
        agregar_arista(G, "Karlaplan", "Ostermalmstorg", 1230, 1190, "Roja"),
        agregar_arista(G, "Bergshmarma", "Universitet", 2150, 2050, "Roja"),
        agregar_arista(G, "Universitet", "Tekniska Hogskolan", 2500, 2400, "Roja"),
        agregar_arista(G, "Tekniska Hogskolan", "Stadion", 660, 638, "Roja"),
        agregar_arista(G, "Stadion", "Ostermalmstorg", 1240, 987.86, "Roja"),
        agregar_arista(G, "Ostermalmstorg", "T-Centralen", 954.87, 872.99, "Roja"),
        agregar_arista(G, "T-Centralen", "Gamla Stan", 1220, 1020, "Roja"),
        agregar_arista(G, "Gamla Stan", "Slussen", 498.97, 496.7, "Roja"),
        agregar_arista(G, "Slussen", "Mariatorget", 1070, 856.7, "Roja"),
        agregar_arista(G, "Mariatorget", "Zinkensdamm", 404.28, 404.28, "Roja"),
        agregar_arista(G, "Zinkensdamm", "Liljeholmen", 1890, 1810, "Roja"),
        agregar_arista(G, "Liljeholmen", "Aspudden", 1280, 1260, "Roja"),
        agregar_arista(G, "Aspudden", "Axelsberg", 1575, 1570, "Roja"),
        agregar_arista(G, "Liljeholmen", "Midsommarkransen", 1120, 1080, "Roja"),
        agregar_arista(G, "Midsommarkransen", "Telefonplan", 962.02, 937.02, "Roja"),
        agregar_arista(G, "Solna Stadion", "Solna Centrum", 771.8, 715.89, "Naranja"),
        agregar_arista(G, "Solna Centrum", "Solna Business Park", 1180, 1000, "Naranja"),
        agregar_arista(G, "Solna Business Park", "Sundbybergs Centrum", 645.49, 492.55, "Naranja"),
        agregar_arista(G, "Sundbybergs Centrum", "Karlsbodavagen", 1070, 736.13, "Naranja"),
        agregar_arista(G, "Karlsbodavagen", "Alvik", 2910, 2701, "Naranja"),
        agregar_arista(G, "Alvik", "Trekanten", 3590, 3070, "Naranja"),
        agregar_arista(G, "Trekanten", "Liljeholmen", 630.5, 553.12, "Naranja"),
        agregar_arista(G, "Liljeholmen", "Arstadal", 644.28, 527.64, "Naranja"),
        agregar_arista(G, "Arstadal", "Arstaberg", 797.81, 766.18, "Naranja"),
        agregar_arista(G, "Arstaberg", "Valla Torg", 1200, 1160, "Naranja"),
        agregar_arista(G, "Valla Torg", "Globen", 1680, 1610, "Naranja"),
        agregar_arista(G, "Globen", "Gullmarsplan", 615.4, 583.88, "Naranja"),
        agregar_arista(G, "Gullmarsplan", "Luma", 1300, 1050, "Naranja"),
        agregar_arista(G, "Luma", "Sickla Udde", 1020, 754.08, "Naranja"),
        agregar_arista(G, "Sickla Udde", "Sickla", 855.42, 738.29, "Naranja"),
        agregar_arista(G, "Sundbybergs Centrum", "Odenplan", 5040, 4920, "Rosa"),
        agregar_arista(G, "Solna Stadion", "Odenplan", 3600, 3320, "Rosa"),
        agregar_arista(G, "Odenplan", "T-Centralen", 1700, 1450, "Rosa"),
        agregar_arista(G, "T-Centralen", "Stockholm Sodra", 2150, 1860, "Rosa"),
        agregar_arista(G, "Stockholm Sodra", "Arstaberg", 2700, 2540, "Rosa")
    ]

    G.graph['factor_heuristica'] = calcular_factor_heuristica(G)
    return G, nodes

# Distancia en linea recta entre dos estaciones, en metros (formula de Haversine)
def distancia_linea_recta(origen, destino):
    radio_tierra = 6371000
    lat1, lon1 = map(math.radians, COORDENADAS[origen])
    lat2, lon2 = map(math.radians, COORDENADAS[destino])
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * radio_tierra * math.asin(math.sqrt(a))

# Para que A* encuentre siempre la ruta optima, la heuristica no puede sobreestimar nunca
# la distancia que queda. Las distancias g de los tramos estan medidas a mano y en algunos
# tramos salen algo menores que la linea recta entre las coordenadas. Por eso la linea recta
# se multiplica por el menor cociente g / linea recta de todos los tramos (como mucho 1).
# Asi, en cualquier tramo, factor * linea recta <= g, y por la desigualdad triangular
# h(n) nunca supera el coste real hasta el destino (heuristica admisible y consistente).
def calcular_factor_heuristica(G):
    factor = 1.0
    for u, v, datos in G.edges(data=True):
        recta = distancia_linea_recta(u, v)
        if recta > 0:
            factor = min(factor, datos['g'] / recta)
    return factor

# Heuristica h(n): distancia en linea recta desde la estacion hasta el destino, ajustada por el factor
def heuristica(G, estacion, destino):
    return G.graph['factor_heuristica'] * distancia_linea_recta(estacion, destino)

# Funcion auxiliar para paras de distancias a tiempos.
# Para ser lo mas concreto posible, se calcula el tiempo empleado en recorrer una distancia dependiendo de la linea en la que esta
def convertir_distancia_a_tiempo(distancia, linea):
    velocidades = {
        "Azul": 40.93,
        "Roja": 35.92,
        "Verde": 29.60,
        "Naranja": 60,
        "Rosa": 60
    }
    velocidad = velocidades[linea]  # Obtener la velocidad para la línea dada
    distancia=distancia / 1000
    tiempo_horas = distancia / velocidad  # Tiempo en horas
    tiempo_minutos = tiempo_horas * 60  # Convertir a minutos
    return tiempo_minutos

# Metodo para añadir una penalizacion si se cambia de una linea de metro a otra de tren y viceversa
def calcular_penalizacion_distancia(linea_actual, linea_nueva):
    # Definir las líneas de tren y metro
    lineas_tren = {"Naranja", "Rosa"}
    lineas_metro = {"Verde", "Roja", "Azul"}
    
    # Verificar si hay un transbordo entre tren y metro
    if (linea_actual in lineas_tren and linea_nueva in lineas_metro) or (linea_actual in lineas_metro and linea_nueva in lineas_tren):
        return 1000
    return 0

# Funcion para calcular el tiempo de transbordos. Tambien se tiene en cuenta si se esta en horarios de fuera de servicio
def calcular_tiempo_espera(hora_actual, dia_actual, linea,horarios,cont):
    dia_actual=conversor_dia(dia_actual)
    horarios_linea = horarios['lineas'][linea]['dias'][dia_actual]
    hora_salida_dt = datetime.strptime(hora_actual.strftime('%H:%M'), '%H:%M')

    # Franjas horarias en las que no hay servicio
    sin_servicio = {
        "Azul": [("00:51", "05:06")],
        "Roja": [("00:45", "05:00")],
        "Verde": [("00:31", "05:16")],
        "Naranja": [("01:51", "05:30")],
        "Rosa": [("01:51", "05:30")]
    }
    
    # Si es fin de semana, actualizar las franjas horarias de las líneas Naranja y Rosa
    # (dia_actual ya esta traducido al español por conversor_dia)
    if dia_actual in ["Sabado", "Domingo"]:
        sin_servicio["Naranja"] = [("02:21", "06:00")]
        sin_servicio["Rosa"] = [("02:21", "06:00")]

    # Verificar si la hora_salida está dentro de alguna franja sin servicio
    for franja in sin_servicio[linea]:
        inicio_franja = datetime.strptime(franja[0], '%H:%M').time()
        fin_franja = datetime.strptime(franja[1], '%H:%M').time()
        if inicio_franja <= hora_salida_dt.time() <= fin_franja:
            # Calcular el tiempo hasta el próximo servicio
            fin_franja_dt = datetime.combine(hora_salida_dt.date(), fin_franja)
            tiempo_espera = (fin_franja_dt - hora_salida_dt).total_seconds() / 60
            if cont == 0:
                return int(tiempo_espera), fin_franja_dt
            else:
                return int(tiempo_espera),hora_salida_dt
        
    for horario in horarios_linea:
        horario_dt = datetime.strptime(horario, '%H:%M')
        if horario_dt.time() > hora_salida_dt.time():
            tiempo_espera = (horario_dt - hora_salida_dt).total_seconds() / 60
            if cont == 0:
                return int(tiempo_espera),hora_salida_dt
            return int(tiempo_espera),hora_salida_dt

    # Si ya no quedan trenes ese dia, el siguiente es el primero de la lista, pasada la medianoche
    primer_horario_dt = datetime.strptime(horarios_linea[0], '%H:%M') + timedelta(days=1)
    tiempo_espera = (primer_horario_dt - hora_salida_dt).total_seconds() / 60
    return int(tiempo_espera), hora_salida_dt
    
# Funcion auxiliar para traducir los nombres de la semana
def conversor_dia(dia):
    if dia == "Monday":
        dia = "Lunes"
    if dia == "Tuesday":
        dia ="Martes"
    if dia == "Wednesday":
        dia ="Miercoles"
    if dia == "Thursday":
        dia ="Jueves"
    if dia == "Friday":
        dia ="Viernes"
    if dia == "Saturday":
        dia ="Sabado"
    if dia == "Sunday":
        dia ="Domingo"
    return dia

# Funcion principal del algoritmo A estrella.
#
# Cada estado de la busqueda es (estacion, linea por la que se llega), no solo la estacion:
# el coste de continuar depende de la linea en la que se va, porque pasar de metro a tren
# (o al reves) tiene penalizacion. Asi, llegar a Liljeholmen en la linea roja y llegar en
# la naranja son estados distintos.
#
# - coste (g(n) de A*): distancia acumulada + penalizaciones por transbordo.
# - h(n): distancia en linea recta hasta el destino (ver heuristica()).
# - f(n) = coste + h.
# Si dos caminos tienen el mismo coste, se prefiere el que tiene menos transbordos.
def a_estrella(G, start, end):
    # El contador desempata en la cola de prioridad cuando f y transbordos coinciden
    contador = itertools.count()

    h_inicio = heuristica(G, start, end)
    start_node = Node(name=start, f=h_inicio, h=h_inicio)

    # Lista de abiertos: cola de prioridad ordenada por (f, transbordos)
    open_list = [(start_node.f, start_node.transbordos, next(contador), start_node)]
    # Lista de cerrados: estados ya expandidos
    closed_list = set()
    # Mejor (coste, transbordos) encontrado hasta ahora para cada estado
    mejor_coste = {(start, ""): (0, 0)}

    while open_list:
        # Extraer el nodo con el valor f más bajo de la lista de abiertos
        _, _, _, current_node = heapq.heappop(open_list)
        estado = (current_node.name, current_node.linea)

        # En la cola pueden quedar entradas antiguas de un estado al que despues se llego
        # por un camino mejor. En vez de borrarlas de la cola (lento), se ignoran al sacarlas.
        if estado in closed_list:
            continue
        closed_list.add(estado)

        # Como la heuristica es consistente, la primera vez que se saca el destino
        # de la cola el camino es optimo
        if current_node.name == end:
            path = []
            while current_node:
                path.append(current_node)
                current_node = current_node.padre
            return path[::-1]

        # Un mismo vecino puede alcanzarse por varias lineas (una arista por linea)
        for neighbor, tramos in G[current_node.name].items():
            for linea, datos in tramos.items():
                estado_vecino = (neighbor, linea)
                if estado_vecino in closed_list:
                    continue

                # g es la distancia del tramo entre current_node y neighbor
                g = datos['g']
                penalizacion = calcular_penalizacion_distancia(current_node.linea, linea)
                coste = current_node.coste + g + penalizacion

                cambia_de_linea = current_node.linea != "" and current_node.linea != linea
                transbordos = current_node.transbordos + (1 if cambia_de_linea else 0)

                # Solo se añade a abiertos si mejora el mejor camino conocido hasta este estado
                if (coste, transbordos) >= mejor_coste.get(estado_vecino, (math.inf, math.inf)):
                    continue
                mejor_coste[estado_vecino] = (coste, transbordos)

                h = heuristica(G, neighbor, end)
                neighbor_node = Node(
                    name=neighbor,
                    f=coste + h,
                    g=g,
                    h=h,
                    padre=current_node,
                    linea=linea,
                    gAcumulada=current_node.gAcumulada + g,
                    coste=coste,
                    transbordos=transbordos
                )
                heapq.heappush(open_list, (neighbor_node.f, neighbor_node.transbordos, next(contador), neighbor_node))

    return None


# ---------------------------------------------------------------------------
# Datos para la interfaz web
# ---------------------------------------------------------------------------

# Nombre, tipo, numeros y color de cada linea, como aparecen en el plano del metro
LINEAS = {
    "Azul":    {"nombre": "Línea azul",    "tipo": "Metro", "numeros": "10 · 11", "color": "#0A7CC1"},
    "Roja":    {"nombre": "Línea roja",    "tipo": "Metro", "numeros": "13",      "color": "#D7262E"},
    "Verde":   {"nombre": "Línea verde",   "tipo": "Metro", "numeros": "17",      "color": "#2E9E48"},
    "Naranja": {"nombre": "Línea naranja", "tipo": "Tren",  "numeros": "22",      "color": "#E8820C"},
    "Rosa":    {"nombre": "Línea rosa",    "tipo": "Tren",  "numeros": "44",      "color": "#E0529C"},
}

# Nombre oficial (con tildes) de cada estacion, para mostrarlo en la web.
# Internamente el grafo sigue usando los nombres sin tildes.
NOMBRES_VISIBLES = {
    "Kungstradgarden": "Kungsträdgården",
    "Radhuset": "Rådhuset",
    "Vastra Skogen": "Västra skogen",
    "Solna Centrum": "Solna centrum",
    "Solna Strand": "Solna strand",
    "Sundbybergs Centrum": "Sundbybergs centrum",
    "Stora Mossen": "Stora mossen",
    "Radmansgatan": "Rådmansgatan",
    "Hotorget": "Hötorget",
    "Gamla Stan": "Gamla stan",
    "Skarmirbrink": "Skärmarbrink",
    "Gardet": "Gärdet",
    "Ostermalmstorg": "Östermalmstorg",
    "Bergshmarma": "Bergshamra",
    "Universitet": "Universitetet",
    "Tekniska Hogskolan": "Tekniska högskolan",
    "Solna Stadion": "Solna station",
    "Karlsbodavagen": "Karlsbodavägen",
    "Arstadal": "Årstadal",
    "Arstaberg": "Årstaberg",
    "Valla Torg": "Valla torg",
    "Sickla Udde": "Sickla udde",
    "Stockholm Sodra": "Stockholms södra",
}

# Dias de la semana: el valor en ingles es el que usan los calculos de horarios
DIAS_ES = {
    "Monday": "Lunes", "Tuesday": "Martes", "Wednesday": "Miércoles", "Thursday": "Jueves",
    "Friday": "Viernes", "Saturday": "Sábado", "Sunday": "Domingo",
}
DIAS_SEMANA = list(DIAS_ES)  # indice 0 = lunes, igual que datetime.weekday()


def nombre_visible(estacion):
    return NOMBRES_VISIBLES.get(estacion, estacion)


# Quita tildes, mayusculas y espacios sobrantes para comparar nombres de estaciones
def normalizar(texto):
    texto = unicodedata.normalize('NFKD', texto)
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    return ' '.join(texto.lower().split())


def formatear_duracion(minutos):
    if 0 < minutos < 1:
        return "<1 min"
    horas, resto = divmod(int(minutos), 60)
    if horas == 0:
        return f"{resto} min"
    if resto == 0:
        return f"{horas} h"
    return f"{horas} h {resto} min"


def formatear_km(km):
    return f"{km:.2f}".replace('.', ',') + " km"


# El grafo y los horarios se cargan una sola vez al arrancar la aplicacion
GRAFO, NODOS = crear_grafo()

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'horarios.json'), encoding='utf-8') as fichero:
    HORARIOS = json.load(fichero)

# Estaciones ordenadas alfabeticamente por su nombre visible
ESTACIONES = sorted((n.name for n in NODOS), key=lambda e: normalizar(nombre_visible(e)))

# Indice para encontrar una estacion escrita con o sin tildes, en mayusculas o minusculas
INDICE_ESTACIONES = {}
for _estacion in ESTACIONES:
    INDICE_ESTACIONES[normalizar(_estacion)] = _estacion
    INDICE_ESTACIONES[normalizar(nombre_visible(_estacion))] = _estacion


def buscar_estacion(texto):
    return INDICE_ESTACIONES.get(normalizar(texto))


# Estaciones y tramos con sus coordenadas, para dibujar la red en los mapas interactivos
def datos_red():
    estaciones = []
    for estacion in ESTACIONES:
        lineas = {linea for _, _, linea in GRAFO.edges(estacion, keys=True)}
        lat, lon = COORDENADAS[estacion]
        estaciones.append({
            'id': estacion,
            'nombre': nombre_visible(estacion),
            'lat': lat,
            'lon': lon,
            'lineas': [linea for linea in LINEAS if linea in lineas],
        })

    tramos = []
    vistos = set()
    for u, v, linea in GRAFO.edges(keys=True):
        clave = (min(u, v), max(u, v), linea)  # cada tramo esta dos veces (ida y vuelta)
        if clave not in vistos:
            vistos.add(clave)
            tramos.append({'linea': linea, 'puntos': [COORDENADAS[u], COORDENADAS[v]]})

    return {'estaciones': estaciones, 'tramos': tramos, 'lineas': LINEAS}


RED = datos_red()


# Calcula la ruta con A* y todos los datos que muestra la web: tramos, esperas y horas
def calcular_ruta(origen, destino, hora_salida_dt, dia):
    ruta = a_estrella(GRAFO, origen, destino)
    if not ruta or len(ruta) < 2:
        return None
    ruta[0].linea = ruta[1].linea

    # Se agrupa la ruta en tramos: trozos del viaje que se hacen sin cambiar de linea
    tramos = []
    for anterior, nodo in zip(ruta, ruta[1:]):
        if not tramos or tramos[-1]['linea'] != nodo.linea:
            tramos.append({'linea': nodo.linea, 'estaciones': [anterior.name], 'distancia': 0, 'minutos': 0})
        tramo = tramos[-1]
        tramo['estaciones'].append(nodo.name)
        tramo['distancia'] += nodo.g
        tramo['minutos'] += convertir_distancia_a_tiempo(nodo.g, nodo.linea)

    # Espera antes de cada tramo: la del primero es la espera al primer tren y las demas
    # son los transbordos. Cada espera parte de la hora calculada para la anterior.
    hora_referencia = hora_salida_dt
    inicio_servicio = hora_salida_dt
    for i, tramo in enumerate(tramos):
        espera, hora_referencia = calcular_tiempo_espera(
            hora_referencia, dia, tramo['linea'], HORARIOS, max(0, i - 1))
        tramo['espera'] = espera
        if i == 0:
            inicio_servicio = hora_referencia

    en_movimiento = sum(t['minutos'] for t in tramos)
    esperas = sum(t['espera'] for t in tramos)
    total = en_movimiento + esperas
    salida = datetime.strptime(hora_salida_dt.strftime('%H:%M'), '%H:%M')
    llegada = salida + timedelta(minutes=total)

    return {
        'origen': nombre_visible(origen),
        'destino': nombre_visible(destino),
        'tramos': [{
            'linea': t['linea'],
            'desde': nombre_visible(t['estaciones'][0]),
            'hasta': nombre_visible(t['estaciones'][-1]),
            'estaciones': [nombre_visible(e) for e in t['estaciones']],
            'num_paradas': len(t['estaciones']) - 1,
            'distancia': t['distancia'] / 1000,
            'minutos': t['minutos'],
            'espera': t['espera'],
            'puntos': [COORDENADAS[e] for e in t['estaciones']],
        } for t in tramos],
        'num_paradas': len(ruta) - 1,
        'num_transbordos': len(tramos) - 1,
        'distancia': ruta[-1].gAcumulada / 1000,
        'en_movimiento': en_movimiento,
        'esperas': esperas,
        'total': total,
        'dia': DIAS_ES.get(dia, dia),
        'hora_salida': salida.strftime('%H:%M'),
        'primer_tren': (salida + timedelta(minutes=tramos[0]['espera'])).strftime('%H:%M'),
        'hora_llegada': llegada.strftime('%H:%M'),
        'llega_otro_dia': llegada.date() != salida.date(),
        # Si a la hora de salida no hay servicio, calcular_tiempo_espera devuelve la hora de inicio
        'fuera_de_servicio': inicio_servicio.strftime('%H:%M') != salida.strftime('%H:%M'),
    }


# WeasyPrint necesita las bibliotecas GTK/Pango del sistema. Se carga solo al generar el PDF
# para que la aplicacion funcione aunque no esten instaladas.
@lru_cache(maxsize=1)
def cargar_weasyprint():
    try:
        from weasyprint import HTML
        return HTML
    except (ImportError, OSError):
        return None


# ---------------------------------------------------------------------------
# Aplicacion Flask
# ---------------------------------------------------------------------------

app = Flask(__name__)

app.secret_key = 'metro'
app.permanent_session_lifetime = timedelta(days=7)
app.jinja_env.filters['duracion'] = formatear_duracion
app.jinja_env.filters['km'] = formatear_km


@app.context_processor
def datos_comunes():
    return {'lineas': LINEAS}


@app.before_request
def make_session_permanent():
    session.permanent = True


@app.route('/')
def root():
    return render_template('inicio.html', pagina='inicio', num_estaciones=len(ESTACIONES))


def mostrar_formulario(errores=None, valores=None):
    hoy = DIAS_ES[DIAS_SEMANA[datetime.now().weekday()]]
    return render_template(
        'crear_ruta.html',
        pagina='planificar',
        estaciones=[nombre_visible(e) for e in ESTACIONES],
        dias=DIAS_ES,
        hoy=hoy,
        red=RED,
        errores=errores or {},
        valores=valores or {},
    )


@app.route('/crear_ruta')
def crear_ruta():
    # Se puede precargar el formulario desde la URL: /crear_ruta?origen=Slussen
    return mostrar_formulario(valores=request.args)


@app.route('/paradas', methods=['POST'])
def paradas():
    texto_origen = request.form.get('origen', '').strip()
    texto_destino = request.form.get('destino', '').strip()
    hora = request.form.get('hora', '').strip()[:5]  # algunos navegadores envian HH:MM:SS
    dia = request.form.get('dia', '').strip()

    origen = buscar_estacion(texto_origen)
    destino = buscar_estacion(texto_destino)

    errores = {}
    if not texto_origen:
        errores['origen'] = 'Indica la estación de salida.'
    elif origen is None:
        errores['origen'] = f'No encontramos la estación «{texto_origen}». Elige una de la lista.'
    if not texto_destino:
        errores['destino'] = 'Indica la estación de llegada.'
    elif destino is None:
        errores['destino'] = f'No encontramos la estación «{texto_destino}». Elige una de la lista.'
    elif origen is not None and origen == destino:
        errores['destino'] = 'El destino tiene que ser distinto del origen.'
    if hora:
        try:
            datetime.strptime(hora, '%H:%M')
        except ValueError:
            errores['hora'] = 'La hora no es válida.'
    if errores:
        return mostrar_formulario(errores, request.form)

    # Si no se indica hora o dia, se usan los actuales
    ahora = datetime.now()
    consulta = {
        'origen': origen,
        'destino': destino,
        'hora': hora or ahora.strftime('%H:%M'),
        'dia': dia if dia in DIAS_ES else DIAS_SEMANA[ahora.weekday()],
    }
    if calcular_ruta(origen, destino, datetime.strptime(consulta['hora'], '%H:%M'), consulta['dia']) is None:
        return mostrar_formulario({'ruta': 'No se ha encontrado ninguna ruta entre esas estaciones.'}, request.form)

    # Se guarda la consulta (no el resultado) y se redirige: asi "Mi ruta" y el PDF
    # pueden recalcularla y recargar la pagina no vuelve a enviar el formulario
    session['consulta'] = consulta
    return redirect(url_for('paradas_sin_cont'))


# Recalcula la ultima ruta consultada en esta sesion
def ruta_guardada():
    consulta = session.get('consulta')
    if not consulta:
        return None
    hora_salida_dt = datetime.strptime(consulta['hora'], '%H:%M')
    return calcular_ruta(consulta['origen'], consulta['destino'], hora_salida_dt, consulta['dia'])


@app.route('/paradas')
def paradas_sin_cont():
    return render_template('paradas.html', pagina='ruta', ruta=ruta_guardada(), red=RED)


@app.route('/paradas_pdf')
def download_pdf():
    ruta = ruta_guardada()
    if ruta is None:
        return redirect(url_for('crear_ruta'))

    HTML = cargar_weasyprint()
    if HTML is None:
        # Sin WeasyPrint se abre la version imprimible y el navegador la guarda como PDF
        mapa = url_for('static', filename='images/mapa-estocolmo.png')
        return render_template('paradas_pdf.html', ruta=ruta, mapa=mapa, imprimir=True)

    mapa = Path(app.static_folder, 'images', 'mapa-estocolmo.png').as_uri()
    html = render_template('paradas_pdf.html', ruta=ruta, mapa=mapa, imprimir=False)
    pdf = HTML(string=html).write_pdf()

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=ruta-metro-estocolmo.pdf'
    return response


if __name__ == '__main__':
    app.run(debug=True, port=5000)
