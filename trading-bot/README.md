# Bot de trading en modo simulado (Freqtrade)

Bot de seguimiento de tendencia sobre BTC/USDT y ETH/USDT en velas de 4 h, configurado para Kraken en **modo simulado** (`dry_run: true`, saldo ficticio de 1.000 USDT). No opera con dinero real.

## Estado: la estrategia NO pasa los filtros

Backtest hecho el 2026-12-08 con Freqtrade 2026.11. Precios del archivo público de Binance (2018-01 a 2026-11), comisión del 0,4 % por operación.

| Periodo | Resultado | Mercado | Operaciones |
|---|---|---|---|
| 2018-03 a 2024-03 (diseño) | +1.682 % | +531 % | 64 |
| 2024-04 a 2026-11 (datos reservados) | −13,7 % | −34,7 % | 35 |
| Reservados, con coste doble (0,8 %) | −24,9 % | −34,7 % | 35 |

Años con ganancia: 5 de 9 (pierde en 2018, 2022, 2025 y 2026). Caída máxima de la cuenta: 34 %.

Pierde dinero en los datos que no había visto, así que no hay evidencia de ventaja. No debe pasar a dinero real.

## Registro de intentos (5 probados, 0 aprobados)

Comisión del 0,4 % por operación. «Reservado» = 2024-04 a 2026-11, periodo en que el mercado cayó alrededor de un 34 %.

| # | Estrategia | Velas | Diseño (2018–2024-03) | Reservado | Veredicto |
|---|---|---|---|---|---|
| 1 | TrendBreakout (ruptura 20 días) | 4 h | +1.682 % | −13,7 % | Rechazada: pierde en reservado |
| 2 | Mismas reglas, velas más cortas | 1 h | no medido aparte | −27,1 % | Rechazada |
| 3 | Mismas reglas, velas más cortas | 15 min | no medido aparte | −90,2 % | Rechazada: las comisiones la arruinan |
| 4 | DipInUptrend (compra de caídas) | 4 h | −50,1 % | no probado | Rechazada ya en diseño |
| 5 | DailyTrend (media de 100 días) | 1 día | +1.310 % | −5,6 % (−20,4 % a coste doble) | Rechazada: pierde en reservado |

Las candidatas 4 y 5 están en `user_data/strategies/RejectedCandidates.py`. El periodo reservado ya se ha consultado con varias estrategias, así que cada prueba nueva sobre él vale menos como evidencia.

## Uso

```bash
# Simulado 24/7 (requiere Docker; este fichero no se ha probado en la sesión que lo creó)
docker compose up -d
docker compose logs -f

# O sin Docker
python3 -m venv .venv && . .venv/bin/activate && pip install freqtrade
freqtrade trade -c user_data/config.json --userdir user_data -s TrendBreakout

# Repetir el backtest
python tools/fetch_binance_history.py user_data/data/kraken 4h
freqtrade backtesting -c user_data/config.json --userdir user_data -s TrendBreakout \
  --timerange 20240401-20261201 --fee 0.004
```

## Antes de usar dinero real

1. Una estrategia que gane en datos reservados y con coste doble.
2. Al menos 60 días en simulado con resultados coherentes con el backtest.
3. Claves de API de Kraken **sin permiso de retirada**, en `config.private.json` (ignorado por git), nunca en este repositorio.
4. Empezar con el 1–2 % del capital.
