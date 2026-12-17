# Energy Funnel 3D

An interactive Streamlit app for exploring a synthetic energy landscape in three dimensions. Its Turkish interface lets you change surface roughness and simulation settings, watch trial points move, and inspect their model energies.

![A blue and green 3D energy surface with a central basin and smaller local minima](docs/energy-landscape.png)

*Static preview computed from the app’s energy function (seed 9, roughness 2.0). It does not represent a measured protein energy landscape.*

## Run locally

```bash
git clone https://github.com/Osylix/energy-funnel-3d.git
cd energy-funnel-3d
python -m pip install -r requirements.txt
python -m streamlit run energy-funnel-3d.py
```

Open the local URL printed by Streamlit. The app was smoke-tested with Python 3.12.

## What you can explore

- **Synthetic simulation:** adjust roughness, temperature, step size, or iteration count. Press **Simülasyonu Oynat** to move the points using a Metropolis-style acceptance rule. The app keeps the starting and post-run values in a session table.
- **Docking score overlay:** upload a CSV to plot scores grouped by `Exhaustiveness`. The chart uses `Best Score (kcal/mol)` for the vertical coordinate; the horizontal positions and background surface are synthetic. They do not encode docking pose geometry. Try [the synthetic example CSV](examples/synthetic-docking-scores.csv) without using private data.

This is an educational visualization, not a docking engine, a calibrated sampler, or evidence of molecular binding.

See [verified checks and limitations](TESTING.md) for reproducible and manual checks.
