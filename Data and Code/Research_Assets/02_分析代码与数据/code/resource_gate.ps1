$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class MemoryGateStage2 {
[StructLayout(LayoutKind.Sequential)] public class Status { public uint length=64; public uint load; public ulong total,available,pageTotal,pageAvailable,virtualTotal,virtualAvailable,extended; }
[DllImport("kernel32.dll",SetLastError=true)] public static extern bool GlobalMemoryStatusEx([In,Out] Status status);
}
'@
$m=New-Object MemoryGateStage2+Status
if(-not [MemoryGateStage2]::GlobalMemoryStatusEx($m)){throw 'GlobalMemoryStatusEx failed'}
[ordered]@{measured_utc=[DateTime]::UtcNow.ToString('o');physical_total_bytes=$m.total;physical_available_bytes=$m.available;physical_used_bytes=($m.total-$m.available);physical_used_percent=(100.0*($m.total-$m.available)/$m.total);measurement='Windows GlobalMemoryStatusEx'}|ConvertTo-Json -Compress
