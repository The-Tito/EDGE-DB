var visitas = db.visitas;
var q1 = [
    {$unwind: "$medicamentos"},
    {$match: {"medicamentos.duracion_dias": {$gte: 60}}},
    {$group: {
        _id: {anio: {$year: "$fecha"}, farmaco: "$medicamentos.farmaco"},
        total: {$sum: {$multiply: ["$medicamentos.dosis_mg", "$medicamentos.tomas_por_dia"]}},
        cantidad: {$sum: 1}
    }},
    {$sort: {"_id.anio": 1, "_id.farmaco": 1}}
];
var q2 = [
    {$match: {estado: "cerrada", fecha: {$gte: ISODate("2026-01-01"), $lt: ISODate("2027-01-01")}}},
    {$sort: {"resumen.imc": -1, _id: 1}},
    {$limit: 1000},
    {$project: {imc: "$resumen.imc"}}
];
if (fase === "datos") {
    function med(farmaco, duracion, dosis, tomas) {
        return {farmaco: farmaco, duracion_dias: duracion, dosis_mg: dosis, tomas_por_dia: tomas};
    }
    var docs = [
        {_id: 1, fecha: ISODate("2026-01-01"), estado: "cerrada", resumen: {imc: 31},
            medicamentos: [med("A", 60, 10, 2), med("B", 59, 80, 2)]},
        {_id: 2, fecha: ISODate("2026-06-01"), estado: "cerrada", resumen: {imc: 36},
            medicamentos: [med("A", 90, 5, 3), med("B", 61, 50, 1)]},
        {_id: 3, fecha: ISODate("2026-08-01"), estado: "cerrada", resumen: {imc: 36}, medicamentos: []},
        {_id: 4, fecha: ISODate("2026-09-01"), estado: "abierta", resumen: {imc: 90}, medicamentos: []},
        {_id: 5, fecha: ISODate("2025-12-31"), estado: "cerrada", resumen: {imc: 92},
            medicamentos: [med("A", 75, 25, 2)]},
        {_id: 6, fecha: ISODate("2027-01-01"), estado: "cerrada", resumen: {imc: 95}, medicamentos: []}
    ];
    assert.commandWorked(db.runCommand({insert: "visitas", documents: docs}));
    assert.eq(6, visitas.countDocuments({}));
    printjson(visitas.getIndexes());
} else {
    assert(fase === "q1" || fase === "q2");
    var pipeline = fase === "q1" ? q1 : q2;
    var esperado = fase === "q1" ? [
        {_id: {anio: 2025, farmaco: "A"}, total: 50, cantidad: 1},
        {_id: {anio: 2026, farmaco: "A"}, total: 35, cantidad: 2},
        {_id: {anio: 2026, farmaco: "B"}, total: 50, cantidad: 1}
    ] : [{_id: 2, imc: 36}, {_id: 3, imc: 36}, {_id: 1, imc: 31}];
    for (var intento = 0; intento < 72; intento++) {
        var salida = visitas.aggregate(pipeline, {allowDiskUse: false}).toArray();
        assert.eq(esperado.length, salida.length);
        salida.forEach(function (fila, i) { assert.docEq(esperado[i], fila); });
        sleep(250);
    }
    print(fase + ": 72 ejecuciones con salida esperada");
    printjson(salida);
}
