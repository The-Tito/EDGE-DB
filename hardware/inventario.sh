#!/usr/bin/env bash
# Recoge el inventario en la Raspberry Pi, sin instalar paquetes ni escribir archivos.
set -euo pipefail

formato=--json
if (( $# == 1 )); then
    formato=$1
elif (( $# > 1 )); then
    formato=invalido
fi
case $formato in
    --json | --texto) ;;
    --ayuda)
        printf 'Uso: %s [--json | --texto]\n' "$0"
        exit 0
        ;;
    *)
        printf 'Uso: %s [--json | --texto]\n' "$0" >&2
        exit 2
        ;;
esac

export LC_ALL=C
export PATH="/usr/sbin:/usr/bin:/sbin:/bin:$PATH"

# DietPi incluye Perl base, sin el módulo JSON de Perl ni Python.
exec perl - "$formato" <<'EDGE_INVENTARIO'
use strict;
use warnings;

binmode STDOUT, ':utf8';

sub limpiar {
    my ($texto) = @_;
    return undef unless defined $texto;
    $texto =~ s/\0+\z//;
    $texto =~ s/[ \t]+$//mg;
    $texto =~ s/\A\s+|\s+\z//g;
    return undef unless length $texto;
    utf8::decode($texto);
    return $texto;
}

sub leer {
    my ($ruta) = @_;
    open my $archivo, '<', $ruta or return undef;
    local $/;
    return limpiar(<$archivo>);
}

sub comando {
    open my $salida, '-|', @_ or return undef;
    local $/;
    my $resultado = <$salida>;
    close $salida or return undef;
    return limpiar($resultado);
}

sub campo {
    my ($texto, $patron) = @_;
    return ($texto // '') =~ $patron ? $1 : undef;
}

sub numero {
    my ($valor) = @_;
    return undef unless defined $valor && $valor =~ /\A-?\d+(?:\.\d+)?\z/;
    # La referencia distingue números de identificadores que se conservan como texto.
    my $cantidad = 0 + $valor;
    return \$cantidad;
}

sub cadena_json {
    my ($texto) = @_;
    $texto =~ s/(["\\\x00-\x1f])/sprintf('\\u%04x', ord $1)/ge;
    return qq{"$texto"};
}

sub json {
    my ($valor, $nivel) = @_;
    return 'null' unless defined $valor;
    return $$valor if ref $valor eq 'SCALAR';
    return cadena_json($valor) unless ref $valor;

    my $siguiente = $nivel + 2;
    my ($inicio, $fin, @elementos);
    if (ref $valor eq 'HASH') {
        ($inicio, $fin) = ('{', '}');
        @elementos = map { cadena_json($_) . ': ' . json($valor->{$_}, $siguiente) } sort keys %$valor;
    } else {
        ($inicio, $fin) = ('[', ']');
        @elementos = map { json($_, $siguiente) } @$valor;
    }
    return $inicio . $fin unless @elementos;
    return $inicio . "\n" . join(",\n", map { (' ' x $siguiente) . $_ } @elementos)
        . "\n" . (' ' x $nivel) . $fin;
}

sub texto {
    my ($valor, $nivel) = @_;
    my $sangria = ' ' x $nivel;
    for my $nombre (sort keys %$valor) {
        my $dato = $valor->{$nombre};
        if (ref $dato eq 'HASH') {
            print "$sangria$nombre\n";
            texto($dato, $nivel + 2);
        } elsif (ref $dato eq 'ARRAY') {
            print "$sangria$nombre", @$dato ? "\n" : " = (ninguno)\n";
            for my $elemento (@$dato) {
                if (ref $elemento eq 'HASH') {
                    print "$sangria  -\n";
                    texto($elemento, $nivel + 4);
                } else {
                    print "$sangria  - $elemento\n";
                }
            }
        } else {
            my $linea = ref $dato eq 'SCALAR' ? $$dato : ($dato // 'no disponible');
            $linea =~ s/\n/\n$sangria  /g;
            print "$sangria$nombre = $linea\n";
        }
    }
}

my $os = leer('/etc/os-release');
my $nombre_so = campo($os, qr/^PRETTY_NAME=(.+)$/m);
if (defined $nombre_so) {
    $nombre_so =~ s/\A(['"])(.*)\1\z/$2/;
}
my $dietpi = leer('/boot/dietpi/.version');
my @version_dietpi = map { campo($dietpi, qr/^G_DIETPI_VERSION_$_=(\d+)$/m) } qw(CORE SUB RC);
my $version_so = (grep { !defined $_ } @version_dietpi) ? undef : join('.', @version_dietpi);

my $cpuinfo = leer('/proc/cpuinfo');
my $cpu = comando('lscpu');
my $memoria = leer('/proc/meminfo');
my $sd = '/sys/block/mmcblk0/device';
my @swap;
for my $fila (split /\n/, leer('/proc/swaps') // '') {
    next if $fila =~ /^Filename\s/;
    my ($ruta, $tipo, $total, $usado, $prioridad) = split ' ', $fila;
    next unless defined $prioridad;
    push @swap, {
        ruta => $ruta, tipo => $tipo, total_kib => numero($total),
        usado_kib => numero($usado), prioridad => numero($prioridad),
    };
}

my @interfaces = map { m{/([^/]+)/wireless\z} } sort glob('/sys/class/net/*/wireless');
my $wifi = $interfaces[0];
my @ipv4 = defined $wifi
    ? (comando('ip', '-4', '-o', 'addr', 'show', 'dev', $wifi) // '') =~ /\binet\s+(\S+)/g
    : ();
my $senal = defined $wifi ? comando('iw', 'dev', $wifi, 'link') : undef;

my $inventario = {
    fecha_utc => comando('date', '-u', '+%Y-%m-%dT%H:%M:%SZ'),
    equipo => comando('hostname'),
    sistema => {
        distribucion => $nombre_so,
        dietpi => $version_so,
        kernel => comando('uname', '-r'),
        arquitectura => comando('uname', '-m'),
    },
    placa => {
        modelo => leer('/proc/device-tree/model'),
        revision => campo($cpuinfo, qr/^Revision\s*:\s*(\S+)/m),
        serie => campo($cpuinfo, qr/^Serial\s*:\s*(\S+)/m),
        cpu => campo($cpu, qr/^Model name:\s*([^\n]+)$/m),
        cpus_logicas => numero(campo($cpu, qr/^CPU\(s\):\s*(\d+)$/m)),
    },
    memoria => {
        total_kib => numero(campo($memoria, qr/^MemTotal:\s*(\d+)/m)),
        disponible_kib => numero(campo($memoria, qr/^MemAvailable:\s*(\d+)/m)),
        swap_total_kib => numero(campo($memoria, qr/^SwapTotal:\s*(\d+)/m)),
        swap_libre_kib => numero(campo($memoria, qr/^SwapFree:\s*(\d+)/m)),
        swap_activo => \@swap,
        zram => [map { m{/([^/]+)\z} } sort glob('/sys/block/zram*')],
    },
    microsd => {
        bytes_detectados => numero(comando('lsblk', '-bnd', '-o', 'SIZE', '/dev/mmcblk0')),
        nombre_cid => leer("$sd/name"),
        fabricante_cid => leer("$sd/manfid"),
        oem_cid => leer("$sd/oemid"),
        serie_cid => leer("$sd/serial"),
    },
    firmware => {
        version => comando('vcgencmd', 'version'),
        arm_mib => numero(campo(comando('vcgencmd', 'get_mem', 'arm'), qr/^arm=(\d+)M$/)),
        gpu_mib => numero(campo(comando('vcgencmd', 'get_mem', 'gpu'), qr/^gpu=(\d+)M$/)),
        temperatura_soc_c => numero(campo(comando('vcgencmd', 'measure_temp'), qr/^temp=(\d+(?:\.\d+)?)'C$/)),
        frecuencia_arm_hz => numero(campo(comando('vcgencmd', 'measure_clock', 'arm'), qr/=(\d+)$/)),
        tension_nucleo_v => numero(campo(comando('vcgencmd', 'measure_volts', 'core'), qr/^volt=(\d+(?:\.\d+)?)V$/)),
        throttled => campo(comando('vcgencmd', 'get_throttled'), qr/^throttled=(0x[0-9a-f]+)$/i),
    },
    wifi => {
        interfaz => $wifi,
        ipv4_cidr => \@ipv4,
        rssi_dbm => numero(campo($senal, qr/^\s*signal:\s*(-?\d+(?:\.\d+)?)\s*dBm/m)),
    },
};

if ($ARGV[0] eq '--texto') {
    texto($inventario, 0);
} else {
    print json($inventario, 0), "\n";
}
EDGE_INVENTARIO
