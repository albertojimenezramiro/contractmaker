# app-startup Specification

## Purpose

Arrancar la herramienta en el equipo del diseñador con un solo comando, dejando los
datos y los PDF en directorios del equipo, como suyos y con las fechas de España
(ADR-0001, ADR-0015).

## Requirements

### Requirement: Arranque con un solo comando
El script de arranque SHALL construir la imagen de producción y arrancar con ella la
aplicación, que MUST quedar disponible en `http://localhost:8080` desde el propio
equipo.

#### Scenario: Arranque en un equipo con Docker
- **GIVEN** un clon del repositorio en un Linux con Docker
- **WHEN** se ejecuta el script de arranque sin argumentos
- **THEN** la imagen se construye y la página de inicio responde en `http://localhost:8080`

### Requirement: Puerto publicado solo en el propio equipo
El script de arranque MUST publicar el puerto de la aplicación solo en `127.0.0.1` del
equipo, nunca en todas las interfaces (ADR-0013, RNF-8).

#### Scenario: Puerto local
- **GIVEN** la aplicación arrancada con el script de arranque
- **WHEN** se consultan los puertos publicados del contenedor
- **THEN** el 8080 está publicado en `127.0.0.1` y no en `0.0.0.0`

### Requirement: Directorios de datos y de salida en el equipo
El script de arranque SHALL montar un directorio de datos y uno de salida del equipo, por
defecto `datos/` y `salida/` junto al script, y SHALL crearlos antes de arrancar si no
existen. Los dos MUST poder cambiarse con las variables de entorno
`CONTRACTMAKER_DATA_DIR` y `CONTRACTMAKER_OUTPUT_DIR`.

#### Scenario: Directorios por defecto que no existen
- **GIVEN** que `datos/` y `salida/` no existen junto al script
- **WHEN** se ejecuta el script de arranque
- **THEN** los dos directorios existen, son del usuario que ejecuta el script y están montados en el contenedor

#### Scenario: Directorio de datos indicado por variable de entorno
- **GIVEN** `CONTRACTMAKER_DATA_DIR` apunta a un directorio que no existe fuera del clon
- **WHEN** se ejecuta el script de arranque
- **THEN** ese directorio se crea y es el que se monta como directorio de datos

### Requirement: Contenedor con el usuario del equipo
El script de arranque SHALL ejecutar el contenedor con el usuario y el grupo de quien lo
ejecuta, para que lo que la aplicación escriba en los directorios montados sea suyo.

#### Scenario: Fichero escrito en el directorio de datos
- **WHEN** el proceso del contenedor, arrancado con el script, escribe un fichero en el directorio de datos
- **THEN** el fichero pertenece al usuario y al grupo de quien ejecutó el script

### Requirement: Funcionamiento con un usuario arbitrario
La aplicación MUST arrancar y servir la página de inicio aunque el usuario del contenedor
no tenga permisos de escritura sobre el directorio de la aplicación ni un directorio
personal propio.

#### Scenario: Usuario sin permisos sobre la imagen
- **GIVEN** la imagen de producción
- **WHEN** se arranca con un usuario y un grupo que no existen en la imagen
- **THEN** la página de inicio responde con 200 a una petición con `Host: localhost`

### Requirement: Hora de España
La aplicación SHALL trabajar con la zona horaria `Europe/Madrid`, sea cual sea la zona
horaria del equipo que la arranca (ADR-0015, RF-29).

#### Scenario: Equipo con otra zona horaria
- **GIVEN** un equipo configurado en otra zona horaria
- **WHEN** la aplicación pide la fecha y la hora actuales
- **THEN** obtiene la hora de `Europe/Madrid`

### Requirement: Aviso si el directorio de datos está en red
Si el sistema de ficheros del directorio de datos es de red o FUSE (`nfs*`, `cifs`,
`smb*`, `fuse.*`), el script de arranque SHALL mostrar un aviso de que la base de datos
puede corromperse y perder cambios, y MUST arrancar igualmente. Si no puede averiguar el
tipo, MUST arrancar sin aviso.

#### Scenario: Directorio de datos en NFS o SMB
- **GIVEN** el directorio de datos está en un sistema de ficheros `nfs*`, `cifs` o `smb*`
- **WHEN** se ejecuta el script de arranque
- **THEN** se muestra el aviso y la aplicación arranca

#### Scenario: Directorio de datos en una carpeta montada desde el gestor de archivos
- **GIVEN** `CONTRACTMAKER_DATA_DIR` apunta a una carpeta montada desde el gestor de archivos (`fuse.gvfsd-fuse`)
- **WHEN** se ejecuta el script de arranque
- **THEN** se muestra el aviso antes de intentar arrancar el contenedor, aunque Docker no pueda montar esa carpeta

#### Scenario: Directorio de datos en un disco local
- **GIVEN** el directorio de datos está en un disco local (`ext4`)
- **WHEN** se ejecuta el script de arranque
- **THEN** no se muestra ningún aviso

#### Scenario: Sin forma de averiguar el tipo
- **GIVEN** el equipo no tiene `findmnt`
- **WHEN** se ejecuta el script de arranque
- **THEN** la aplicación arranca sin aviso

### Requirement: Directorio de configuración propia
Si se indica `CONTRACTMAKER_CONFIG_DIR`, el script de arranque SHALL montar ese
directorio en el contenedor en solo lectura y la aplicación MUST usarlo como directorio
de configuración propia (ADR-0009). Si no se indica, no se monta nada y se usa la
configuración de ejemplo.

#### Scenario: Configuración propia
- **GIVEN** `CONTRACTMAKER_CONFIG_DIR` apunta a un directorio con un `disenador.toml` y una `firma.png` propios
- **WHEN** se ejecuta el script de arranque
- **THEN** la aplicación usa esos datos, y el directorio está montado en solo lectura

#### Scenario: Sin configuración propia
- **WHEN** se ejecuta el script de arranque sin `CONTRACTMAKER_CONFIG_DIR`
- **THEN** la aplicación usa la configuración de ejemplo

### Requirement: El script pasa el directorio de datos a la aplicación
El script de arranque SHALL indicar a la aplicación que tiene un directorio de datos
montado, para que guarde la base de datos en él y no arranque en modo de demostración.

#### Scenario: Base de datos en el directorio de datos
- **GIVEN** la herramienta arrancada con el script de arranque
- **WHEN** se crea un encargo
- **THEN** la base de datos está en el directorio de datos del equipo y es del usuario que ejecutó el script

### Requirement: El script pasa el directorio de salida a la aplicación
El script de arranque SHALL indicar a la aplicación el directorio de salida que monta, para
que deje en él los contratos. Lo que escriba MUST ser del usuario que ejecutó el script, y la
fecha del contrato MUST ser la de España a cualquier hora (RF-23, RF-29, ADR-0015). Si la
aplicación arranca sin directorio de salida, SHALL usar uno temporal y MUST avisar en el
registro de que los PDF no se conservan.

#### Scenario: El contrato queda en el directorio de salida del equipo
- **GIVEN** la herramienta arrancada con el script de arranque
- **WHEN** el diseñador genera un contrato
- **THEN** el PDF está en el directorio de salida del equipo y es del usuario y del grupo que ejecutaron el script

#### Scenario: Un contrato generado de madrugada
- **GIVEN** un equipo en otra zona horaria, y que en España son las 00:30 del 02/02/2027 y en UTC todavía es el 01/02/2027
- **WHEN** el diseñador genera un contrato
- **THEN** el PDF lleva la fecha 02/02/2027

#### Scenario: Arranque sin directorio de salida
- **GIVEN** la imagen de producción arrancada sin directorio de salida
- **WHEN** el diseñador genera un contrato
- **THEN** se genera, y el registro del arranque avisa de que los PDF no se conservan
