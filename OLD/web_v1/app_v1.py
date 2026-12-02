from flask import Flask, render_template, request, session, make_response, current_app, url_for
from node import Node
from edge import Edge
import networkx as nx
from weasyprint import HTML
import json
from datetime import timedelta
import os
import time
from datetime import timedelta, datetime
import heapq

def agregar_arista(G, u, v, g, h, linea):
    G.add_edge(u, v, g=g, h=h, l=linea)
    G.add_edge(v, u, g=g, h=h, l=linea)
    return Edge(u, v, g, h, linea)

def agregar_nodo(name, f=0, g=0, h=0, padre=None, linea="", gAcumulada=0):
    return Node(name, f, g, h, padre, linea, gAcumulada)

def createGrafo():

    G = nx.DiGraph()
    nodes = [
        # Add nodes with (name) format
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

    edges = [
        # Add edges with (G, start, end, g, h, line) format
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

    return G, edges, nodes
"""def agregar_arista(G, u, v,g,h, linea):
    G.add_edge(u, v, g=g,h=h,l=linea)
    G.add_edge(v, u, g=g,h=h,l=linea)
    
    return Edge(u,v,g,h,linea)

def agregar_nodo(name, f=0, g=0, h=0, padre="", linea="", gAcumulada=0):
    return Node(name, f, g, h, padre, linea, gAcumulada)
    

def createGrafo():
    G = nx.DiGraph()
    nodes=[]
    edges=[]
    #Linea azul
    nodes.append(agregar_nodo("Kungstradgarden", 0, 0, 0,"","",0))
    nodes.append(agregar_nodo("T-Centralen", 0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Radhuset",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Fridhemsplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Stadshagen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Vastra Skogen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Solna Centrum",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Huvudsta",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Solna Strand",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Sundbybergs Centrum",0, 0, 0,"","",0))

    
    edges.append(agregar_arista(G, "Kungstradgarden", "T-Centralen", 570.65, 574, "Azul"))
    edges.append(agregar_arista(G, "T-Centralen", "Radhuset", 1001, 990, "Azul"))
    edges.append(agregar_arista(G, "Radhuset", "Fridhemsplan", 983.52, 952.28, "Azul"))
    edges.append(agregar_arista(G, "Fridhemsplan", "Stadshagen", 1118,1115,"Azul"))
    edges.append(agregar_arista(G, "Stadshagen", "Vastra Skogen", 1120, 1118,"Azul"))
    edges.append(agregar_arista(G, "Vastra Skogen", "Solna Centrum", 1410, 1330,"Azul"))
    edges.append(agregar_arista(G, "Vastra Skogen", "Huvudsta", 1130, 1120,"Azul"))
    edges.append(agregar_arista(G, "Huvudsta", "Solna Strand", 876.02, 859.76,"Azul"))
    edges.append(agregar_arista(G, "Solna Strand", "Sundbybergs Centrum", 806.14, 790.85,"Azul"))

    #Linea verde
    nodes.append(agregar_nodo("Abrahamsberg",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Stora Mossen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Alvik",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Kristineberg",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Thorildsplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Fridhemsplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("S:t Eriksplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Odenplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Radmansgatan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Hotorget",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Gamla Stan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Slussen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Medborgarplatsen",00, 0, 0,"","",0))
    nodes.append(agregar_nodo("Skanstull",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Gullmarsplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Globen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Skarmirbrink",0, 0, 0,"","",0))    

    edges.append(agregar_arista(G, "Abrahamsberg", "Stora Mossen", 715.91, 715.91,"Verde"))
    edges.append(agregar_arista(G, "Stora Mossen", "Alvik", 980.96, 906.67,"Verde"))
    edges.append(agregar_arista(G, "Alvik", "Kristineberg", 1220, 1190, "Verde"))
    edges.append(agregar_arista(G, "Kristineberg", "Thorildsplan", 704.64, 696.74,"Verde"))
    edges.append(agregar_arista(G, "Thorildsplan", "Fridhemsplan", 942.02, 926.57,"Verde"))
    edges.append(agregar_arista(G, "Fridhemsplan", "S:t Eriksplan", 844.16, 842.72,"Verde"))
    edges.append(agregar_arista(G, "S:t Eriksplan", "Odenplan", 937.32, 816.62,"Verde"))
    edges.append(agregar_arista(G, "Odenplan", "Radmansgatan", 657.47, 592.1,"Verde"))
    edges.append(agregar_arista(G, "Radmansgatan", "Hotorget", 612.52, 611.89,"Verde"))
    edges.append(agregar_arista(G, "Hotorget", "T-Centralen", 374.72, 367.65,"Verde"))
    edges.append(agregar_arista(G, "T-Centralen", "Gamla Stan", 1220, 1020,"Verde"))
    edges.append(agregar_arista(G, "Gamla Stan", "Slussen", 498.97, 496.7,"Verde"))
    edges.append(agregar_arista(G, "Slussen", "Medborgarplatsen", 566.99, 565.31,"Verde"))
    edges.append(agregar_arista(G, "Medborgarplatsen", "Skanstull", 739.74, 739.63,"Verde"))
    edges.append(agregar_arista(G, "Skanstull", "Gullmarsplan", 1021, 1020,"Verde"))
    edges.append(agregar_arista(G, "Gullmarsplan", "Globen", 615.4, 583.88,"Verde"))
    edges.append(agregar_arista(G, "Gullmarsplan", "Skarmirbrink", 686.07, 655.42,"Verde"))

    #Linea roja
    nodes.append(agregar_nodo("Ropsten",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Gardet",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Karlaplan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Ostermalmstorg",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Bergshmarma",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Universitet",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Tekniska Hogskolan",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Stadion",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Mariatorget",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Zinkensdamm",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Liljeholmen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Aspudden",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Axelsberg",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Midsommarkransen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Telefonplan",0, 0, 0,"","",0))

    edges.append(agregar_arista(G, "Ropsten", "Gardet", 1210, 1060,"Roja"))
    edges.append(agregar_arista(G, "Gardet", "Karlaplan", 1100, 1050,"Roja"))
    edges.append(agregar_arista(G, "Karlaplan", "Ostermalmstorg", 1230, 1190,"Roja"))
    edges.append(agregar_arista(G, "Bergshmarma", "Universitet", 2150, 2050,"Roja"))
    edges.append(agregar_arista(G, "Universitet", "Tekniska Hogskolan", 2500, 2400,"Roja"))
    edges.append(agregar_arista(G, "Tekniska Hogskolan", "Stadion", 660, 638,"Roja"))
    edges.append(agregar_arista(G, "Stadion", "Ostermalmstorg", 1240, 987.86,"Roja"))
    edges.append(agregar_arista(G, "Ostermalmstorg", "T-Centralen", 954.87, 872.99,"Roja"))
    edges.append(agregar_arista(G, "T-Centralen", "Gamla Stan", 1220, 1020,"Roja"))
    edges.append(agregar_arista(G, "Gamla Stan", "Slussen", 498.97, 496.7,"Roja"))
    edges.append(agregar_arista(G, "Slussen", "Mariatorget", 1070, 856.7,"Roja"))
    edges.append(agregar_arista(G, "Mariatorget", "Zinkensdamm", 404.28, 404.28,"Roja"))
    edges.append(agregar_arista(G, "Zinkensdamm", "Liljeholmen", 1890, 1810,"Roja"))
    edges.append(agregar_arista(G, "Liljeholmen", "Aspudden", 1280, 1260,"Roja"))
    edges.append(agregar_arista(G, "Aspudden", "Axelsberg", 1575, 1570,"Roja"))
    edges.append(agregar_arista(G, "Liljeholmen", "Midsommarkransen", 1120, 1080,"Roja"))
    edges.append(agregar_arista(G, "Midsommarkransen", "Telefonplan", 962.02, 937.02,"Roja"))

    #Linea naranja

    nodes.append(agregar_nodo("Solna Stadion",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Solna Business Park",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Karlsbodavagen",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Trekanten",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Arstadal",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Arstaberg",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Valla Torg",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Luma",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Sickla Udde",0, 0, 0,"","",0))
    nodes.append(agregar_nodo("Sickla",0, 0, 0,"","",0))
    
    edges.append(agregar_arista(G, "Solna Stadion", "Solna Centrum", 771.8, 715.89,"Naranja"))
    edges.append(agregar_arista(G, "Solna Centrum", "Solna Business Park", 1180, 1000,"Naranja"))
    edges.append(agregar_arista(G, "Solna Business Park", "Sundbybergs Centrum", 645.49, 492.55,"Naranja"))
    edges.append(agregar_arista(G, "Sundbybergs Centrum", "Karlsbodavagen", 1070, 736.13,"Naranja"))
    edges.append(agregar_arista(G, "Karlsbodavagen", "Alvik", 2910, 2701,"Naranja"))
    edges.append(agregar_arista(G, "Alvik", "Trekanten", 3590, 3070,"Naranja"))
    edges.append(agregar_arista(G, "Trekanten", "Liljeholmen", 630.5, 553.12,"Naranja"))
    edges.append(agregar_arista(G, "Liljeholmen", "Arstadal", 644.28, 527.64,"Naranja"))
    edges.append(agregar_arista(G, "Arstadal", "Arstaberg", 797.81, 766.18,"Naranja"))
    edges.append(agregar_arista(G, "Arstaberg", "Valla Torg", 1200, 1160,"Naranja"))
    edges.append(agregar_arista(G, "Valla Torg", "Globen", 1680, 1610,"Naranja"))
    edges.append(agregar_arista(G, "Globen", "Gullmarsplan", 615.4, 583.88,"Naranja"))
    edges.append(agregar_arista(G, "Gullmarsplan", "Luma", 1300, 1050,"Naranja"))
    edges.append(agregar_arista(G, "Luma", "Sickla Udde", 1020, 754.08,"Naranja"))
    edges.append(agregar_arista(G, "Sickla Udde", "Sickla", 855.42, 738.29,"Naranja"))

    #Linea rosa
    nodes.append(agregar_nodo("Stockholm Sodra",0, 0, 0,"","",0))
    

    edges.append(agregar_arista(G, "Sundbybergs Centrum", "Odenplan", 5040, 4920,"Rosa"))
    edges.append(agregar_arista(G, "Solna Stadion", "Odenplan", 3600, 3320,"Rosa"))
    edges.append(agregar_arista(G, "Odenplan", "T-Centralen", 1700, 1450,"Rosa"))
    edges.append(agregar_arista(G, "T-Centralen", "Stockholm Sodra", 2150, 1860,"Rosa"))
    edges.append(agregar_arista(G, "Stockholm Sodra", "Arstaberg", 2700, 2540,"Rosa"))
    

    return G, edges,nodes

def backtracking(nodo):
    res = [nodo]
    while nodo.padre != "":
        res.append(nodo.padre)
        nodo = nodo.padre
    return res

# Función para generar los hijos de un nodo dado
def generate_children(current_node, lista_aristas, lista_nodos, closed_list):
    # Aquí genera los nodos adyacentes al nodo actual
    
    children=[]
    
    i=0
    j=0
    
    while i<len(lista_aristas):
        #si el current node es un extremo de la arista, el children sera el otro
        if current_node.name==lista_aristas[i].start: #las aristas solo marcan start y dest y son bidireccionales
            j=0
            while j<len(lista_nodos):
                if lista_aristas[i].dest==lista_nodos[j].name:
                    if (lista_nodos[j] not in closed_list):
                        
                #Le sumo la g de la arista a la g del nodo, inicializada a 0
                        lista_nodos[j].g= lista_aristas[i].g
                        lista_nodos[j].h= lista_aristas[i].h
                        lista_nodos[j].gAcumulada= lista_aristas[i].g
                        lista_nodos[j].padre=current_node
                        lista_nodos[j].linea=lista_aristas[i].linea
                        #Penalizacion por subirse del metro al tren o al reves
                        if current_node.linea == "Rosa" and lista_nodos[j].linea != "Rosa":
                            lista_nodos[j].h+=200
                        elif current_node.linea != "Rosa" and lista_nodos[j].linea == "Rosa":
                            lista_nodos[j].h+=200
                        elif current_node.linea == "Naranja" and lista_nodos[j].linea != "Naranja":
                            lista_nodos[j].h+=200
                        elif current_node.linea != "Naranja" and lista_nodos[j].linea == "Naranja":
                            lista_nodos[j].h+=200
                        
                        children.append(lista_nodos[j])
                j+=1
        
        elif current_node.name==lista_aristas[i].dest:
            j=0
            while j<len(lista_nodos):
                if lista_aristas[i].start==lista_nodos[j].name :
                    if (lista_nodos[j] not in closed_list):
                        
                #Le sumo la g de la arista a la g del nodo, inicializada a 0
                        lista_nodos[j].g= lista_aristas[i].g
                        lista_nodos[j].h= lista_aristas[i].h
                        lista_nodos[j].gAcumulada= lista_aristas[i].g
                        lista_nodos[j].padre=current_node
                        lista_nodos[j].linea=lista_aristas[i].linea
                        #Penalizacion por subirse del metro al tren o al reves. Le añado 200 metros de recorrido
                        if current_node.linea == "Rosa" and lista_nodos[j].linea != "Rosa":
                            lista_nodos[j].h+=200
                        elif current_node.linea != "Rosa" and lista_nodos[j].linea == "Rosa":
                            lista_nodos[j].h+=200
                        elif current_node.linea == "Naranja" and lista_nodos[j].linea != "Naranja":
                            lista_nodos[j].h+=200
                        elif current_node.linea != "Naranja" and lista_nodos[j].linea == "Naranja":
                            lista_nodos[j].h+=200

                        children.append(lista_nodos[j])
                j+=1
        i+=1
    
    return children
# Algoritmo A*
def astar(start_node, end_node, lista_aristas, lista_nodos):
    # Inicializar listas de nodos abiertos y cerrados
    
    open_list = [start_node]
    closed_list = []
    
    # Loop hasta encontrar el nodo objetivo
    while open_list:
        # Obtener el nodo actual con el menor valor f
        
        current_node=min(open_list, key=lambda x: x.f) 
        
        open_list.remove(current_node)
        closed_list.append(current_node)
        
        # Encontrado el objetivo
        if current_node == end_node:
            #recorremos inversamente la lista en busqueda de los padres del nodo y es lo que devolvemos
            
            return backtracking(current_node)[::-1]

        # Generar hijos del nodo actual
        children = generate_children(current_node,lista_aristas,lista_nodos,closed_list)
        
        for child in children:
            
            # Calcular los valores de f, g y h para el hijo
            child.padre=current_node
            camino=[]
            
            camino=backtracking(child)
            
            i=1
            
            while i<len(camino):
                child.gAcumulada+=camino[i].g #gAcumulada contendrá la suma de todas las g del camino
                i+=1
            child.f=child.gAcumulada+child.h
            
            #Si el children ya existe en la lista abierta pero con un g mayor, se actualiza
            if child in open_list:
                for element in open_list:
                    if element.name==child.name and element.gAcumulada>child.gAcumulada:
                        open_list.remove(element)
                        open_list.append(child)
                    
            else:
                open_list.append(child)


def calcular_tiempo(distancia):
    distancia0=distancia[0]/40930 #40.93 es la velocidad media del metro en la linea azul en km/h, se multiplica por 1000 porque distancia esta en metros
    distancia1=distancia[1]/35920
    distancia2=distancia[2]/29600
    distancia3=distancia[3]/60000
    distancia4=distancia[4]/60000
    tiempo=distancia0*60 + distancia1*60 + distancia2*60 + distancia3*60 + distancia4*60
    return tiempo
"""
#código anterior


def backtracking(nodo):
    res = [nodo]
    while nodo.padre:
        nodo = nodo.padre
        res.append(nodo)
    return res[::-1]
# Función para generar los hijos de un nodo dado
def generate_children(current_node, lista_aristas, lista_nodos, closed_list):
    children = []
    for arista in lista_aristas:
        if current_node.name == arista.start:
            child_name = arista.dest
        elif current_node.name == arista.dest:
            child_name = arista.start
        else:
            continue
        
        child_node = next((n for n in lista_nodos if n.name == child_name), None)
        if child_node and child_node not in closed_list:
            child_node.g = arista.g
            child_node.h = arista.h
            child_node.gAcumulada = current_node.gAcumulada + arista.g
            child_node.padre = current_node
            child_node.linea = arista.linea
            
            """if (current_node.linea == "Naranja" or current_node.linea == "Rosa") and current_node.linea != arista.linea:
                child_node.h += 1000"""
            
            children.append(child_node)
    
    return children
# Algoritmo A*
"""def astar(start_node, end_node, lista_aristas, lista_nodos):
    # Inicializar listas de nodos abiertos y cerrados
    
    open_list = [start_node]
    closed_list = []
    
    # Loop hasta encontrar el nodo objetivo
    while open_list:
        # Obtener el nodo actual con el menor valor f
        
        current_node=min(open_list, key=lambda x: x.f) 
        
        open_list.remove(current_node)
        closed_list.append(current_node)
        
        # Encontrado el objetivo
        if current_node == end_node:
            #recorremos inversamente la lista en busqueda de los padres del nodo y es lo que devolvemos
            
            return backtracking(current_node)[::-1]

        # Generar hijos del nodo actual
        children = generate_children(current_node,lista_aristas,lista_nodos,closed_list)
        
        for child in children:
            
            # Calcular los valores de f, g y h para el hijo
            child.padre=current_node
            camino=[]
            
            camino=backtracking(child)
            
            i=1
            
            while i<len(camino):
                child.gAcumulada+=camino[i].g #gAcumulada contendrá la suma de todas las g del camino
                i+=1
            child.f=child.gAcumulada+child.h
            
            #Si el children ya existe en la lista abierta pero con un g mayor, se actualiza

            if child in open_list:
                for element in open_list:
                    if element.name==child.name and element.gAcumulada>child.gAcumulada:
                        open_list.remove(element)
                        open_list.append(child)
                    
            else:
                open_list.append(child)
            open_list.append(child)
"""
#otro posible astar

def astar(start_node, end_node, lista_aristas, lista_nodos):
    open_list = []
    closed_list = []
    heapq.heappush(open_list, (start_node.f, start_node))
    
    while open_list:
        current_node = heapq.heappop(open_list)[1]
        closed_list.append(current_node)
        
        if current_node == end_node:
            return backtracking(current_node)
        
        children = generate_children(current_node, lista_aristas, lista_nodos, closed_list)
        
        for child in children:
            child.f = child.gAcumulada + child.h
            existing_node = next((n for n in open_list if n[1] == child), None)
            if existing_node and existing_node[1].gAcumulada > child.gAcumulada:
                open_list.remove(existing_node)
                heapq.heappush(open_list, (child.f, child))
            elif not existing_node:
                heapq.heappush(open_list, (child.f, child))

    return None

def calcular_tiempo(distancia):
    tiempos = [
        distancia[0] / 40930,
        distancia[1] / 35920,
        distancia[2] / 29600,
        distancia[3] / 60000,
        distancia[4] / 60000
    ]
    return sum(t * 60 for t in tiempos)



    
app=Flask(__name__)

app.secret_key = 'metro'

@app.route('/')
def root():
    return render_template('inicio.html')

@app.route('/paradas', methods=['POST'])
def paradas():
    origen = request.form['origen']
    destino = request.form['destino']
    hora_salida = request.form.get('hora')

    G, edges, nodes = createGrafo()  
    
    # Encuentra los índices de los nodos correspondientes a origen y destino
    indice_origen = next((index for (index, d) in enumerate(nodes) if d.name == origen), None)
    indice_destino = next((index for (index, d) in enumerate(nodes) if d.name == destino), None)
    
    
    error_message = {}
    if indice_origen is None:
        error_message['origen'] = 'El origen no fue encontrado'
    if indice_destino is None:
        error_message['destino'] = 'El destino no fue encontrado'

    if error_message:
        i=0
        nombres_parada=[]
        while i<len(nodes):
            nombres_parada.append(nodes[i].name)
            i+=1
        data={
            'nombres_paradas':nombres_parada
        }
        return render_template('crear_ruta.html', error=error_message, data=data)
    
    # Calcula la ruta usando el algoritmo A*
    ruta = astar(nodes[indice_origen], nodes[indice_destino], edges, nodes)
    ruta[0].linea="Gris"

    i=0
    distancia=[0,0,0,0,0] #cada posición refleja la distancia recorrida en la linea roja, verde, azul, naranja y rosa respectivamente
    
    while i<len(ruta):
        
        if ruta[i].linea == "Azul":
            distancia[0]+=ruta[i].g
        if ruta[i].linea == "Roja":
            distancia[1]+=ruta[i].g
        if ruta[i].linea == "Verde":
            distancia[2]+=ruta[i].g
        if ruta[i].linea == "Naranja":
            distancia[3]+=ruta[i].g
        if ruta[i].linea == "Rosa":
            distancia[4]+=ruta[i].g
        i+=1
    
    tiempo=calcular_tiempo(distancia)
    tiempoaux=tiempo
    segundos=tiempoaux-int(tiempoaux)
    segundos=segundos * 60
    segundos=int(segundos)
    horas = tiempo/60
    minutos_horas=horas-int(horas)
    minutos_horas=minutos_horas * 60
    distanciaTotal=ruta[len(ruta)-1].gAcumulada
    distanciaTotal=distanciaTotal/1000
    distanciaTotal=round(distanciaTotal,2)

    # Calcular la hora de llegada
    if hora_salida:
        hora_salida_dt = datetime.strptime(hora_salida, '%H:%M')
    else:
        # Si no se proporciona hora de salida, usar la hora actual
        hora_salida_dt = datetime.now()

    tiempo_estimado = timedelta(minutes=int(tiempo), seconds=segundos)
    hora_llegada_dt = (hora_salida_dt + tiempo_estimado).time()
    hora_llegada = hora_llegada_dt.strftime('%H:%M')

    data={
        'numero_elem':len(ruta),
        'ruta': ruta,
        'minutos' : int(tiempo),
        'segundos' : segundos,
        'horas' : int(horas),
        'minutos_horas' : int(minutos_horas),
        'distancia' : distanciaTotal,
        'hora_llegada': hora_llegada
    }

    data2={
        'rutas': [{'name': nodo.name, 'linea': nodo.linea} for nodo in ruta],  # serializable
        'minutos' : int(tiempo),
        'segundos' : segundos,
        'horas' : int(horas),
        'minutos_horas' : int(minutos_horas),
        'distancia' : distanciaTotal,
        'hora_llegada': hora_llegada
    }

    session['data2'] = json.dumps(data2)  # Guarda los datos como una cadena JSON en la sesión
    return render_template('paradas.html',data=data)

@app.route('/crear_ruta')
def crear_ruta():
    G, edges, nodes = createGrafo()
    nombres_parada = sorted(n.name for n in nodes)

    hora_actual = time.strftime('%H:%M')
    data={
        'nombres_paradas':nombres_parada,
        'hora_actual': hora_actual
    }
    return render_template('crear_ruta.html',data=data)


@app.route('/paradas') #Cuando no se ha seleccionado una ruta
def paradas_sin_cont():
    lista_nombres=[]
    data={
        'lista':lista_nombres,
        'numero_elem':len(lista_nombres)
    }
    return render_template('paradas.html',data=data)

@app.route('/paradas_pdf')
def download_pdf():
    
    data2 = json.loads(session['data2'])
    
     # Ruta absoluta de la imagen
    image_path = url_for('static', filename='images/mapa-estocolmo.png')

    # Renderiza la plantilla HTML, pasando la ruta de la imagen
    rendered_html = render_template('paradas_pdf.html', data2=data2, image_path=image_path)
    
    html = HTML(string=rendered_html, base_url=request.url_root) 

    # Genera el PDF
    pdf = html.write_pdf(presentational_hints=True)

    # Crea una respuesta y envía el archivo PDF generado
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=paradas_y_mapa.pdf'

    return response
    
@app.before_request
def make_session_permanent():
    session.permanent = True
    app.permanent_session_lifetime = timedelta(days=7)

if __name__=='__main__':
    
    G, edges,nodes= createGrafo()

    app.run(debug=True, port=5000)
