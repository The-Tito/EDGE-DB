#!/usr/bin/env bash
# Uso: sudo bash muestreador.sh muestras salida.csv|- [postgres|mongod [costo]]
set -eu
[[ $# -ge 2 && $# -le 4 && $1 =~ ^[1-9][0-9]*$ ]] || exit 2
case ${3:-} in ''|postgres|mongod) ;; *) exit 2 ;; esac
[[ -z ${4:-} || $4 == costo ]] || exit 2
if [[ $2 != - ]]; then
    [[ $(stat -f -c %T -- "$(dirname -- "$2")") == tmpfs ]] || { echo 'La salida requiere tmpfs' >&2; exit 2; }
    set -C
    exec > "$2"
fi
exec perl - "$1" "${3:-}" "${4:-}" <<'PERL'
use strict;
use warnings;
use POSIX qw(sysconf _SC_CLK_TCK);
my ($count, $engine, $cost) = @ARGV;
my $ticks_hz = sysconf(_SC_CLK_TCK);
$| = 1;
sub lines {
    open my $fh, '<', $_[0] or die "$_[0]: $!";
    return <$fh>;
}
sub uptime { return (split / /, scalar lines('/proc/uptime'))[0]; }
sub cpu {
    my %values;
    for (lines('/proc/stat')) {
        next unless /^(cpu\d*)\s+(.*)/;
        my ($id, @ticks) = ($1, split /\s+/, $2);
        my $total = 0;
        $total += $_ for @ticks[0..7];
        $values{$id} = [$total, $ticks[3] + $ticks[4]];
    }
    return %values;
}
sub engine_rss {
    return '' unless $engine;
    my ($found, $rss) = (0, 0);
    for my $path (glob '/proc/[0-9]*/status') {
        open my $fh, '<', $path or next;
        next unless (<$fh> // '') =~ /^Name:\s+\Q$engine\E\s*$/;
        while (<$fh>) {
            if (/^VmRSS:\s+(\d+)/) { $rss += $1; $found++; last; }
        }
    }
    return $found ? $rss : '';
}
sub firmware {
    my ($op, $pattern, @args) = @_;
    open my $fh, '-|', 'vcgencmd', $op, @args or die "$op: $!";
    my $line = <$fh> // '';
    close $fh or die "$op fallo";
    $line =~ $pattern or die "$op: $line";
    return $1;
}
my %before = cpu();
my @ids = sort keys %before;
print join(',', 'epoch_s', 'uptime_s', (map { "$_\_pct" } @ids),
    qw(mem_available_kib engine_rss_kib mmc_read_sectors mmc_written_sectors temp_mC arm_Hz throttled oom_kill), ($cost ? qw(sampler_cpu_s sampler_rss_kib) : ())), "\n";
my $deadline = uptime();
for (1..$count) {
    $deadline += 1;
    my $wait = $deadline - uptime();
    select undef, undef, undef, $wait if $wait > 0;
    my @row = (time(), uptime());
    my %after = cpu();
    for my $id (@ids) {
        my $total = $after{$id}[0] - $before{$id}[0];
        my $idle = $after{$id}[1] - $before{$id}[1];
        push @row, $total ? sprintf('%.3f', 100 * ($total - $idle) / $total) : '';
    }
    %before = %after;
    my ($mem) = map { /^MemAvailable:\s+(\d+)/ } lines('/proc/meminfo');
    my ($disk) = grep { /\smmcblk0\s/ } lines('/proc/diskstats');
    defined $disk or die 'mmcblk0 ausente';
    my @disk = split ' ', $disk;
    my $temp = scalar lines('/sys/class/thermal/thermal_zone0/temp');
    chomp $temp;
    my ($oom) = map { /^oom_kill\s+(\d+)/ } lines('/proc/vmstat');
    defined $mem && defined $oom or die 'faltan contadores del kernel';
    push @row, $mem, engine_rss(), @disk[5,9], $temp,
        firmware('measure_clock', qr/=(\d+)/, 'arm'),
        firmware('get_throttled', qr/=(0x[0-9a-f]+)/i), $oom;
    if ($cost) {
        my $stat = scalar lines('/proc/self/stat');
        $stat =~ s/^.*\) //;
        my @ticks = split / /, $stat;
        my ($rss) = map { /^VmRSS:\s+(\d+)/ } lines('/proc/self/status');
        push @row, ($ticks[11] + $ticks[12] + $ticks[13] + $ticks[14]) / $ticks_hz, $rss;
    }
    print join(',', @row), "\n" or die $!;
}
PERL
