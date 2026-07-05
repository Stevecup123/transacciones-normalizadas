# 📊 Sistema de Normalización de Transacciones Multifuente

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-GUI-green.svg)](https://docs.python.org/3/library/tkinter.html)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-3.5%2B-orange.svg)](https://matplotlib.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Sistema inteligente para normalizar, validar y analizar transacciones provenientes de múltiples fuentes con estructuras heterogéneas.**

---

## 📋 Tabla de Contenidos

- [Descripción General](#descripción-general)
- [Características Principales](#características-principales)
- [Arquitectura del Sistema](#arquitectura-del-sistema)
- [Requisitos de Instalación](#requisitos-de-instalación)
- [Guía de Uso](#guía-de-uso)
- [Formato de Datos](#formato-de-datos)
- [Reglas de Negocio](#reglas-de-negocio)
- [Métricas Generadas](#métricas-generadas)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Tecnologías Utilizadas](#tecnologías-utilizadas)
- [Nota Técnica](#nota-técnica)
- [Contribuciones](#contribuciones)
- [Licencia](#licencia)
- [Autor](#autor)

---

## 📖 Descripción General

El **Sistema de Normalización de Transacciones Multifuente** es una aplicación de escritorio desarrollada en Python que permite:

- **Normalizar** transacciones provenientes de diferentes fuentes con estructuras de datos heterogéneas
- **Validar** automáticamente cada transacción según reglas de negocio predefinidas
- **Analizar** los datos generando métricas y estadísticas en tiempo real
- **Visualizar** los resultados a través de una interfaz gráfica intuitiva y moderna

### 🎯 Objetivo Principal

Proporcionar una solución unificada que transforme datos dispares en un formato estandarizado, facilitando su análisis, validación y toma de decisiones basada en datos.

### 👥 Usuarios Objetivo

- Analistas de datos financieros
- Desarrolladores de sistemas de pago
- Equipos de auditoría y cumplimiento
- Profesionales de TI que trabajan con integración de sistemas

---

## ✨ Características Principales

### 🔄 Normalización Inteligente
- **Detección automática de fuente**: Identifica el origen de cada transacción (3 formatos diferentes soportados)
- **Conversión de montos**: Maneja diferentes formatos numéricos (100.50, €99,99, 10050)
- **Normalización de monedas**: Convierte códigos y símbolos a formato ISO 4217 (USD, EUR, GBP, MXN, COP)
- **Estandarización de fechas**: Unifica múltiples formatos a ISO 8601
- **Mapeo de estados**: Convierte estados dispares a un conjunto estándar (SUCCESS, FAILED, PENDING)

### ✅ Validación Robusta
- **8 reglas de validación** implementadas:
  1. Campos obligatorios (8 campos requeridos)
  2. ID único y no vacío
  3. Monto positivo (> 0)
  4. Moneda válida (lista aprobada)
  5. Formato ISO 8601
  6. Estado permitido
  7. customer_id alfanumérico (3-20 caracteres)
  8. merchant_id alfanumérico (3-20 caracteres)

### 📊 Métricas Avanzadas
- **Estadísticas generales**: Total de transacciones, válidas vs inválidas, porcentajes
- **Análisis financiero**: Monto total, promedio, comisiones e impuestos
- **Distribuciones**: Por estado, moneda, categoría, fuente
- **Rangos temporales**: Fechas de inicio y fin del conjunto de datos

### 🎨 Interfaz Moderna
- **Diseño profesional**: Tarjetas de métricas, colores personalizados, tipografía moderna
- **Navegación por pestañas**: Resumen General, Transacciones Válidas, Transacciones Inválidas
- **Visualización de datos**: Gráficos de barras y circulares con Matplotlib
- **Exportación de datos**: Descarga de JSON normalizado con metadata
- **Feedback visual**: Barras de estado, colores por estado (verde/rojo)

---

## 🏗️ Arquitectura del Sistema

### Pipeline de Procesamiento
