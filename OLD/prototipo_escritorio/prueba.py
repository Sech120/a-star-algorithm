import tkinter as tk
import webbrowser
if __name__ == '__main__':  
    def mostrar_menu():
        print("Mostrando el menú")
    def open_web():
        webbrowser.open('https://chat.openai.com/c/c78c6c71-28ab-4f40-93a7-e742d38728f8')

    window = tk.Tk()
    menu = tk.Menu(window)
    window.config(menu=menu)

    submenu = tk.Menu(menu)
    menu.add_cascade(label="Menú hamburguesa", menu=submenu)
    submenu.add_command(label="Navegación del metro", command=mostrar_menu)
    submenu.add_command(label="Memoria final", command=open_web)

    window.mainloop()



  
