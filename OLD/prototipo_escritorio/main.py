import networkx as nx
from node import Node
from edge import Edge
import tkinter as tk
from PIL import ImageTk, Image
from ttkwidgets.autocomplete import AutocompleteEntry
from tkinter import ttk
import webbrowser

# https://networkx.org/documentation/stable/reference/classes/generated/networkx.DiGraph.add_edge.html?highlight=add_edge#networkx.DiGraph.add_edge
# Note: The nodes u and v will be automatically added if they are not already in the graph.
def agregar_arista(G, u, v,g,h, linea):
    G.add_edge(u, v, g=g,h=h,l=linea)
    G.add_edge(v, u, g=g,h=h,l=linea)
    
    return Edge(u,v,g,h,linea)

def agregar_nodo(name,px,py, f, g, h,padre,linea):
    return Node(name,px,py, f,g,h,padre,linea)
    

def createGrafo():
    nodes=[]
    #Linea azul
    nodes.append(agregar_nodo("Kungstradgarden", 1930, 842, 0, 0, 0,"",""))
    nodes.append(agregar_nodo("T-Centralen",1607, 835, 0, 0, 0,"",""))
    nodes.append(agregar_nodo("Radhuset",1075, 839, 0, 0, 0,"",""))
    nodes.append(agregar_nodo("Fridhemsplan",907, 670, 0, 0, 0,"",""))
    nodes.append(agregar_nodo("Stadshagen",907, 478,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Vastra Skogen",907, 375,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Solna Centrum",686, 125,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Huvudsta",662, 355 ,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Solna Strand",443, 225,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Sundbybergs Centrum",217, 125,0, 0, 0,"",""))


    edges=[]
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
    nodes.append(agregar_nodo("Abrahamsberg",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Stora Mossen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Alvik",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Kristineberg",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Thorildsplan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Fridhemsplan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("S:t Eriksplan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Odenplan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Radmansgatan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Hotorget",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Gamla Stan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Slussen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Medborgarplatsen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Skanstull",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Gullmarsplan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Globen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Skarmirbrink",0, 0,0, 0, 0,"",""))    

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
    nodes.append(agregar_nodo("Ropsten",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Gardet",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Karlaplan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Ostermalmstorg",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Bergshmarma",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Universitet",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Tekniska Hogskolan",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Stadion",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Mariatorget",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Zinkensdamm",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Liljeholmen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Aspudden",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Axelsberg",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Midsommarkransen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Telefonplan",0, 0,0, 0, 0,"",""))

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

    nodes.append(agregar_nodo("Solna Stadion",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Solna Business Park",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Karlsbodavagen",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Trekanten",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Arstadal",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Arstaberg",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Valla Torg",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Luma",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Sickla Udde",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Sickla",0, 0,0, 0, 0,"",""))
    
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
    nodes.append(agregar_nodo("Stockholm Sodra",0, 0,0, 0, 0,"",""))
    nodes.append(agregar_nodo("Solna",0, 0,0, 0, 0,"",""))

    edges.append(agregar_arista(G, "Sundbybergs Centrum", "Odenplan", 5040, 4920,"Rosa"))
    edges.append(agregar_arista(G, "Solna", "Odenplan", 3600, 3320,"Rosa"))
    edges.append(agregar_arista(G, "Odenplan", "T-Centralen", 1700, 1450,"Rosa"))
    edges.append(agregar_arista(G, "T-Centralen", "Stockholm Sodra", 2150, 1860,"Rosa"))
    edges.append(agregar_arista(G, "Stockholm Sodra", "Arstaberg", 2700, 2540,"Rosa"))
    

    return edges,nodes
def backtracking (nodo,res):
    res=[nodo]
    while nodo.padre != "":
        res.append(nodo.padre)
        nodo=nodo.padre
    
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
                        
                        children.append(lista_nodos[j])
                        lista_nodos[j].padre=current_node
                        lista_nodos[j].linea=lista_aristas[i].linea
                        #Penalizacion por subirse del metro al tren o al reves
                        if (current_node.linea == "Rosa" or current_node.linea == "Naranja" and 
                            lista_nodos[j].linea != "Rosa" or lista_nodos[j].linea != "Naranja"):
                            lista_nodos[j].h+=500
                        if (current_node.linea != "Rosa" or current_node.linea != "Naranja" and 
                            lista_nodos[j].linea == "Rosa" or lista_nodos[j].linea == "Naranja"):
                            lista_nodos[j].h+=500 
                    
                j+=1
        
        elif current_node.name==lista_aristas[i].dest:
            j=0
            while j<len(lista_nodos):
                if lista_aristas[i].start==lista_nodos[j].name :
                    if (lista_nodos[j] not in closed_list):
                        
                #Le sumo la g de la arista a la g del nodo, inicializada a 0
                        lista_nodos[j].g= lista_aristas[i].g
                        lista_nodos[j].h= lista_aristas[i].h
                        children.append(lista_nodos[j])
                        lista_nodos[j].padre=current_node
                        lista_nodos[j].linea=lista_aristas[i].linea
                        #Penalizacion por subirse del metro al tren o al reves
                        if (current_node.linea == "Rosa" or current_node.linea == "Naranja" and 
                            lista_nodos[j].linea != "Rosa" or lista_nodos[j].linea != "Naranja"):
                            lista_nodos[j].h+=500
                        if (current_node.linea != "Rosa" or current_node.linea != "Naranja" and 
                            lista_nodos[j].linea == "Rosa" or lista_nodos[j].linea == "Naranja"):
                            lista_nodos[j].h+=500 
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
            camino=[]
            return backtracking(current_node,camino)[::-1]

        # Generar hijos del nodo actual
        children = generate_children(current_node,lista_aristas,lista_nodos,closed_list)
        
        for child in children:
            
            # Si el hijo ya está en la lista cerrada, continuar
            """if child in closed_list:
                continue"""
            
            # Calcular los valores de f, g y h para el hijo
            child.padre=current_node
            camino=[]
            
            camino=backtracking(child,camino)
            
            i=1
            
            while i<len(camino):
                child.g+=camino[i].g
                i+=1
            child.f=child.g+child.h
            
            #Si el children ya existe en la lista abierta pero con un g mayor, se actualiza
            if child in open_list:
                for element in open_list:
                    if element==child and element.g>child.g:
                        open_list.remove(element)
                        open_list.append(child)
                    
            else:
                open_list.append(child)
            
def show_frame2():
    frame1.pack_forget()  # Oculta el primer marco
    frame2.pack(side=tk.TOP, anchor=tk.CENTER)  # Muestra el segundo marco

def show_frame1():
    frame2.pack_forget()  # Oculta el primer marco
    frame1.pack(side=tk.TOP, anchor=tk.CENTER)  # Muestra el segundo marco

def open_web():
    webbrowser.open('https://chat.openai.com/c/c78c6c71-28ab-4f40-93a7-e742d38728f8')


if __name__ == '__main__':
   
    G = nx.DiGraph()
    
    # Add node/edge pairs
    edges,nodes= createGrafo()
    i=0
    palabras=[]
    while i<len(nodes):
        palabras.append(nodes[i].name)
        i+=1
    
    window = tk.Tk()
    window.title("Navegación del metro de Estocolmo")
    window.geometry("1050x603")  # Ajusta el tamaño de la ventana

    # Crea dos marcos
    frame1 = tk.Frame(window)
    frame2 = tk.Frame(window)

    # Carga y muestra una imagen en el centro del primer marco
    img = Image.open("logo-metro.jpg")
    img = img.resize((250, 250), Image.LANCZOS)
    img = ImageTk.PhotoImage(img)
    panel = tk.Label(frame1, image=img)
    panel.image = img
    panel.pack(side=tk.TOP)

    #Crear un menu
    menu = tk.Menu(frame1)
    window.config(menu=menu)

    submenu = tk.Menu(menu)
    menu.add_cascade(label="Menu", menu=submenu)
    submenu.add_command(label="Inicio", command=show_frame1)
    submenu.add_command(label="Navegación del metro", command=show_frame2)
    submenu.add_command(label="Memoria final", command=open_web)

    button = tk.Button(frame1, text="Empezar", command=show_frame2)
    button.pack()
    # Crea un marco para contener la imagen y el campo de texto
    
    frame1.pack(side=tk.TOP, anchor=tk.CENTER)
    # Carga y muestra una imagen en el centro
    img = Image.open("mapa-estocolmo.png")
    img = img.resize((800, 600), Image.LANCZOS)
    img = ImageTk.PhotoImage(img)
    panel = tk.Label(frame2, image=img)
    panel.image = img
    panel.pack(side=tk.LEFT)

    # Crea un marco a la derecha de la imagen con fondo amarillo
    right_frame = tk.Frame(frame2, bg='light blue', width=250)  # Fondo amarillo
    right_frame.pack(side=tk.RIGHT, fill='both')
    right_frame.pack_propagate(0)  # Evita que el marco se redimensione

    # Crea un campo de texto en el marco derecho
    
    label1 = tk.Label(right_frame, text="Introduzca Origen:")  
    label1.pack()
    entry1 = AutocompleteEntry(right_frame, completevalues=palabras)
    entry1.pack()

    # Crea otro campo de texto debajo del existente
    
    label2 = tk.Label(right_frame, text="Introduzca destino:") 
    label2.pack()
    entry2 = AutocompleteEntry(right_frame, completevalues=palabras)
    entry2.pack()
    
    def call_definitiva():
        origen = entry1.get()
        destino = entry2.get()
        i=0
        s=0
        f=0
    
        while i<len(nodes):
            if origen==nodes[i].name:
                s=i
            if destino==nodes[i].name:
                f=i
            i+=1
        definitiva=astar(nodes[s],nodes[f], edges, nodes)
        
        # Crea un widget Text para mostrar el resultado del algoritmo
        label3 = tk.Label(right_frame, text="Camino a seguir: ") 
        label3.pack()
        result_text = tk.Text(right_frame)
        result_text.pack()
        for elemento in definitiva:
            result_text.insert(tk.END, elemento.name+ '\n')
        
        label4 = tk.Label(right_frame, text="Tiempo aproximado: ") 
        label4.pack()
        aux=(65*1000)/60 #avg speed: 65km/h
        tiempo=(definitiva[len(definitiva)-1].g/aux) 
        text=tk.Text(right_frame)
        text.pack()
        text.insert(tk.END,str(round(tiempo))+ " min")

        

    button = tk.Button(right_frame, text="Buscar ruta", command=call_definitiva, bg='lightgray')
    button.pack()
    
    window.mainloop()
    
    
    