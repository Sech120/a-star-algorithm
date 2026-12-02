# 🚇 Stockholm Metro Route Planner with A\*

**English** · [Español](README.es.md)

A web application that finds the optimal route between two stations of the **Stockholm** metro and commuter train network using the **A\* (A-star)** informed search algorithm. Besides the route, it estimates the travel time, the waiting time at each transfer based on each line's real timetables, and the approximate arrival time. Routes can be exported to PDF.

Developed as a **Bachelor's thesis** (*Trabajo de Fin de Grado*, TFG) at the Universidad Politécnica de Madrid. The application's interface is in Spanish.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-web-000000?logo=flask&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-graphs-2C6EAB)
![Leaflet](https://img.shields.io/badge/Leaflet-maps-199900?logo=leaflet&logoColor=white)
![WeasyPrint](https://img.shields.io/badge/WeasyPrint-PDF-F6A01A)

---

## Contents

- [Features](#features)
- [How it works](#how-it-works)
  - [Modelling the network as a graph](#1-modelling-the-network-as-a-graph)
  - [The A\* algorithm](#2-the-a-algorithm)
  - [Metro ↔ train transfer penalty](#3-metro--train-transfer-penalty)
  - [Travel times and timetables](#4-travel-times-and-timetables)
- [Project structure](#project-structure)
- [Installation and running](#installation-and-running)
- [Usage](#usage)
- [Limitations and future work](#limitations-and-future-work)
- [Author](#author)

---

## Features

- **Optimal route** between any pair of the 52 modelled stations, computed with A\*.
- **Five lines**: three metro lines (blue, red and green) and two train lines (orange and pink).
- **Travel time estimate** based on each line's real average speed.
- **Transfer waiting times** computed from each line's timetable for every day of the week ([`horarios.json`](app/horarios.json)).
- **Night closures**: if you leave when no trains are running, the app tells you how long until the first one.
- **Configurable departure time and day**. If not given, the current time and day are used.
- **Estimated arrival time**, total distance in km and a leg-by-leg itinerary showing every transfer and its waiting time.
- **Interactive maps** ([Leaflet](https://leafletjs.com/) + OpenStreetMap): in the planner you can click a station to set it as origin or destination, and the result draws the route in each line's colour.
- **Forgiving search**: stations are found with or without diacritics (å, ä, ö) and in any letter case, with autocomplete.
- **Return route** in one click, and the last route is kept under **Mi ruta** (*My route*) even after reloading the page.
- **PDF export** of the route, including the network map.
- **Responsive design** for mobile, tablet and desktop.
- **Home page with a carousel** of the most iconic stations of the Stockholm metro, known as "the world's longest art gallery".

---

## How it works

```mermaid
flowchart LR
    A[User: origin, destination,<br/>time and day] --> B[Graph construction<br/>NetworkX]
    B --> C[A* search]
    C --> D[Optimal route]
    D --> E[Travel time<br/>from each line's speed]
    D --> F[Transfer waits<br/>from horarios.json]
    E --> G[Result: stops, duration,<br/>distance and arrival time]
    F --> G
    G --> H[Route map<br/>Leaflet]
    G --> I[PDF export<br/>WeasyPrint]
```

### 1. Modelling the network as a graph

The network is represented as a [NetworkX](https://networkx.org/) **directed multigraph** (`MultiDiGraph`) where:

- **Nodes** are the stations. Each one has its **real coordinates** (latitude and longitude, taken from Wikidata), which are used by the heuristic.
- **Edges** are the segments between consecutive stations, one per line running along them. For example, between T-Centralen and Gamla Stan there is one edge for the green line and another for the red line. Edges are added in both directions, so in practice the graph is undirected.

Each edge stores these attributes:

| Attribute | Meaning |
|-----------|---------|
| `g` | Real cost of the segment: track distance, in metres. |
| `l` | Line the segment belongs to. |
| `h` | Straight-line distance of the segment, measured by hand. Kept as data, but no longer used by the heuristic. |

Modelled lines (the name used in the code is in brackets):

| Colour | Type | Example stations |
|--------|------|------------------|
| 🔵 Blue (`Azul`) | Metro | Kungsträdgården, T-Centralen, Rådhuset, Fridhemsplan, Solna Centrum… |
| 🔴 Red (`Roja`) | Metro | Ropsten, Östermalmstorg, Tekniska Högskolan, Slussen, Liljeholmen… |
| 🟢 Green (`Verde`) | Metro | Alvik, Odenplan, Hötorget, Gamla Stan, Gullmarsplan, Globen… |
| 🟠 Orange (`Naranja`, line 22) | Train | Solna Centrum, Alvik, Liljeholmen, Globen, Sickla… |
| 🩷 Pink (`Rosa`, line 44) | Train | Odenplan, T-Centralen, Stockholm Södra, Årstaberg… |

### 2. The A\* algorithm

A\* is an informed search algorithm that evaluates, for each node `n`:

$$f(n) = g(n) + h(n)$$

- **`g(n)`**: real accumulated cost from the origin to `n`, that is, the distance travelled plus the transfer penalties (`coste` in the code). The plain distance is stored separately in `gAcumulada` to show it to the user.
- **`h(n)`**: estimate of the remaining distance from `n` to the destination.
- **`f(n)`**: estimated total cost of the path through `n`.

#### The heuristic

`h(n)` is the **straight-line distance** from station `n` to the destination, computed with the **haversine formula** from the coordinates of both stations. No track can be shorter than the straight line, so the estimate should never overshoot.

There is one caveat: the segment distances `g` were measured by hand, and on some segments they come out slightly shorter than the straight line between the coordinates. For example, Mariatorget–Zinkensdamm is 404 m in the data and 600 m in a straight line. To make sure the heuristic never overestimates, the straight-line distance is multiplied by a factor `k`:

$$h(n) = k \cdot d_{\text{straight}}(n, \text{destination}), \qquad k = \min_{\text{segments } (u,v)} \frac{g(u,v)}{d_{\text{straight}}(u,v)} \le 1$$

With the current data, `k ≈ 0.67`. The factor is computed automatically when the graph is built, so it rises on its own if the measured distances are corrected. Since `k · d_straight(u, v) ≤ g(u, v)` on every segment, the triangle inequality guarantees that the heuristic is **admissible and consistent**. A\* therefore always returns the lowest-cost route.

#### Search states

Each state is the pair **(station, line used to reach it)**, not just the station. This is needed because the cost of continuing depends on the line you are on: switching from metro to train carries a penalty. Reaching Liljeholmen on the red line and reaching it on the orange line are therefore different states.

When two paths have the same cost, the one with **fewer transfers** is preferred. This avoids pointless transfers on segments shared by two lines, such as T-Centralen–Gamla Stan–Slussen, shared by the green and red lines.

#### Implementation

The implementation (`a_estrella` in [`app/app.py`](app/app.py)) follows the classic scheme:

1. An **open list** is kept as a priority queue (`heapq`) ordered by `f`, together with a **closed list** (`set`) of already expanded states.
2. Each iteration takes the state with the lowest `f`. If it is already closed, because it was reached earlier by a better path, it is skipped.
3. If the station is the destination, the **path is rebuilt** by following the `padre` (parent) pointers backwards. Because the heuristic is consistent, this first path to the destination is optimal.
4. Otherwise, its neighbours are generated, one per line connecting them, and their `f` is computed. They are only added to the open list if they improve the best known cost for that state.

### 3. Metro ↔ train transfer penalty

The train lines (orange and pink) are faster, but switching from metro to train or back means changing platform or station, which takes time in real life. To stop the algorithm from overusing these lines, a **1000 m penalty is added to the cost `g(n)`** whenever the route switches from a metro line to a train line or vice versa (`calcular_penalizacion_distancia`). The penalty is part of the real path cost, not of the heuristic, which therefore remains admissible.

### 4. Travel times and timetables

**Time on the move.** Each segment's distance is converted into time using its line's average speed:

| Line | Average speed |
|------|---------------|
| Blue | 40.93 km/h |
| Red | 35.92 km/h |
| Green | 29.60 km/h |
| Orange | 60 km/h |
| Pink | 60 km/h |

**Waiting time.** [`app/horarios.json`](app/horarios.json) holds each line's departure times for every day of the week. They are used to compute:

- The wait for the **first train** from the chosen departure time.
- The wait at **each transfer**, chaining the times: each wait starts from the time computed for the previous leg.

**Service gaps.** The nightly closure of each line is taken into account (for example, the blue line does not run between 00:51 and 05:06). Train lines have a different timetable at weekends. If the departure falls within one of these gaps, the user is warned and told when the next train leaves.

The **total travel time** is the time on the move plus all the waits. The **estimated arrival time** is derived from it.

---

## Project structure

```
a-star-algorithm/
├── iniciar.bat                 # ▶ Double-click launcher for Windows
├── iniciar.sh                  # ▶ Launcher for Linux / macOS
├── requirements.txt            # Python dependencies
├── app/                        # Web application
│   ├── app.py                  # Flask app: graph, A*, timetables and web pages
│   ├── horarios.json           # Departure times per line and day of the week
│   ├── templates/
│   │   ├── base.html           # Shared layout: navigation bar and footer
│   │   ├── _macros.html        # Reusable icons and line badges
│   │   ├── inicio.html         # Home page with station carousel
│   │   ├── crear_ruta.html     # Planner: form and interactive map
│   │   ├── paradas.html        # Result: summary, itinerary and route map
│   │   └── paradas_pdf.html    # PDF template (also the printable version)
│   └── static/
│       ├── css/estilos.css     # Interface styles
│       ├── js/mapa.js          # Interactive maps and tabs
│       ├── vendor/leaflet/     # Leaflet 1.9.4 library
│       └── images/             # Network map, icon and station photos
│
└── OLD/                        # Earlier versions, no longer used
    ├── prototipo_escritorio/   # First desktop prototype with Tkinter
    └── web_v1/                 # First version of the web app (no timetables)
```

> The `OLD/` folder keeps earlier versions as a record of how the project evolved. The application does not need them.

---

## Installation and running

### Requirements

- Python **3.10 or later** (tested with 3.14). On Windows, tick **"Add Python to PATH"** when installing it.
- An internet connection the first time (to install the dependencies) and to show the background of the interactive maps. Offline, lines and stations are still drawn.

### Quick start

1. Download or clone the repository:

   ```bash
   git clone https://github.com/Sech120/a-star-algorithm.git
   cd a-star-algorithm
   ```

2. Start the application:
   - **Windows:** double-click **`iniciar.bat`**.
   - **Linux / macOS:** run `sh iniciar.sh` in a terminal.

The first time, the launcher creates the `.venv` virtual environment and installs the dependencies, which takes about a minute. After that it starts straight away. On Windows the browser opens automatically at **http://127.0.0.1:5000**; on Linux and macOS, open that address yourself. To stop the application, close the window or press `Ctrl+C`.

### Manual start

If you prefer to do it step by step:

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

# 2. Install the dependencies
pip install -r requirements.txt

# 3. Start the application
python app/app.py
```

The application is then available at **http://127.0.0.1:5000**.

> **About WeasyPrint (PDF export):** WeasyPrint needs the native Pango libraries. On **Windows**, install GTK3 / MSYS2 following the [official guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows). On Linux, installing `libpango` from the package manager is usually enough. If they are not installed, the application still works: the **Guardar PDF** (*Save PDF*) button opens a printable version that the browser can save as PDF.

---

## Usage

1. Open **Inicio** (*Home*) to see the introduction and the carousel of iconic stations.
2. Go to **Planificar ruta** (*Plan route*, `/crear_ruta`):
   - Type the **origin** and **destination** stations, or click a station on the map and choose **Salir de aquí** (*Start here*) or **Ir aquí** (*Go here*).
   - Optionally choose a **departure time** and **day of the week**. Otherwise the current ones are used.
   - Click **Buscar ruta** (*Find route*).
3. Under **Mi ruta** (*My route*, `/paradas`) you will see:
   - Departure and arrival times, total duration, time on the move, waits and distance.
   - The leg-by-leg itinerary, in each line's colour, with every transfer and its waiting time.
   - The route drawn on the map of Stockholm, or the metro map in the other tab.
4. Click **Guardar PDF** (*Save PDF*) to download the route together with the network map, or **Ruta de vuelta** (*Return route*) to compute the reverse journey.

---

## Limitations and future work

- The modelled network is a **subset** of the real Stockholm network: 52 stations and 5 lines.
- Distances, average speeds and timetables were entered **by hand** from public data. No real-time data is used.
- Some hand-measured distances are shorter than the straight line between stations. This forces the heuristic to be scaled down by the factor `k ≈ 0.67`, which makes it less informed.
- Routes are optimised by **distance** (plus penalties), not by time: transfer waits are computed afterwards, on the route already chosen.

Possible improvements:

- Review the segments whose distance is shorter than the straight line, so that `k` gets closer to 1 and the heuristic becomes more accurate.
- Integrate Stockholm's open transport data API (SL / Trafiklab) for real-time timetables and delays.
- Compute each transfer's wait from the actual arrival time at the transfer station.
- Extend the graph to the rest of the metro, tram and commuter train lines.
- Add automated tests for the algorithm.

---

## Author

**Sergio González**, Bachelor's thesis (*Trabajo de Fin de Grado*), Universidad Politécnica de Madrid (UPM).
