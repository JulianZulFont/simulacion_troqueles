# Proyecto SimPy + Dash - Abastecimiento y Ensamble

## Archivos

- `app.py`: aplicación Dash principal.
- `simulacion.py`: motor de simulación con SimPy.
- `visual_simulacion.py`: visualización 2D del proceso.
- `requirements.txt`: librerías necesarias.

## Instalar dependencias

```bash
pip install -r requirements.txt
```

## Ejecutar

```bash
python app.py
```

Luego abrir:

```text
http://127.0.0.1:8050/
```

La visualización 2D usa un slider de tiempo. Mueve el slider para ver el estado del abastecedor, mesas, inventarios y unidades ensambladas.
