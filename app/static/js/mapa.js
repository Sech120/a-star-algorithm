// Utilidades compartidas por los mapas interactivos (Leaflet) y las pestañas de la web.
const MapaMetro = (() => {
    const CENTRO_ESTOCOLMO = [59.33, 18.04];
    const mapas = [];

    // Quita tildes, mayusculas y espacios sobrantes (igual que normalizar() en app.py)
    function normalizar(texto) {
        return (texto || '')
            .normalize('NFD').replace(/[̀-ͯ]/g, '')
            .toLowerCase().trim().replace(/\s+/g, ' ');
    }

    function disponible() {
        return typeof window.L !== 'undefined';
    }

    function crear(elemento) {
        const mapa = L.map(elemento, { scrollWheelZoom: false }).setView(CENTRO_ESTOCOLMO, 12);

        // Mapa base de OpenStreetMap (en gris mediante CSS para que destaquen las lineas)
        L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
            maxZoom: 19,
        }).addTo(mapa);

        // El zoom con la rueda solo se activa al pulsar el mapa, para no estorbar al hacer scroll
        mapa.on('click', () => mapa.scrollWheelZoom.enable());
        mapa.on('mouseout', () => mapa.scrollWheelZoom.disable());

        mapas.push(mapa);
        return mapa;
    }

    // Dibuja todos los tramos de la red con el color de su linea
    function dibujarRed(mapa, red, { atenuada = false } = {}) {
        const capa = L.layerGroup().addTo(mapa);
        red.tramos.forEach((tramo) => {
            L.polyline(tramo.puntos, {
                color: red.lineas[tramo.linea].color,
                weight: atenuada ? 4 : 5,
                opacity: atenuada ? 0.22 : 0.9,
                lineCap: 'round',
                interactive: false,
            }).addTo(capa);
        });
        return capa;
    }

    // Dibuja un circulo por estacion; las de transbordo son algo mas grandes
    function dibujarEstaciones(mapa, red, { alPulsar = null, atenuada = false } = {}) {
        const capa = L.layerGroup().addTo(mapa);
        red.estaciones.forEach((estacion) => {
            const marcador = L.circleMarker([estacion.lat, estacion.lon], {
                radius: estacion.lineas.length > 1 ? 7 : 5,
                color: '#1b2333',
                weight: 2,
                opacity: atenuada ? 0.3 : 1,
                fillColor: '#fff',
                fillOpacity: atenuada ? 0.5 : 1,
            }).bindTooltip(estacion.nombre, { direction: 'top', offset: [0, -6] });

            if (alPulsar) {
                marcador.on('click', () => alPulsar(estacion));
            }
            marcador.addTo(capa);
        });
        return capa;
    }

    // Marcador con forma de chincheta y una letra (A = origen, B = destino)
    function chincheta(letra, clase) {
        return L.divIcon({
            className: '',
            html: `<div class="pin ${clase}"><span>${letra}</span></div>`,
            iconSize: [30, 30],
            iconAnchor: [15, 36],
            tooltipAnchor: [0, -32],
        });
    }

    // Pestañas: cada boton [role=tab] muestra el panel indicado en aria-controls
    function iniciarPestanas() {
        document.querySelectorAll('[role="tablist"]').forEach((lista) => {
            const pestanas = [...lista.querySelectorAll('[role="tab"]')];
            pestanas.forEach((pestana) => {
                pestana.addEventListener('click', () => seleccionarPestana(pestanas, pestana));
            });
        });
    }

    function seleccionarPestana(pestanas, elegida) {
        pestanas.forEach((pestana) => {
            const activa = pestana === elegida;
            pestana.setAttribute('aria-selected', String(activa));
            document.getElementById(pestana.getAttribute('aria-controls')).hidden = !activa;
        });
        // Leaflet necesita recalcular su tamaño si el mapa estaba oculto
        mapas.forEach((mapa) => mapa.invalidateSize());
    }

    // Si Leaflet no se ha podido cargar, se muestra directamente el plano estatico
    function mostrarPlanoSiNoHayMapa(idPestanaPlano) {
        if (disponible()) {
            return false;
        }
        const pestana = document.getElementById(idPestanaPlano);
        const pestanas = [...pestana.closest('[role="tablist"]').querySelectorAll('[role="tab"]')];
        seleccionarPestana(pestanas, pestana);
        return true;
    }

    document.addEventListener('DOMContentLoaded', iniciarPestanas);

    return { normalizar, disponible, crear, dibujarRed, dibujarEstaciones, chincheta, mostrarPlanoSiNoHayMapa };
})();
