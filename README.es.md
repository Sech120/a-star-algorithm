# 🚇 Planificador de rutas del Metro de Estocolmo con A\*

[English](README.md) · **Español**

Aplicación web que calcula la ruta óptima entre dos estaciones de la red de metro y tren de cercanías de **Estocolmo** usando el algoritmo de búsqueda informada **A\* (A estrella)**. Además de la ruta, estima la duración del viaje, el tiempo de espera en cada transbordo según los horarios reales de cada línea y la hora aproximada de llegada. El resultado se puede exportar a PDF.

Proyecto desarrollado como **Trabajo de Fin de Grado (TFG)**.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-web-000000?logo=flask&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-grafos-2C6EAB)
![Leaflet](https://img.shields.io/badge/Leaflet-mapas-199900?logo=leaflet&logoColor=white)
![WeasyPrint](https://img.shields.io/badge/WeasyPrint-PDF-F6A01A)

---

## Índice

- [Funcionalidades](#funcionalidades)
- [Cómo funciona](#cómo-funciona)
  - [Modelado de la red como grafo](#1-modelado-de-la-red-como-grafo)
  - [El algoritmo A\*](#2-el-algoritmo-a)
  - [Penalización por transbordo metro ↔ tren](#3-penalización-por-transbordo-metro--tren)
  - [Cálculo de tiempos y horarios](#4-cálculo-de-tiempos-y-horarios)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Instalación y ejecución](#instalación-y-ejecución)
- [Uso](#uso)
- [Limitaciones y trabajo futuro](#limitaciones-y-trabajo-futuro)
- [Autor](#autor)

---

## Funcionalidades

- **Cálculo de la ruta óptima** entre cualquier par de las 52 estaciones modeladas, mediante A\*.
- **Cinco líneas**: tres de metro (azul, roja y verde) y dos de tren (naranja y rosa).
- **Estimación del tiempo de trayecto** a partir de la velocidad media real de cada línea.
- **Tiempos de espera en transbordos** calculados con los horarios de paso de cada línea para cada día de la semana ([`horarios.json`](app/horarios.json)).
- **Franjas sin servicio nocturno**: si sales cuando no circulan trenes, la aplicación te dice cuánto falta para el primero.
- **Hora y día de salida configurables**. Si no se indican, se usan la hora y el día actuales.
- **Hora estimada de llegada**, distancia total en km y un itinerario por tramos con cada transbordo y su espera.
- **Mapas interactivos** ([Leaflet](https://leafletjs.com/) + OpenStreetMap): en el planificador se puede pulsar una estación para elegirla como origen o destino, y en el resultado se dibuja la ruta con el color de cada línea.
- **Búsqueda tolerante**: las estaciones se encuentran escritas con o sin tildes y en mayúsculas o minúsculas, con autocompletado.
- **Ruta de vuelta** con un solo clic, y la última ruta se conserva en **Mi ruta** aunque se recargue la página.
- **Exportación de la ruta a PDF**, con el plano de la red incluido.
- **Diseño adaptable** a móvil, tableta y escritorio.
- **Página de inicio con un carrusel** sobre las estaciones más emblemáticas del metro de Estocolmo, conocido por ser "la galería de arte más larga del mundo".

---

## Cómo funciona

```mermaid
flowchart LR
    A[Usuario: origen, destino,<br/>hora y día] --> B[Construcción del grafo<br/>NetworkX]
    B --> C[Búsqueda A*]
    C --> D[Ruta óptima]
    D --> E[Tiempo de trayecto<br/>según velocidad de cada línea]
    D --> F[Esperas en transbordos<br/>según horarios.json]
    E --> G[Resultado: paradas, duración,<br/>distancia y hora de llegada]
    F --> G
    G --> H[Mapa de la ruta<br/>Leaflet]
    G --> I[Exportar a PDF<br/>WeasyPrint]
```

### 1. Modelado de la red como grafo

La red se representa como un **multigrafo dirigido** de [NetworkX](https://networkx.org/) (`MultiDiGraph`) en el que:

- **Nodos**: las estaciones. Cada una tiene sus **coordenadas reales** (latitud y longitud, obtenidas de Wikidata), que se usan para la heurística.
- **Aristas**: los tramos entre estaciones consecutivas, una por cada línea que los recorre. Por ejemplo, entre T-Centralen y Gamla Stan hay una arista de la línea verde y otra de la roja. Se añaden en ambos sentidos, así que en la práctica el grafo es bidireccional.

Cada arista guarda estos atributos:

| Atributo | Significado |
|----------|-------------|
| `g` | Coste real del tramo: distancia recorrida por la vía, en metros. |
| `l` | Línea a la que pertenece el tramo. |
| `h` | Distancia en línea recta del tramo, medida a mano. Se conserva como dato, pero la heurística ya no la usa. |

Líneas modeladas:

| Color | Tipo | Ejemplo de estaciones |
|-------|------|-----------------------|
| 🔵 Azul | Metro | Kungsträdgården, T-Centralen, Rådhuset, Fridhemsplan, Solna Centrum… |
| 🔴 Roja | Metro | Ropsten, Östermalmstorg, Tekniska Högskolan, Slussen, Liljeholmen… |
| 🟢 Verde | Metro | Alvik, Odenplan, Hötorget, Gamla Stan, Gullmarsplan, Globen… |
| 🟠 Naranja (línea 22) | Tren | Solna Centrum, Alvik, Liljeholmen, Globen, Sickla… |
| 🩷 Rosa (línea 44) | Tren | Odenplan, T-Centralen, Stockholm Södra, Årstaberg… |

### 2. El algoritmo A\*

A\* es un algoritmo de búsqueda informada que, para cada nodo `n`, evalúa:

$$f(n) = g(n) + h(n)$$

- **`g(n)`**: coste real acumulado desde el origen hasta `n`, es decir, la distancia recorrida más las penalizaciones por transbordo (`coste` en el código). La distancia sola se guarda aparte en `gAcumulada` para mostrarla al usuario.
- **`h(n)`**: estimación de la distancia que falta desde `n` hasta el destino.
- **`f(n)`**: coste total estimado del camino que pasa por `n`.

#### La heurística

`h(n)` es la **distancia en línea recta** desde la estación `n` hasta el destino, calculada con la **fórmula de Haversine** a partir de las coordenadas de ambas estaciones. Ningún trayecto por vía puede ser más corto que la línea recta, así que la estimación nunca debería pasarse.

Hay un matiz: las distancias `g` de los tramos se midieron a mano, y en algunos tramos salen algo menores que la línea recta entre las coordenadas. Por ejemplo, Mariatorget–Zinkensdamm mide 404 m en los datos y 600 m en línea recta. Para que la heurística nunca sobreestime, la línea recta se multiplica por un factor `k`:

$$h(n) = k \cdot d_{\text{recta}}(n, \text{destino}), \qquad k = \min_{\text{tramos } (u,v)} \frac{g(u,v)}{d_{\text{recta}}(u,v)} \le 1$$

Con los datos actuales, `k ≈ 0,67`. El factor se calcula automáticamente al crear el grafo, así que si se corrigen las distancias medidas, sube solo. Como `k · d_recta(u, v) ≤ g(u, v)` en todos los tramos, la desigualdad triangular garantiza que la heurística es **admisible y consistente**. Por tanto, A\* devuelve siempre la ruta de menor coste.

#### Estados de la búsqueda

Cada estado es el par **(estación, línea por la que se llega)**, no solo la estación. Hace falta porque el coste de seguir depende de la línea en la que se va: cambiar de metro a tren tiene penalización. Llegar a Liljeholmen en la línea roja y llegar en la naranja son, por tanto, estados distintos.

Si dos caminos tienen el mismo coste, se prefiere el que tiene **menos transbordos**. Así se evitan transbordos innecesarios en los tramos que comparten dos líneas, como T-Centralen–Gamla Stan–Slussen, compartido por la verde y la roja.

#### Implementación

La implementación (`a_estrella` en [`app/app.py`](app/app.py)) sigue el esquema clásico:

1. Se mantiene una **lista abierta** como cola de prioridad (`heapq`) ordenada por `f`, y una **lista cerrada** (`set`) con los estados ya expandidos.
2. En cada iteración se extrae el estado con menor `f`. Si ya estaba cerrado, porque se llegó antes a él por un camino mejor, se descarta.
3. Si la estación es el destino, se **reconstruye el camino** siguiendo los punteros `padre` hacia atrás. Al ser la heurística consistente, este primer camino al destino es óptimo.
4. Si no, se generan sus vecinos, uno por cada línea que los une, y se calcula su `f`. Solo se añaden a la lista abierta si mejoran el mejor coste conocido para ese estado.

### 3. Penalización por transbordo metro ↔ tren

Las líneas de tren (naranja y rosa) son más rápidas, pero cambiar de metro a tren o al revés implica cambiar de andén o de estación, lo que en la realidad cuesta tiempo. Para evitar que el algoritmo abuse de estas líneas, se suma una **penalización de 1000 m al coste `g(n)`** cada vez que la ruta pasa de una línea de metro a una de tren o viceversa (`calcular_penalizacion_distancia`). La penalización forma parte del coste real del camino y no de la heurística, que así sigue siendo admisible.

### 4. Cálculo de tiempos y horarios

**Tiempo en movimiento.** La distancia de cada tramo se convierte a tiempo con la velocidad media de su línea:

| Línea | Velocidad media |
|-------|-----------------|
| Azul | 40,93 km/h |
| Roja | 35,92 km/h |
| Verde | 29,60 km/h |
| Naranja | 60 km/h |
| Rosa | 60 km/h |

**Tiempo de espera.** [`app/horarios.json`](app/horarios.json) contiene las horas de paso de cada línea para cada día de la semana. Con ellas se calcula:

- La espera hasta el **primer tren** desde la hora de salida indicada.
- La espera en **cada transbordo**, encadenando las horas: cada espera parte de la hora calculada para el tramo anterior.

**Franjas sin servicio.** Se tiene en cuenta el cierre nocturno de cada línea (por ejemplo, la línea azul no circula entre las 00:51 y las 05:06). Las líneas de tren tienen un horario distinto el fin de semana. Si la salida cae dentro de una de estas franjas, se avisa al usuario y se le indica la hora del próximo tren.

El **tiempo total de viaje** es la suma del tiempo en movimiento y de todas las esperas. A partir de él se obtiene la **hora estimada de llegada**.

---

## Estructura del proyecto

```
a-star-algorithm/
├── iniciar.bat                 # ▶ Arranque con doble clic en Windows
├── iniciar.sh                  # ▶ Arranque en Linux / macOS
├── requirements.txt            # Dependencias de Python
├── app/                        # Aplicación web
│   ├── app.py                  # Aplicación Flask: grafo, A*, horarios y páginas web
│   ├── horarios.json           # Horarios de paso por línea y día de la semana
│   ├── templates/
│   │   ├── base.html           # Estructura común: barra de navegación y pie
│   │   ├── _macros.html        # Iconos e insignias de línea reutilizables
│   │   ├── inicio.html         # Portada con carrusel de estaciones
│   │   ├── crear_ruta.html     # Planificador: formulario y mapa interactivo
│   │   ├── paradas.html        # Resultado: resumen, itinerario y mapa de la ruta
│   │   └── paradas_pdf.html    # Plantilla del PDF (y de la versión imprimible)
│   └── static/
│       ├── css/estilos.css     # Estilos de la interfaz
│       ├── js/mapa.js          # Mapas interactivos y pestañas
│       ├── vendor/leaflet/     # Librería Leaflet 1.9.4
│       └── images/             # Plano de la red, icono y fotos de estaciones
│
└── OLD/                        # Versiones anteriores, ya no se usan
    ├── prototipo_escritorio/   # Primer prototipo de escritorio con Tkinter
    └── web_v1/                 # Primera versión de la aplicación web (sin horarios)
```

> La carpeta `OLD/` conserva las versiones anteriores como registro de la evolución del proyecto. La aplicación no las necesita.

---

## Instalación y ejecución

### Requisitos

- Python **3.10 o superior** (probado con 3.14). En Windows, marca **"Add Python to PATH"** al instalarlo.
- Conexión a internet la primera vez (para instalar las dependencias) y para ver el fondo de los mapas interactivos. Sin conexión se siguen dibujando las líneas y las estaciones.

### Arranque rápido

1. Descarga o clona el repositorio:

   ```bash
   git clone https://github.com/Sech120/a-star-algorithm.git
   cd a-star-algorithm
   ```

2. Arranca la aplicación:
   - **Windows:** haz doble clic en **`iniciar.bat`**.
   - **Linux / macOS:** ejecuta `sh iniciar.sh` en una terminal.

La primera vez, el lanzador crea el entorno virtual `.venv` e instala las dependencias, lo que tarda un minuto. Las siguientes veces arranca directamente. En Windows el navegador se abre solo en **http://127.0.0.1:5000**; en Linux y macOS, abre esa dirección a mano. Para parar la aplicación, cierra la ventana o pulsa `Ctrl+C`.

### Arranque manual

Si prefieres hacerlo paso a paso:

```bash
# 1. Crear y activar un entorno virtual
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Arrancar la aplicación
python app/app.py
```

La aplicación queda disponible en **http://127.0.0.1:5000**.

> **Nota sobre WeasyPrint (exportación a PDF):** WeasyPrint necesita las bibliotecas nativas de Pango. En **Windows** hay que instalar GTK3 / MSYS2 siguiendo la [guía oficial](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows). En Linux suele bastar con instalar `libpango` desde el gestor de paquetes. Si no están instaladas, la aplicación funciona igual: el botón **Guardar PDF** abre una versión imprimible y el navegador la guarda como PDF.

---

## Uso

1. Entra en **Inicio** para ver la presentación y el carrusel de estaciones emblemáticas.
2. Ve a **Planificar ruta** (`/crear_ruta`):
   - Escribe la estación de **origen** y la de **destino**, o pulsa una estación en el mapa y elige **Salir de aquí** o **Ir aquí**.
   - Si quieres, elige **hora de salida** y **día de la semana**. Si no, se usan los actuales.
   - Pulsa **Buscar ruta**.
3. En **Mi ruta** (`/paradas`) verás:
   - La hora de salida y de llegada, la duración total, el tiempo en movimiento, las esperas y la distancia.
   - El itinerario por tramos, con el color de cada línea, cada transbordo y su espera.
   - La ruta dibujada sobre el mapa de Estocolmo, o el plano del metro en la otra pestaña.
4. Pulsa **Guardar PDF** para descargar la ruta junto con el plano, o **Ruta de vuelta** para calcular el camino inverso.

---

## Limitaciones y trabajo futuro

- La red modelada es un **subconjunto** de la red real de Estocolmo: 52 estaciones y 5 líneas.
- Las distancias, las velocidades medias y los horarios se han introducido **a mano** a partir de datos públicos. No se consultan datos en tiempo real.
- Algunas distancias medidas a mano son menores que la línea recta entre estaciones. Eso obliga a reducir la heurística con el factor `k ≈ 0,67`, que la hace menos informada.
- La ruta se optimiza por **distancia** (más penalizaciones), no por tiempo: las esperas en los transbordos se calculan después, sobre la ruta ya elegida.

Posibles mejoras:

- Revisar las distancias de los tramos que salen menores que la línea recta, para que `k` se acerque a 1 y la heurística sea más precisa.
- Integrar la API de datos abiertos de transporte de Estocolmo (SL / Trafiklab) para tener horarios y retrasos en tiempo real.
- Calcular las esperas de cada transbordo a partir de la hora real de llegada a la estación de transbordo.
- Ampliar el grafo al resto de líneas de metro, tranvía y cercanías.
- Añadir tests automáticos del algoritmo.

---

## Autor

**Sergio González**, Trabajo de Fin de Grado, Universidad Politécnica de Madrid (UPM).
