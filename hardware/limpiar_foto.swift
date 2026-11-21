// Prepara una foto del material para subirla al repositorio (hardware/README.md §Fotos):
// aplica la orientación, recorta (opcional), reduce el tamaño y escribe un JPEG nuevo
// SIN metadatos (EXIF, GPS, modelo del celular). sips no sirve: conserva el EXIF.
//
// Uso: swift hardware/limpiar_foto.swift <entrada> <salida.jpg> [x y ancho alto]
//   x y ancho alto: recorte en fracciones (0 a 1) de la imagen ya orientada.
// Ejemplo: swift hardware/limpiar_foto.swift entrada/IMG_1.JPG fotos/pi.jpg 0.25 0.3 0.5 0.35

import Foundation
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count == 3 || args.count == 7 else {
    print("uso: swift limpiar_foto.swift <entrada> <salida.jpg> [x y ancho alto]")
    exit(2)
}
let entrada = URL(fileURLWithPath: args[1])
let salida = URL(fileURLWithPath: args[2])
let ladoMaximo = 1600  // píxeles del lado mayor antes del recorte
let calidad = 0.72     // compresión JPEG (0 a 1); deja las fotos por debajo de 500 KB

guard let fuente = CGImageSourceCreateWithURL(entrada as CFURL, nil) else {
    print("no se pudo abrir \(entrada.path)")
    exit(1)
}
// La miniatura con transformación aplica la orientación del EXIF a los píxeles,
// así la foto se ve derecha aunque se descarten los metadatos.
let opciones: [CFString: Any] = [
    kCGImageSourceCreateThumbnailFromImageAlways: true,
    kCGImageSourceCreateThumbnailWithTransform: true,
    kCGImageSourceThumbnailMaxPixelSize: ladoMaximo,
]
guard var imagen = CGImageSourceCreateThumbnailAtIndex(fuente, 0, opciones as CFDictionary) else {
    print("no se pudo leer la imagen")
    exit(1)
}
if args.count == 7 {
    let f = args[3...6].map { Double($0)! }
    let ancho = Double(imagen.width)
    let alto = Double(imagen.height)
    let rect = CGRect(x: f[0] * ancho, y: f[1] * alto, width: f[2] * ancho, height: f[3] * alto)
    guard let recorte = imagen.cropping(to: rect.integral) else {
        print("recorte fuera de la imagen")
        exit(1)
    }
    imagen = recorte
}
guard let destino = CGImageDestinationCreateWithURL(salida as CFURL, UTType.jpeg.identifier as CFString, 1, nil) else {
    print("no se pudo crear \(salida.path)")
    exit(1)
}
// Solo se pasa la calidad: ningún diccionario de metadatos de la foto original.
CGImageDestinationAddImage(destino, imagen, [kCGImageDestinationLossyCompressionQuality: calidad] as CFDictionary)
guard CGImageDestinationFinalize(destino) else {
    print("no se pudo escribir la imagen")
    exit(1)
}
print("\(salida.lastPathComponent): \(imagen.width)x\(imagen.height)")
