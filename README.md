# Bot de pronósticos de fútbol

Web de una sola página que pronostica partidos de la **Champions League** (fase de liga) y de **LaLiga, Premier League, Serie A, Bundesliga y Ligue 1**.

Eliges un partido (o lo escribes en el chat, por ejemplo «Barça - City» o «Betis - Sevilla») y el bot te da, en pestañas:

- **Resultado**: 1X2 con cuota justa, marcador más probable, tabla de marcadores (0-0 a 5-5), primer gol y doble oportunidad
- **Goles**: más/menos de 0,5 a 4,5, ambos marcan, goles exactos y goles de cada equipo
- **Córners**: córners esperados, quién saca más, líneas totales y por equipo
- **Tarjetas**: amarillas esperadas, quién ve más, líneas totales y por equipo, probabilidad de roja
- **Descanso**: 1X2 al descanso, goles en la primera parte y descanso/final
- **Hándicap**: hándicap asiático de −1,5 a +1,5 para los dos equipos
- **Jugadores**: probabilidad de marcar, tiros a puerta, faltas hechas, faltas recibidas y tarjeta de cada jugador, con la opción de marcar a quien no juega


Además: recomendación con nivel de confianza, ajustes de forma, bajas, árbitro, derbi y campo neutral, y un comparador para ver si la cuota de tu casa tiene valor en cualquier mercado.

Si escribes dos equipos de ligas distintas que están en la Champions (por ejemplo «Arsenal - Madrid»), el bot usa la Champions.

## Cómo usarla

Abre `index.html` en el navegador. No necesita servidor ni instalación.

Para publicarla gratis con GitHub Pages: *Settings → Pages → Deploy from a branch → main / (root)*.

> El chat con IA solo funciona dentro de Claude. Fuera de Claude el bot responde en modo rápido: reconoce los equipos que escribes y calcula el pronóstico igual.

## Cómo calcula

1. **Fuerza de cada equipo** (goles por partido sobre la media):
   `fuerza = 0,658 × (puntos − media_liga × PJ) / (PJ + 6) + 0,293 × (nivel − nivel_medio)`
   El `+6` suaviza el efecto de pocas jornadas. El nivel de plantilla (1-5) es una estimación editable.
2. **Goles esperados**: la diferencia de fuerza más la ventaja de local (0,27 goles) se reparte sobre la media de goles de la liga:
   `x = asinh(diferencia / (2 × media))`, `local = media × e^x`, `visitante = media × e^−x`.
3. **Marcadores**: Poisson con corrección Dixon-Coles (ρ = −0,027) hasta 10-10. De ahí salen el 1X2, los goles, el hándicap asiático y el primer gol.
4. **Champions**: la fuerza usa los puntos de la fase de liga, el nivel (0,419 por punto de nivel) y la forma en la liga doméstica (×0,556). Ventaja de local: 0,32 goles. Media: 1,55 goles por equipo.
5. **Marcador pronosticado**: si |P(1) − P(2)| < 12 puntos, empate; si no, gana el favorito. Dentro de ese resultado, el marcador más probable. Con los 67 partidos de calibración salen un 22 % de empates (la media del modelo es 23 %) y los acertantes de signo esperados bajan solo del 52,6 % al 49,4 %.
6. **Descanso**: la primera parte tiene el 45 % de los goles esperados. El descanso/final se reescala para que cuadre con el 1X2 final.
7. **Córners**: media de la competición, repartida según la diferencia de fuerza (+7 % de reparto por cada gol de diferencia). Binomial negativa con varianza 1,3 × media.
8. **Tarjetas**: media de amarillas y rojas de la competición. El visitante y el equipo más débil ven más; los partidos igualados, los derbis (+15 %) y un árbitro estricto (+20 %) suben el total. Binomial negativa con varianza 1,35 × media.
9. **Datos por equipo (Champions y LaLiga)**: cada equipo tiene sus medias de esta temporada, con un peso `partidos / (partidos + 6)`:
   - Champions: córners que saca y amarillas que ve por partido (StatMuse, 5 jornadas). Como los córners ya reflejan la fuerza, el reparto por fuerza baja a +3,5 % por gol.
   - LaLiga: córners totales en sus partidos (APWin) y amarillas por partido (ESPN). El total del partido es `media + (equipo local − media) + (visitante − media)`.
   - Premier, Serie A, Bundesliga y Ligue 1 usan todavía solo la media de la competición.

10. **Jugadores**: de cada una de las cinco ligas se guardan los 50 primeros de playerstats.football en tiros a puerta, faltas cometidas, faltas recibidas y amarillas, con sus minutos (`modelo/jugadores/<liga>.txt`). `modelo/jugadores.py` pasa cada dato a «por 90 minutos», suavizado hacia la mediana de su lista con 270 minutos de peso, y calcula qué parte de los minutos de su equipo juega cada uno.
    - Tiros a puerta esperados = tasa × minutos habituales × (goles esperados del equipo en el partido / goles esperados contra un rival medio)^0,8.
    - Probabilidad de marcar = 1 − e^(−tiros a puerta esperados × 0,3 × factor del partido).
    - Faltas hechas y tarjetas suben si su equipo es el más débil (hasta +25 %), con árbitro estricto o en derbi; las faltas recibidas suben si su equipo es el más fuerte.
    - En la Champions se usan los datos de liga; los equipos de fuera de las cinco grandes ligas no tienen datos de jugadores.

Los datos por equipo están en `stats` dentro de cada competición en `modelo/datos.json`: `[partidos, córners a favor por partido, córners totales en sus partidos, amarillas por partido]`.

Los parámetros de goles se ajustaron con 67 partidos (49 de liga y 18 de la jornada 6 de Champions): el modelo queda a 4,2 y 3,7 puntos de media de las probabilidades de referencia externas.

| Competición | Goles/equipo | Córners (local–visitante) | Amarillas | Rojas |
|---|---|---|---|---|
| LaLiga | 1,30 | 5,58 – 4,40 | 4,43 | 0,26 |
| Premier League | 1,42 | 5,51 – 4,89 | 3,7 | 0,10 |
| Serie A | 1,33 | 5,2 – 4,17 | 3,9 | 0,21 |
| Bundesliga | 1,58 | 5,57 – 4,15 | 4,05 | 0,15 |
| Ligue 1 | 1,40 | 4,8 – 4,48 | 3,8 | 0,33 |
| Champions | 1,55 | 5,33 – 4,04 | 3,44 | 0,14 |

## Actualizar los datos

Los datos viven en `modelo/datos.json` (fecha `updated`, victorias, empates y derrotas, próxima jornada, medias y datos por equipo) y `modelo/niveles.json` (nivel de plantilla). `index.html` se genera a partir de `plantilla.html`:

```bash
python3 modelo/jugadores.py   # pasa las listas de jugadores a datos.json
python3 modelo/construir.py   # genera index.html con los datos
python3 modelo/validar.py     # comprueba que todo cuadra
```

No edites `index.html` a mano: se sobrescribe al construir. Una tarea programada de Claude actualiza los datos cada semana y hace push a `main`.

También se pueden editar los datos desde la propia web, en «Datos y nivel de los equipos»; esos cambios se guardan solo en tu navegador.

`modelo/` contiene una copia de los datos y el script para reajustar los parámetros:

```bash
pip install numpy scipy
python3 modelo/ajuste.py
```

## Aviso

Son probabilidades, no certezas. El modelo no sabe de lesiones ni de noticias. Si apuestas, pon un límite.

Datos: clasificaciones y estadísticas a 8 de diciembre de 2026. Medias de LaLiga y Champions de la temporada 2026/27; las del resto de ligas, de 2024/25 y 2025/26.
