# local-access Specification

## Purpose

Impedir que la herramienta se abra desde fuera del equipo del diseñador, también a
través de su propio navegador con una página maliciosa (*DNS rebinding*), sin cuentas
ni contraseñas (ADR-0013, RNF-8).

## Requirements

### Requirement: Solo se aceptan los nombres del propio equipo
La aplicación SHALL atender las peticiones HTTP y WebSocket cuya cabecera `Host` sea
`localhost` o `127.0.0.1`, con o sin puerto, y MUST rechazar con un 400 cualquier otra.
La lista de nombres admitidos MUST ser fija en el código, sin ningún ajuste por
configuración ni por variable de entorno.

#### Scenario: Petición desde el propio equipo
- **WHEN** llega una petición a la página de inicio con `Host: localhost:8080`
- **THEN** la aplicación responde con 200

#### Scenario: Petición con la dirección de bucle local
- **WHEN** llega una petición a la página de inicio con `Host: 127.0.0.1:8080`
- **THEN** la aplicación responde con 200

#### Scenario: Petición con un nombre ajeno
- **WHEN** llega una petición a la página de inicio con `Host: attacker.example`
- **THEN** la aplicación responde con 400 y no muestra la página

### Requirement: Los tests de interfaz pasan por el filtro real
Los tests de interfaz SHALL ejecutarse contra la aplicación con el filtro de `Host`
activo, presentándose como `localhost`, sin ningún ajuste en el código de producción para
los tests.

#### Scenario: Test de interfaz con el filtro activo
- **GIVEN** la aplicación con el filtro de `Host` tal como se ejecuta en producción
- **WHEN** un test de interfaz abre la página de inicio
- **THEN** la página se abre y el test puede comprobar su contenido
