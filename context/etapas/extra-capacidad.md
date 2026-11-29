# Extra · Capacidad operativa de Raspberry A

Protocolo propuesto para revisión antes de medir. La matriz principal de 80 corridas
ya está cerrada. El extra tendrá configuración, recibos, intentos y tablas propios.
[Resultados de referencia](../../results/processed/edge-a-20261127-v2.json) ·
[Configuración de referencia](../../runner/final.yaml)

## Preguntas y resultados esperados

Para MongoDB 7.0.40 y PostgreSQL 17.12, obtener por separado para Q1 y Q2:

- El mayor volumen cargado, indexado y verificado, y el mayor volumen consultado
  de forma repetible con un cliente. Conservar ambos límites si difieren.
- La concurrencia a la que crece la latencia sin una ganancia apreciable de
  throughput y la mayor concurrencia que completa el protocolo con 50 000 visitas.
- El intervalo entre el último nivel confirmado y el primer nivel con fallo
  reproducible, junto con la causa observada. Si se alcanza el techo de la
  exploración, publicar una cota inferior, por ejemplo «al menos 400 000 visitas
  durante la ventana ensayada».

Con cinco clientes, las medianas del uso medio de CPU en 50 000 visitas ya
alcanzaron aproximadamente 96–100 % según motor y consulta. El margen de memoria
observado justifica explorar volumen. La CPU ocupada justifica explorar si añadir
clientes mejora el rendimiento o solo aumenta las esperas.

## Diseño y orden de ejecución

| Bloque | Factor fijo | Escalones propuestos por motor y consulta | Refinamiento |
|---|---|---|---|
| Volumen | 1 cliente | Reproducir 50 000 como control. Probar 100 000, 200 000 y 400 000 visitas en orden. | Si dos escalones delimitan un fallo reproducible, probar el punto medio hasta un intervalo de 25 000 visitas o menos. |
| Concurrencia | 50 000 visitas | Reproducir 5 clientes. Explorar 6, 8, 12 y 16 solo donde la configuración admita sesiones de carga. | Entre el último nivel estable y el primero problemático, probar enteros intermedios hasta quedar a un cliente de resolución. |

Ejecutar ambos bloques con un motor instalado a la vez. Verificar la limpieza
antes de instalar el segundo. Si Q1 alcanza su límite, Q2 puede continuar bajo
su propio criterio. Mantener versiones, índices, consultas, alimentación USB,
disipador, swap desactivado y cliente en la Mac. Registrar ambiente cuando haya
instrumento y conservar hora y arranque. Repetir el control de 50 000 al cerrar
cada bloque para detectar deriva. El alcance se refiere a esta Pi y a estas
consultas en lazo cerrado, con un cliente esperando cada respuesta antes de
enviar la siguiente.

**Conexiones de PostgreSQL.** El montaje fija ocho conexiones totales. Consultar
las plazas reservadas, sesiones activas y privilegios de la cuenta de carga. Un
rechazo por falta de plazas establece un límite de configuración. Si interesa
explorar más clientes, proponer un segundo perfil con un máximo explícito,
reiniciar el motor y repetir el control de cinco clientes bajo ese perfil.
Comparar motores solo en las condiciones comunes identificadas en la tabla.
[Parámetros de PostgreSQL](../../provision/postgres/factibilidad.conf)

## Cómo decidir si subir, confirmar o detener

1. Ejecutar una repetición exploratoria por nivel con el calentamiento de 12 s,
   medición de 300 s en Q1 y 30 s en Q2, enfriamiento mínimo de 5 s y tres
   lecturas consecutivas del SoC a 46 °C o menos antes de comenzar. Conservar
   el plazo de espera térmica de 90 s. Validar la respuesta contra la referencia
   independiente del tamaño y registrar el número de respuestas por cliente.
2. Un nivel pasa la exploración si completa la ventana, todos los clientes
   responden correctamente, hay telemetría usable y se cumplen los controles de
   parada. Medir P95/P99 y throughput. Señalar P99 de soporte limitado con
   menos de 100 respuestas. El protocolo inicial mantiene los timeouts actuales
   de 5 s. PostgreSQL los aplica en el servidor y PyMongo en el cliente.
   Registrar además latencia extremo a extremo para ambos. Un timeout acota el
   protocolo ensayado. Un ensayo posterior con un plazo mayor requiere perfil
   identificado y nuevo control.
3. Como criterio exploratorio de rendimientos decrecientes, marcar un escalón
   cuando la ganancia de throughput sea inferior al 10 % respecto al anterior
   y P95 suba al menos un 20 %. Son umbrales analíticos propuestos. Confirmar
   los dos niveles con cinco repeticiones válidas por nivel, comparar medianas
   e IQR y señalar incertidumbre si la variabilidad impide distinguirlos.
   Una celda puede seguir siendo estable después de este punto.
4. Confirmar el nivel candidato a máximo con cinco repeticiones. Contar la
   exploratoria si se obtuvo con idéntica configuración. En un fallo ordinario
   de timeout o admisión, revisar causa y repetir una vez en condiciones
   comparables. Si el resultado es mixto, publicar éxitos e intentos totales
   y clasificarlo como inestable. Conservar cada intento y su causa.
5. Detener de inmediato la escalada ante OOM, reinicio, respuesta incorrecta,
   pérdida de telemetría, error de almacenamiento, bajo voltaje, limitación
   del firmware o temperatura del SoC de 70 °C. Revisar el estado antes de
   reanudar desde un nivel inferior. Evitar reproducir un evento inseguro.
   Antes de cargar un nivel, usar espacio real de datos, índices y temporales
   del nivel previo para estimar el requerido, y reservar espacio para el SO
   y la recuperación. Si falta espacio, registrar el límite antes de escribir.

## Preparación y evidencia

- Extender el generador en una configuración del extra. Definir de antemano
  los cortes posibles de refinamiento. Conservar los prefijos e identificadores
  del esquema original, la semilla y el orden de inserción. Verificar el hash
  original de 50 000 y producir para cada tamaño un manifiesto con bytes,
  documentos, ítems y huellas canónicas de Q1/Q2 calculadas en la Mac.
  [Generador actual](../../dataset/generador.py)
- Adaptar la validación del runner para aceptar los niveles del extra, incluidos
  los intermedios. Usar un directorio de campaña distinto y comprobar que su
  reanudación conserva fallos, parciales y revisiones. Reservar las 35 columnas
  del playbook para el CSV. Guardar en archivos auxiliares configuración,
  duración de carga, índices, espacio temporal, número de clientes admitidos
  y contadores de esperas.
- Registrar CPU, memoria disponible, RSS, I/O, temperatura y frecuencia con la
  misma cadencia del protocolo. Si el kernel expone PSI, tomar diferencias de
  los contadores acumulados de espera de CPU, memoria e I/O durante cada ventana.
  Verificar el costo del muestreador ampliado en el control. Contrastar las
  escrituras de la microSD con estadísticas temporales del motor y sus planes,
  obtenidos fuera de las ventanas medidas. [PSI de Linux](https://docs.kernel.org/accounting/psi.html)
- Presupuestar por etapas. Un escalón de volumen con Q1 y Q2 en ambos motores
  requiere 11 min de medición exploratoria, más carga, controles y enfriamiento.
  Confirmar ese escalón con cuatro repeticiones adicionales por consulta y motor
  suma 44 min de medición. El total depende de los niveles alcanzados. Revisar
  tiempo y escrituras acumuladas de la microSD después de cada escalón.

## Entregable del anexo

Una tabla por motor y consulta con el nivel de control, último nivel confirmado,
primer nivel problemático, éxitos sobre intentos, recurso observado y motivo de
parada. Dos curvas por consulta mostrarán throughput y P95 frente a visitas
y frente a clientes. Se acompañarán con memoria disponible, presión de recursos
y escrituras en los niveles que delimitan la capacidad. Indicar la duración de
las ventanas y distinguir degradación de rendimiento, límite configurado e
incidencia física. Publicar los datos y la configuración del extra junto al anexo.

**Primer hito físico propuesto:** después de validar generador, referencias y
runner, reproducir el control de 50 000 y explorar 100 000 visitas con un
cliente, Q1 y Q2, en los dos motores antes de decidir la escalada siguiente.
