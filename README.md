# Bot de pronósticos de fútbol

Web de una sola página que pronostica partidos de **LaLiga, Premier League, Serie A, Bundesliga y Ligue 1**.

Eliges un partido (o lo escribes en el chat, por ejemplo «Betis - Sevilla») y el bot te da:

- Probabilidades 1X2 y su cuota justa
- Marcador más probable y tabla de probabilidades por resultado (0-0 a 5-5)
- Goles esperados de cada equipo
- Más de 1,5 / 2,5 / 3,5 goles, ambos marcan, doble oportunidad y portería a cero
- Recomendación con nivel de confianza
- Ajustes de forma, bajas y campo neutral
- Comparador con las cuotas de tu casa de apuestas para detectar valor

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
3. **Marcadores**: Poisson con corrección Dixon-Coles (ρ = −0,027) hasta 10-10. De ahí salen el 1X2 y el resto de mercados.

Los parámetros se ajustaron con 49 partidos de la jornada del 11 al 18 de diciembre de 2026: el modelo queda a 4,2 puntos de media de las probabilidades de referencia externas.

## Actualizar los datos

Los datos están dentro de `index.html`, en la constante `DATA` (victorias, empates y derrotas de cada equipo y próxima jornada) y `TIERS` (nivel de plantilla). También se pueden editar desde la propia web, en «Datos y nivel de los equipos»; esos cambios se guardan solo en tu navegador.

`modelo/` contiene una copia de los datos y el script para reajustar los parámetros:

```bash
pip install numpy scipy
python3 modelo/ajuste.py
```

## Aviso

Son probabilidades, no certezas. El modelo no sabe de lesiones ni de noticias. Si apuestas, pon un límite.

Datos: clasificaciones a 8 de diciembre de 2026.
