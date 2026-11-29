#!/usr/bin/env perl
# Conserva bloques residentes y confirma cada escalón por la salida de SSH.
use strict;
use warnings;

use POSIX qw(WIFSIGNALED WTERMSIG WEXITSTATUS);

use constant MIB => 1024 * 1024;
use constant PASO => 4;
use constant TOPE => 480;

sub disponible_kib {
    open my $mem, '<', '/proc/meminfo' or die "meminfo: $!";
    while (my $linea = <$mem>) {
        return $1 if $linea =~ /^MemAvailable:\s+(\d+)/;
    }
    die "Falta MemAvailable";
}

$| = 1;
printf "inicio disponible_kib=%d\n", disponible_kib();
die "Reposo insuficiente para iniciar" if disponible_kib() < 340 * 1024;
my $hijo = fork();
die "fork: $!" unless defined $hijo;
if ($hijo == 0) {
    open my $ajuste, '>', '/proc/self/oom_score_adj' or die "oom_score_adj: $!";
    print {$ajuste} "1000\n" or die "oom_score_adj: $!";
    close $ajuste or die "oom_score_adj: $!";
    open my $score, '<', '/proc/self/oom_score_adj' or die "leer oom_score_adj: $!";
    die "El ajuste OOM no se aplicó" unless <$score> =~ /^1000\s*$/;
    print "carga pid=$$ oom_score_adj=1000\n";
    open my $cero, '<:raw', '/dev/zero' or die "dev/zero: $!";
    my @residentes;
    for (my $mib = PASO; $mib <= TOPE; $mib += PASO) {
        printf "solicitud mib=%d disponible_kib=%d\n", $mib, disponible_kib();
        my $bloque = '';
        my $leidos = sysread($cero, $bloque, PASO * MIB);
        die "Lectura incompleta: $!" unless defined($leidos) && $leidos == PASO * MIB;
        push @residentes, \$bloque;
        printf "completo mib=%d disponible_kib=%d\n", $mib, disponible_kib();
        select undef, undef, undef, 0.18;
    }
    exit 0;
}

local $SIG{TERM} = sub { kill 'KILL', $hijo; };
waitpid($hijo, 0) == $hijo or die "waitpid: $!";
my $estado = $?;
if (WIFSIGNALED($estado)) {
    printf "salida pid=%d senal=%d disponible_kib=%d\n", $hijo, WTERMSIG($estado), disponible_kib();
    exit(128 + WTERMSIG($estado));
}
printf "salida pid=%d codigo=%d disponible_kib=%d\n", $hijo, WEXITSTATUS($estado), disponible_kib();
exit WEXITSTATUS($estado);
