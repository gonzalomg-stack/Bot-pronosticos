# Bot de pronósticos de fútbol

Web de una sola página que pronostica partidos de la **Champions League** (fase de liga) y de **LaLiga, Premier League, Serie A, Bundesliga y Ligue 1**.

Eliges un partido (o lo escribes en el chat, por ejemplo «Barça - City» o «Betis - Sevilla») y el bot te da, en pestañas:

- **Resultado**: 1X2 con cuota justa, marcador más probable, tabla de marcadores (0-0 a 5-5), primer gol y doble oportunidad
- **Goles**: más/menos de 0,5 a 4,5, ambos marcan, goles exactos y goles de cada equipo
- **Córners**: córners esperados, quién saca más, líneas totales y por equipo
- **Tarjetas**: amarillas esperadas, quién ve más, líneas totales y por equipo, probabilidad de roja
- **Descanso**: 1X2 al descanso, goles en la primera parte y descanso/final
- **Hándicap**: hándicap asiático de −1,5 a +1,5 para los dos equipos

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
5. **Descanso**: la primera parte tiene el 45 % de los goles esperados. El descanso/final se reescala para que cuadre con el 1X2 final.
6. **Córners**: media de la competición (FootyStats 2024/25), repartida según la diferencia de fuerza (+7 % de reparto por cada gol de diferencia). Binomial negativa con varianza 1,3 × media.
7. **Tarjetas**: media de amarillas y rojas de la competición (temporadas 2024/25 y 2025/26). El visitante y el equipo más débil ven más; los partidos igualados, los derbis (+15 %) y un árbitro estricto (+20 %) suben el total. Binomial negativa con varianza 1,35 × media.

Córners y tarjetas son estimaciones por competición, no por equipo: úsalas con más prudencia que el 1X2.

Los parámetros de goles se ajustaron con 67 partidos (49 de liga y 18 de la jornada 6 de Champions): el modelo queda a 4,2 y 3,7 puntos de media de las probabilidades de referencia externas.

| Competición | Goles/equipo | Córners (local–visitante) | Amarillas | Rojas |
|---|---|---|---|---|
| LaLiga | 1,30 | 5,2 – 4,1 | 4,2 | 0,29 |
| Premier League | 1,42 | 5,51 – 4,89 | 3,7 | 0,10 |
| Serie A | 1,33 | 5,2 – 4,17 | 3,9 | 0,21 |
| Bundesliga | 1,58 | 5,57 – 4,15 | 4,05 | 0,15 |
| Ligue 1 | 1,40 | 4,8 – 4,48 | 3,8 | 0,33 |
| Champions | 1,55 | 5,42 – 4,10 | 3,8 | 0,17 |

## Actualizar los datos

Los datos están dentro de `index.html`, en la constante `DATA` (victorias, empates y derrotas de cada equipo, próxima jornada y medias de goles, córners y tarjetas) y `TIERS` (nivel de plantilla). También se pueden editar desde la propia web, en «Datos y nivel de los equipos»; esos cambios se guardan solo en tu navegador.

`modelo/` contiene una copia de los datos y el script para reajustar los parámetros:

```bash
pip install numpy scipy
python3 modelo/ajuste.py
```

## Aviso

Son probabilidades, no certezas. El modelo no sabe de lesiones ni de noticias. Si apuestas, pon un límite.

Datos: clasificaciones a 8 de diciembre de 2026.
