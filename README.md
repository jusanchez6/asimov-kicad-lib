# asimov-kicad-lib

Librería KiCad única de ASIMOV: símbolos, footprints y modelos 3D para todos los
proyectos de hardware. Se usa como **submódulo de git** dentro de cada proyecto.

```
asimov-kicad-lib/
├── symbols/asimov.kicad_sym          símbolos (nickname "asimov")
├── footprints/asimov.pretty/         footprints propios (nickname "asimov")
└── 3dmodels/asimov.3dshapes/         modelos STEP/WRL referenciados por los footprints
```

---

## Estándar

### 1. Un símbolo = una parte comprable

Cada símbolo identifica **una** parte concreta: el footprint, el MPN, el fabricante y el
código LCSC vienen fijos desde la librería. En el esquemático no se edita ninguno de
esos campos; si se necesita otra parte, se usa (o se crea) otro símbolo.

Así, dos proyectos que usan `R_10K_0805` compran exactamente lo mismo, y cambiar una
parte por precio o stock es cambiar de símbolo, no editar campos a mano.

### 2. Nombres

```
<tipo>_<valor>[_<tensión>_<dieléctrico>]_<encapsulado>
```

| Ejemplo | Qué es |
|---|---|
| `R_10K_0805` | Resistencia 10 kΩ ±1 % 0805 |
| `C_100nF_50V_X7R_0805` | Cerámico 100 nF 50 V X7R 0805 |
| `C_10uF_16V_X7R_0805` / `C_10uF_25V_X5R_0805` | Misma capacidad, dos tensiones (ver §4) |
| `LED_RED_0805` | LED rojo 0805 |
| `FB_600R_0805` | Ferrita 600 Ω @ 100 MHz 0805 |
| `C_100uF_16V_X5R_1210` | Excepción de encapsulado: el valor no existe en 0805 |

Los circuitos integrados, conectores y semiconductores discretos se nombran por su
número de parte (`AOD4184A`, `SY8205FCC`, `B4B-XH-A_LF__SN_`).

### 3. Encapsulado y criterio de compra

- **Pasivos en 0805** salvo que el valor no exista en 0805 (capacidades ≥47 µF,
  shunts de potencia). La excepción queda en el nombre.
- **Excepción por stock del taller:** las partes que ya se compraron en otro
  encapsulado (0402, 0603) entran a la librería con su código LCSC real, para poder
  usar el inventario sin comprar de nuevo (p. ej. `R_10K_0402`, `C_100nF_50V_X7R_0603`).
  Para diseños nuevos que se vayan a mandar a ensamblar, sigue mandando la regla del 0805.
- **Primero, una parte Basic o Preferred de JLCPCB** con el mismo valor y encapsulado, igual o
  mayor tensión y dieléctrico igual o mejor. JLCPCB cobra ~3 USD por cada parte *Extended*
  distinta en el PCBA, y las Basic y Preferred no tienen ese cargo. Catálogo de referencia:
  [CDFER/JLCPCB-Kicad-Library](https://github.com/CDFER/JLCPCB-Kicad-Library).
- **Si no hay Basic ni Preferred, la parte más barata por precio unitario en LCSC** (precio a
  100 unidades), con stock en LCSC ≥20 000 unidades en el momento de elegirla.
- Resistencias ±1 %, cerámicos X5R/X7R (C0G en capacidades de pF).

### 4. Tensión de los cerámicos

Cuando la variante barata no aguanta un riel de 12 V, hay dos símbolos por valor:

- **≥25 V**: cualquier capacitor conectado a un riel de 12 V (entrada, antes del buck).
- **≥10 V**: rieles de 5 V y 3V3.

Si la parte más barata ya es de ≥25 V, hay un solo símbolo.

### 5. Campos obligatorios

`Value`, `Footprint`, `Datasheet`, `Description`, `MPN`, `Manufacturer`, `LCSC Part`.

Campos del PCBA y del taller (en las partes que pasaron a una Basic o Preferred):

| Campo | Qué guarda |
|---|---|
| `LCSC Part`, `MPN`, `Manufacturer`, `Datasheet` | La parte que monta JLCPCB |
| `JLCPCB` | `Basic` o `Preferred`. Sin el campo, la parte es *Extended* |
| `LCSC Taller`, `MPN Taller` | La parte que ya se compró para el taller. Mismo valor, encapsulado y huella: se suelda a mano sin cambiar nada |

### 6. Partes en placas fabricadas

Un símbolo que ya se usó en una placa fabricada **no se modifica**: si cambia el
footprint o la parte, se crea un símbolo nuevo. Excepción: pasar a una Basic o Preferred
intercambiable (mismo valor, encapsulado y huella). La parte anterior queda en `LCSC Taller`. El historial de git de esta librería
tiene que poder reconstruir cualquier BOM pasada.

---

## Uso en un proyecto

Se añade como submódulo **en la carpeta del proyecto KiCad** (la que contiene el
`.kicad_pro`), siempre con el nombre `lib`:

```bash
git submodule add <url-de-este-repo> <carpeta-kicad>/lib
```

`sym-lib-table` del proyecto:

```
(sym_lib_table
  (version 7)
  (lib (name "asimov")(type "KiCad")(uri "${KIPRJMOD}/lib/symbols/asimov.kicad_sym")(options "")(descr "Libreria ASIMOV"))
)
```

`fp-lib-table` del proyecto:

```
(fp_lib_table
  (version 7)
  (lib (name "asimov")(type "KiCad")(uri "${KIPRJMOD}/lib/footprints/asimov.pretty")(options "")(descr "Libreria ASIMOV"))
)
```

Los footprints referencian sus modelos 3D como
`${KIPRJMOD}/lib/3dmodels/asimov.3dshapes/<modelo>.step`, por eso el submódulo tiene
que llamarse `lib` y vivir junto al `.kicad_pro`.

Clonar un proyecto con su librería:

```bash
git clone --recursive <url-del-proyecto>
# o, si ya estaba clonado:
git submodule update --init
```

### Actualizar la librería en un proyecto

Cada proyecto queda fijado a un commit concreto de la librería: un cambio aquí no le
llega a nadie hasta que el proyecto lo pide.

```bash
git submodule update --remote <carpeta-kicad>/lib
git add <carpeta-kicad>/lib
git commit -m "build[pcb]: actualiza asimov-kicad-lib"
```

Después, en el esquemático: *Tools → Update Symbols from Library*, y en el PCB:
*Tools → Update PCB from Schematic*.

### Arte de placa

Logos y gráficos propios de un producto (no de ASIMOV) se quedan en una librería local
del proyecto, no aquí.

---

## Contribuir

Agregar o editar partes tiene reglas propias (sobre todo: no cambiar símbolos ni
footprints que ya están en placas fabricadas). Ver [CONTRIBUTING.md](CONTRIBUTING.md).
