# Apocalypse Now — Agente Inteligente en entorno peligroso
 
Proyecto final de la asignatura **Fundamentos de la IA** (IMAT — Comillas ICAI).  
Implementación de un sistema inteligente basado en conocimiento que simula la exploración y toma de decisiones de un agente (el Capitán Willard) en un palacio lleno de trampas y monstruos, con cuatro modos de juego que combinan razonamiento lógico y estadística bayesiana.
 
---
 
## Descripción
 
El agente **Captain Willard (CW)** debe explorar un palacio de 6×6 celdas, evitar trampas y un monstruo, rescatar al **Coronel Kurtz (CK)** y llegar a la salida. El entorno se percibe a través de señales indirectas (brisas, olores, resplandores) y el agente razona sobre ellas para decidir sus movimientos.
 
Se implementan **cuatro versiones** del agente, combinando dos tipos de razonamiento con dos modos de control:
 
| Modo | Razonamiento | Control |
|---|---|---|
| G — Guiado lógico | Base de conocimiento (KB) + lógica proposicional | Manual (usuario) |
| A — Buscador lógico | KB + algoritmo A* | Automático |
| B — Guiado bayesiano | Mapas de probabilidad + Teorema de Bayes | Manual (usuario) |
| BA — Buscador bayesiano | Bayes + A* con movimiento seguro | Automático |
 
---
 
## Estructura del proyecto
 
```
apocalypse-now/
├── kurtz.py                        # Punto de entrada: selector de modo de juego
├── kurzt_guiado.py                 # Modo G: agente guiado con lógica proposicional
├── kurzt_algoritmo_busqueda.py     # Modo A: agente automático con A* y KB lógica
├── kurzt_bayes_guiado.py           # Modo B: agente guiado con inferencia bayesiana
├── kurtz_bayes_algoritmo_busqueda.py  # Modo BA: agente automático con Bayes + A*
└── README.md
```
 
---
 
## Cómo ejecutar
 
**Requisitos:** Python 3.x (sin dependencias externas)
 
```bash
python kurtz.py
```
 
El programa mostrará un menú para seleccionar el modo de juego:
 
```
G   → Guiado lógico       (control manual)
A   → Algoritmo búsqueda  (automático con A*)
B   → Bayes guiado        (control manual con probabilidades)
BA  → Bayes algoritmo     (automático con Bayes + A*)
```
 
En los modos automáticos (A y BA), pulsa **Enter** para avanzar paso a paso y seguir la trayectoria del agente.
 
---
 
## Modos de juego
 
### Modo G — Agente guiado lógico
 
El jugador controla a CW manualmente. El agente mantiene una **base de conocimiento (KB)** de lógica proposicional que se actualiza con cada percepción. Mediante resolución PL (implementada manualmente sin librerías externas), infiere qué celdas son seguras o peligrosas y las muestra en pantalla.
 
**Percepciones:**
- Brisa → trampa en celda adyacente
- Mal olor → monstruo en celda adyacente
- Resplandor → salida cerca
- Grito → monstruo eliminado
- `xx` → celda con incertidumbre
### Modo A — Agente buscador lógico
 
Mismo razonamiento lógico pero con control **totalmente automático**. El agente usa el algoritmo **A\*** para encontrar la ruta más segura hacia CK y luego hacia la salida. Si durante el recorrido detecta peligro inminente, recalcula la ruta. Elimina al monstruo automáticamente cuando lo tiene adyacente.
 
### Modo B — Agente guiado bayesiano
 
El jugador controla a CW, pero el sistema muestra tres **mapas de probabilidad** actualizados en tiempo real:
 
- **Exit map** — probabilidad de que la salida esté en cada celda
- **Traps map** — probabilidad de trampa por celda
- **Monster map** — probabilidad de presencia del monstruo por celda
La inferencia sigue el **Teorema de Bayes**:
 
```
p(τ_kl | e_ij) = p(e_ij | τ_kl) · p(τ_kl) / p(e_ij)
```
 
Cuando una probabilidad alcanza 1.0, el elemento se muestra en rojo en el tablero. El Coronel Kurtz no genera estímulo directo, por lo que su localización siempre se actualiza por Bayes puro.
 
### Modo BA — Agente buscador bayesiano
 
Combina los mapas de probabilidad bayesianos con navegación automática A\*. La función `choose_risky_move()` garantiza que el agente solo se mueva a celdas seguras, y solo asume riesgo cuando no hay alternativa. Es el modo más robusto del sistema.
 
---
 
## Objetivo del juego
 
1. CW empieza en la posición `(0, 0)`.
2. Debe encontrar a CK, oculto en una celda aleatoria.
3. Una vez rescatado CK, ambos deben llegar a la salida.
4. Hay que evitar trampas (fuego, picos, dardos) y al monstruo.
5. Si CW cae en una trampa o es atacado, el juego termina en derrota.
---
 
## Tecnologías y conceptos
 
- Python 3
- Lógica proposicional — resolución PL implementada desde cero
- Algoritmo A* — búsqueda heurística de camino óptimo
- Teorema de Bayes — inferencia probabilística sobre el entorno
- Programación orientada a objetos — clases `Palace`, `CaptainWillard`, `CaptainWillardKB`
---
 
## Autor
 
**Guzman Ignacio Perez Ibarz**
 
Proyecto final — Fundamentos de la Inteligencia Artificial, convocatoria Extraordinaria II.  
Grado en Ingeniería Matemática e Inteligencia Artificial (IMAT) — Comillas ICAI.
