# scripts/lab_net_example.ps1 - switch the Ethernet NIC between lab (isolated) and normal (DHCP/internet)
# Run from an ADMIN PowerShell:  .\scripts\lab_net_example.ps1 -Mode lab   |   -Mode normal

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("lab", "normal")]
    [string]$Mode
)

# - constants (mirror config/lab.yaml; the PC's own lab IP is a lab choice, not in the yaml)
$IfAlias = "Ethernet"
$LabIp   = "ip"
$Prefix  = 24

# - require admin (changing IP config needs it) -
$admin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
    ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Write-Error "Run this in an ADMIN PowerShell."; exit 1 }

if ($Mode -eq "lab") {
    # isolated lab: static IP, no gateway, no DHCP
    Set-NetIPInterface -InterfaceAlias $IfAlias -Dhcp Disabled
    # drop any current IPv4 first (ignore error if there is none)
    Remove-NetIPAddress -InterfaceAlias $IfAlias -AddressFamily IPv4 -Confirm:$false -ErrorAction SilentlyContinue
    New-NetIPAddress -InterfaceAlias $IfAlias -IPAddress $LabIp -PrefixLength $Prefix
}
else {
    # normal: hand the NIC back to DHCP so the router gives it internet again
    Remove-NetIPAddress -InterfaceAlias $IfAlias -AddressFamily IPv4 -Confirm:$false -ErrorAction SilentlyContinue
    Set-NetIPInterface -InterfaceAlias $IfAlias -Dhcp Enabled
    Set-DnsClientServerAddress -InterfaceAlias $IfAlias -ResetServerAddresses
    # cable must be back on the router for DHCP to answer:
    ipconfig /renew "$IfAlias" | Out-Null
}

# - verify (self-check: show the result + probe the right target) -
Get-NetIPAddress -InterfaceAlias $IfAlias -AddressFamily IPv4 | Format-Table IPAddress, PrefixLength
if ($Mode -eq "lab") { Test-Connection ip -Count 2 }   # should reach the Pi
else                 { Test-Connection 8.8.8.8      -Count 2 }   # should reach the internet