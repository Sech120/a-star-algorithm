class Node:
    def __init__(self, name, g, h, f, padre, linea, gAcumulada):
        self.name = name
        self.f = f
        self.g = g
        self.h=h
        self.padre=padre
        self.linea=linea
        self.gAcumulada=gAcumulada



