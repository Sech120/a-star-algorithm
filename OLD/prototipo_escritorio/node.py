class Node:
    def __init__(self, name,px, py, gAcumulada, h, f, padre, linea):
        self.name = name
        self.f = f
        self.g = gAcumulada
        self.h=h
        self.px=px
        self.py=py
        self.padre=padre
        self.linea=linea
    
"""    def get_name(self):
        return self.name
    
    def get_f(self):
        return self.f

    def get_g(self):
        return self.g
    
    def get_h(self):
        return self.h
    
    def get_px(self):
        return self.px
    def get_py(self):
        return self.py
    def get_padre(self):
        return self.padre"""