# Arquitectura: contexto y contenedores

Actualizado: <fecha>. Solo recoge decisiones tomadas; cada pieza cita su ADR.

## Contexto

Quién usa el sistema y con qué sistemas externos se relaciona.

```mermaid
flowchart LR
  usuario["<Usuario primario><br/><i>persona</i>"]
  sistema["<Nombre del producto><br/><i>sistema</i>"]
  externo["<Sistema externo><br/><i>externo</i>"]

  usuario -->|"<qué hace>"| sistema
  sistema -->|"<qué intercambia>"| externo
```

## Contenedores

Las piezas que se despliegan o ejecutan por separado, y cómo se comunican.

```mermaid
flowchart LR
  usuario["<Usuario primario>"]

  subgraph sistema["<Nombre del producto>"]
    app["<Contenedor><br/><i><tecnología> · ADR-n</i>"]
    datos[("<Almacén><br/><i><tecnología> · ADR-n</i>")]
  end

  usuario -->|"<protocolo>"| app
  app -->|"<cómo accede>"| datos
```
