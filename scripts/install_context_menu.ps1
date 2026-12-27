param(
    [switch]$Uninstall
)
# Optional HKCU Windows Explorer Context Menu integration for FEFCON9000
# Run explicitly when desired; does not modify HKLM or require Administrator.
$root = Split-Path -Parent $PSScriptRoot
$cli = Join-Path $root "fefcon9000.exe"
$gui = Join-Path $root "FEFCON9000_GUI.exe"
$ico = Join-Path $root "assets\fefcon9000.ico"

$keys = @(
    "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFF",
    "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFAI",
    "HKCU:\Software\Classes\Directory\shell\FEFCON9000_FEFF",
    "HKCU:\Software\Classes\Directory\shell\FEFCON9000_GUI"
)

if ($Uninstall) {
    foreach ($k in $keys) {
        if (Test-Path $k) { Remove-Item -Path $k -Recurse -Force }
    }
    Write-Host "FEFCON9000 Explorer context menu entries removed."
    exit 0
}

New-Item -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFF\command" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFF" -Name "(Default)" -Value "Compress with FEFcon"
Set-ItemProperty -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFF" -Name "Icon" -Value $ico
Set-ItemProperty -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFF\command" -Name "(Default)" -Value "`"$cli`" a `"%1.feff`" `"%1`""

New-Item -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFAI\command" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFAI" -Name "(Default)" -Value "Compress with FEFcon (.fefAI Mode)"
Set-ItemProperty -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFAI" -Name "Icon" -Value $ico
Set-ItemProperty -Path "HKCU:\Software\Classes\*\shell\FEFCON9000_FEFAI\command" -Name "(Default)" -Value "`"$cli`" a -mx=7 `"%1.fefAI`" `"%1`""

New-Item -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_FEFF\command" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_FEFF" -Name "(Default)" -Value "Compress with FEFcon"
Set-ItemProperty -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_FEFF" -Name "Icon" -Value $ico
Set-ItemProperty -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_FEFF\command" -Name "(Default)" -Value "`"$cli`" a -ms=on `"%1.feff`" `"%1`""

New-Item -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_GUI\command" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_GUI" -Name "(Default)" -Value "Open in FEFCON9000 GUI"
Set-ItemProperty -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_GUI" -Name "Icon" -Value $ico
Set-ItemProperty -Path "HKCU:\Software\Classes\Directory\shell\FEFCON9000_GUI\command" -Name "(Default)" -Value "`"$gui`" `"%1`""

Write-Host "FEFCON9000 HKCU context menu entries installed. Run with -Uninstall to remove."
