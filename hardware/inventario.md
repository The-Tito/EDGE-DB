# Inventario del material · Raspberry A

Material entregado por el profesor para la Raspberry A (con disipador) y lo que aporta el alumno. Fotos
del 2026-11-21, preparadas sin metadatos (`hardware/README.md` §Fotos). Paso 1.0 del plan y T-03.

**Origen de cada dato:** (F) visto en la foto · (E) impreso en el empaque · (Fab) especificación del
fabricante, aún no verificada en la tarjeta: se confirma con `inventario.sh` en T-03 · (A) dicho por el
alumno.

## HW-01 · Raspberry Pi Zero 2 W (WH)

![Frente](fotos/pi-zero-2w-a-frente.jpg) ![Reverso](fotos/pi-zero-2w-a-reverso.jpg)

| Dato | Valor | Origen |
|---|---|---|
| Modelo | Raspberry Pi Zero 2 W, serigrafía «© Raspberry Pi 2024», FCC ID 2ABCB-RPIZ2 | F |
| Variante | «WH»: conector GPIO de 40 pines ya soldado | F |
| Procesador y memoria | RP3A0 (BCM2710A1): 4 núcleos Cortex-A53 (ARMv8.0, 64 bits) a 1 GHz y 512 MB de LPDDR2 en un solo encapsulado | Fab |
| Red | Wi-Fi 802.11 b/g/n de 2.4 GHz y Bluetooth 4.2 (no tiene 5 GHz ni Ethernet) | Fab |
| Puertos | microSD · mini-HDMI · micro-USB «USB» (datos, OTG) · micro-USB «PWR IN» (solo alimentación) · cámara CSI | F |
| Alimentación | 5 V por PWR IN; el fabricante recomienda una fuente de 5.1 V y 2.5 A | Fab |
| Puntos de prueba | Pads «5V» y «GND» en el reverso, junto a los conectores USB | F |
| Número de serie | Campo `placa.serie` de [`edge-a.json`](edge-a.json), para distinguir la tarjeta A de la B (S3) | `/proc/cpuinfo`, paso 2.3 |

**En el experimento:** es el dispositivo medido. El RP3A0 es la pieza que se calienta y que baja su
frecuencia si pasa de su límite térmico o si el voltaje cae (*throttling*); ambos se leen con
`vcgencmd get_throttled` en cada corrida (playbook §8 y §11). La arquitectura ARMv8.0 es la razón del
riesgo de S1: los binarios oficiales de MongoDB desde la 5.0 piden ARMv8.2-A.

## HW-02 · Disipador: carcasa metálica con almohadilla térmica y placa de cobre

![Carcasa](fotos/disipador-carcasa-a.jpg)

| Dato | Valor | Origen |
|---|---|---|
| Carcasa | Dos tapas de metal negro (fría al tacto; el profesor la entregó como disipador) y 4 tornillos | F, A |
| Contacto térmico | La tapa con el ícono de Wi-Fi tiene por dentro un bloque cuadrado que toca la almohadilla gris-azul del RP3A0 | F |
| Almohadilla térmica | Gris-azul, sobre el RP3A0 | F |
| Placa de cobre | Sobre el blindaje metálico contiguo al RP3A0 | F |
| Fijación | Tornillos: la carcasa se puede retirar e instalar en otra tarjeta | F |

**En el experimento:** define la condición térmica «con disipador» (playbook §4). La carcasa entera
saca el calor del chip y lo disipa al aire. Que se fije con tornillos favorece el diseño cruzado (S4,
A-12); falta saber si la almohadilla y la placa de cobre se pueden despegar y reutilizar sin dañarse.

## HW-03 · microSD ADATA de 32 GB con adaptador SD

![Empaque](fotos/microsd-a-empaque.jpg) ![Frente](fotos/microsd-a-frente.jpg) ![Reverso](fotos/microsd-a-reverso.jpg)

| Dato | Valor | Origen |
|---|---|---|
| Tipo y capacidad | microSDHC, 32 GB, con adaptador SD | E, F |
| Clases | UHS-I, U1, Class 10, V10 | E, F |
| Rendimiento declarado | Hasta 100 MB/s de lectura; **A1**: 1,500 IOPS de lectura y 500 de escritura aleatoria | E |
| Otros | Resistente al agua, golpes, estática y rayos X; temperatura de operación de −25 °C a 85 °C | E |
| Códigos del reverso | `AFCHBA8608`, `COB07B1RTMA0110`, «Made in Korea» (lote y fabricación) | F |
| Código de producto | `471321846192` (ticket de compra; EAN-13 con dígito verificador calculado: `4713218461926`) | E |
| Compra | 2026-11-08 | E |

**En el experimento:** guarda el sistema operativo, el motor y los datos, así que su velocidad entra en
cada medición de I/O. La clase **A1** es la que importa para una base de datos, porque mide operaciones
pequeñas y dispersas (IOPS), no solo velocidad secuencial. Lo declarado por el fabricante es un máximo:
lo real se mide en la Pi. Para la tarjeta B se necesita la misma: mismo código de producto (S6).

## HW-04 · Cable USB-A a micro-USB (negro, largo)

![Cables y lector](fotos/cables-y-lector.jpg)

| Dato | Valor | Origen |
|---|---|---|
| Conectores | USB-A macho a micro-USB macho | F |
| Especificaciones | Ninguna impresa; genérico, entregado con la Raspberry | A |
| ¿Lleva datos o solo carga? | **Lleva datos**: la Mac reconoció un celular conectado con este cable (2026-11-21) | A |

**En el experimento:** un cable no tiene voltaje propio; lleva la corriente de la fuente. Un cable largo y
delgado pierde voltaje en el camino, y si el voltaje en la Pi baja de ~4.63 V se activa la bandera de
bajo voltaje y el procesador se frena (Fab). Fuente y cable son variables controladas (§8, S6).

## HW-05 · Cable con interruptor (micro-USB macho a micro-USB hembra)

| Dato | Valor | Origen |
|---|---|---|
| Conectores | micro-USB macho a micro-USB hembra, con botón de encendido en línea | F, A |

**En el experimento:** va entre el cable de alimentación y la Pi para apagarla y encenderla sin
desconectar nada (útil si la tarjeta se congela por falta de memoria). Agrega longitud y contactos, es
decir, más caída de voltaje: si se usa, se usa siempre y se verifica con `vcgencmd get_throttled`.

## HW-06 · Lector de tarjetas (blanco)

| Dato | Valor | Origen |
|---|---|---|
| Ranuras | microSD («TF»), SD y un puerto USB-A | F |
| Conector a la computadora | USB-C: adaptador de USB-C a tres conexiones (USB-A, microSD y SD) | F, A |

**En el experimento:** graba el sistema operativo en la microSD desde la Mac (paso 1.0) y respalda la
tarjeta antes de regrabarla (paso 1.3). Su puerto USB-A es el que permite conectar el cable HW-04 a la
Mac, que solo tiene USB-C (HW-09).

## HW-07 · Adaptador mini-HDMI a HDMI y adaptador OTG

![Adaptadores](fotos/adaptadores-hdmi-otg.jpg)

| Pieza | Para qué | Origen |
|---|---|---|
| mini-HDMI macho a HDMI hembra | Conectar la Pi a un monitor o televisión normal | F |
| OTG (micro-USB macho a USB-A) | Conectar un teclado o una memoria al puerto «USB» de la Pi | F |

**En el experimento:** no se usan en las mediciones (todo es por SSH, sin monitor ni teclado). Sirven
de respaldo si la Pi no aparece en la red y hay que ver qué pasa en pantalla.

## HW-09 · MacBook Pro M4 (computadora externa, del alumno)

| Dato | Valor | Origen |
|---|---|---|
| Modelo | MacBook Pro con chip M4 y 24 GB de RAM | A |
| Puertos | Thunderbolt / USB-C, HDMI y ranura para tarjetas SD | Fab |
| Modelo exacto, macOS y número de serie | Pendiente: «Acerca de esta Mac» o `system_profiler SPHardwareDataType` (sin publicar el número de serie) | T-03 |

**En el experimento:** es la computadora externa del playbook §10: corre el generador de carga, el
runner, la telemetría externa y guarda los resultados (ADR-002). Si el alumno usa el plan de la etapa 2,
también **alimenta** a la Pi. La ranura SD integrada, con el adaptador SD de la microSD (HW-03), es una
segunda forma de grabar la tarjeta.

**Cómo se conecta con la Pi** (plan del alumno, a analizar en A-04): Mac (USB-C) → adaptador HW-06
(puerto USB-A) → cable HW-04 → micro-USB **«USB»** de la Pi (el del centro). La Pi tiene dos micro-USB:
«USB» lleva datos y alimentación; «PWR IN» (el de la orilla) solo alimentación. Cada adaptador y cable
del camino agrega caída de voltaje, por eso la combinación se verifica bajo carga.

## HW-08 · Multímetro (del alumno)

| Dato | Valor | Origen |
|---|---|---|
| Modelo | Pendiente | A |

**En el experimento:** sirve para **verificar el voltaje** que llega a la Pi, midiendo en los pads «5V» y
«GND» del reverso con la tarjeta trabajando. **No sirve para la pregunta M5 (energía):** el playbook §10
pide un medidor USB que registre la potencia a lo largo del tiempo (modelo, precisión, frecuencia de
muestreo) para integrarla; un multímetro da lecturas sueltas y, para medir corriente, habría que abrir el
circuito del cable.

## Lo que falta

| Falta | Por qué importa | Relacionado |
|---|---|---|
| **Fuente de alimentación** | El alumno planea alimentar la Pi desde la Mac por el micro-USB «USB» y usar el mismo cable como conexión de red (Ethernet por USB). Se analiza en la etapa 2 junto con la conexión; se verifica con `vcgencmd get_throttled` bajo carga | A-04, S6 |
| **Medidor USB de energía** | El alumno no puede conseguirlo por ahora: M5 queda excluida (DV-02). Si lo consigue, se retoma | S5, M5, DV-02 |
| Raspberry B, su microSD, carcasa y cables | Diseño cruzado y comparación térmica | S3, S4, S6, A-12 |
