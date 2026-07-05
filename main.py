#!/usr/bin/env python
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk
import sys
import os

# Agregar src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.interface import TransactionApp

def main():
    """Punto de entrada principal de la aplicación"""
    try:
        # Crear la ventana principal
        root = tk.Tk()
        
        # Configurar el estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Crear la aplicación
        app = TransactionApp(root)
        
        # Iniciar el loop de la interfaz
        root.mainloop()
        
    except Exception as e:
        print(f"Error al iniciar la aplicación: {e}")
        input("Presione Enter para salir...")

if __name__ == "__main__":
    main()