# Prueba de concepto de I0-T3: formatos con un navegador en inglés

Código desechable, no se fusiona con el producto. Comprueba la regla de ADR-0010 (RNF-10):
ningún campo depende del idioma del navegador. Los números y las fechas son texto que la
aplicación interpreta a la española, y el calendario va en castellano.

```sh
.venv/bin/python poc-i0-t3/formats.py
```

Se abre `http://localhost:8090` con un navegador en inglés y se escriben «0,2» en
«Horas» y «25/12/2026» en «Fecha». Los dos calendarios tienen que salir en castellano: el
primero solo con `language="es"` en `ui.run`, como el producto, y el segundo con `locale`
pasado con `.props()`.

El resultado se anota en `docs/prd/mediciones-rnf.md` (RNF-10).
