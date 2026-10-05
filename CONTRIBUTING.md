# Cómo contribuir

Esta librería la usan varios proyectos a la vez. Un cambio mal hecho aquí rompe el BOM o
el ruteo de una placa que no es la tuya, así que lee esto antes de tocar nada.

El estándar (nombres, encapsulados, criterio de compra, campos obligatorios) está en el
[README](README.md#estándar). Este documento explica **cómo** hacer el cambio.

---

## Reglas

1. **Un símbolo = una parte comprable.** Footprint, MPN, fabricante y código LCSC van
   fijos en el símbolo. Nunca se completan a mano en el esquemático.
2. **No se modifica un símbolo que ya está en una placa fabricada.** Si cambia la parte,
   el footprint o la numeración de pines, se crea un símbolo nuevo con otro nombre.
   Excepciones: errores de datos (un LCSC o un MPN equivocado) y cambios puramente
   cosméticos del dibujo que no mueven pines.
3. **Nunca cambies la numeración ni la posición de los pines** de un símbolo existente.
   Los cables del esquemático se conectan por posición: mover un pin cambia el netlist de
   todos los proyectos que lo usan.
4. **Un footprint existente no cambia sus pads** (número, posición o tamaño). Si hace
   falta otro land pattern, se crea otro footprint.
5. Cada parte nueva va **verificada en LCSC**: que el código corresponda al MPN, al
   valor y al encapsulado, y que tenga stock (≥20 000 unidades para pasivos).

---

## Flujo de trabajo

La librería se edita desde cualquier proyecto que la tenga como submódulo, o desde un
clon directo de este repo.

### 1. Poner el submódulo en `main`

`git submodule update` deja el submódulo en *detached HEAD*; lo que se commitea ahí queda
suelto. Antes de editar:

```bash
cd <carpeta-kicad>/lib
git checkout main
git pull
```

### 2. Editar en KiCad

- **Símbolos:** Symbol Editor → librería `asimov`.
- **Footprints:** Footprint Editor → librería `asimov`.

#### Agregar una parte nueva

No partas de cero: duplica una parte parecida y cámbiale los datos.

1. Clic derecho sobre una parte similar (p. ej. `R_10K_0805`) → **Duplicate**.
2. Nombre según el estándar: `R_47K_0805`, `C_4.7uF_25V_X5R_0805`…
3. Completa **todos** los campos: `Value`, `Footprint`, `Datasheet`, `Description`,
   `MPN`, `Manufacturer`, `LCSC Part`.
4. Guarda (Ctrl+S).

#### Agregar un footprint propio

1. Guárdalo en `footprints/asimov.pretty/` con el nombre del land pattern.
2. El modelo 3D va en `3dmodels/asimov.3dshapes/` y se referencia como
   `${KIPRJMOD}/lib/3dmodels/asimov.3dshapes/<modelo>.step`.
3. Ajusta offset y rotación del modelo en el Footprint Editor, no en la placa: lo que se
   ajusta en la placa no vuelve a la librería.

### 3. Verificar

Antes de commitear, comprueba que KiCad carga la librería sin errores:

```bash
kicad-cli sym export svg symbols/asimov.kicad_sym -o /tmp/asimov-sym
kicad-cli fp  export svg footprints/asimov.pretty  -o /tmp/asimov-fp
```

Si cambiaste un símbolo que ya usa algún proyecto, corre en ese proyecto el ERC y
compara el netlist antes y después: no debe cambiar ninguna conexión.

### 4. Commit y push

Los mensajes siguen las reglas de commit de ASIMOV: `type[scope]: descripción`, en
español, con body que explique el porqué.

```bash
git add symbols/asimov.kicad_sym
git commit -m "feat[symbols]: agrega R_47K_0805"
git push
```

Scopes habituales: `[symbols]`, `[footprints]`, `[3dmodels]`, `[docs]`.

### 5. Actualizar el proyecto

El proyecto desde el que editaste tiene que registrar la nueva versión de la librería:

```bash
cd ../..          # raíz del repo del proyecto
git add <carpeta-kicad>/lib
git commit -m "build[pcb]: actualiza asimov-kicad-lib"
```

---

## Llevar el cambio a otros proyectos

Cada proyecto queda fijado a un commit de la librería: un cambio aquí no le llega a nadie
hasta que lo pide.

```bash
git submodule update --remote <carpeta-kicad>/lib
git add <carpeta-kicad>/lib
git commit -m "build[pcb]: actualiza asimov-kicad-lib"
```

Después, en KiCad:

1. Esquemático → *Tools → Update Symbols from Library*.
2. PCB → *Tools → Update PCB from Schematic*.

`git submodule update --remote` también deja el submódulo en *detached HEAD*: si vas a
volver a editar la librería desde ese proyecto, repite el paso 1.
