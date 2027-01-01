#Requires -RunAsAdministrator
$ErrorActionPreference = 'Stop'

function Step($name) { Write-Host $name -ForegroundColor Magenta }

Step 'dual-boot clock'
New-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\TimeZoneInformation' `
    -Name RealTimeIsUniversal -PropertyType DWord -Value 1 -Force | Out-Null

Step 'ssh - server'
if (-not (Get-Service sshd -ErrorAction SilentlyContinue)) {
    Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0 | Out-Null
}
# the first start creates C:\ProgramData\ssh and sshd_config
Start-Service sshd

Step 'ssh - keys'
$keysPath = "$env:ProgramData\ssh\administrators_authorized_keys"
$githubKeys = (Invoke-RestMethod https://github.com/dsonyy.keys) -split "`n" | Where-Object { $_ }
if (-not $githubKeys) { throw 'No keys at https://github.com/dsonyy.keys' }
$currentKeys = Get-Content $keysPath -ErrorAction SilentlyContinue
@($currentKeys) + $githubKeys | Where-Object { $_ } | Select-Object -Unique | Set-Content $keysPath
# sshd ignores the file unless only SYSTEM and Administrators can access it
$acl = New-Object System.Security.AccessControl.FileSecurity
$acl.SetSecurityDescriptorSddlForm('O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)')
Set-Acl $keysPath $acl

Step 'ssh - key login only'
$configPath = "$env:ProgramData\ssh\sshd_config"
$config = @(Get-Content $configPath)
# sshd takes the first value it finds, so this line wins over any later one
if ($config[0] -ne 'PasswordAuthentication no') {
    Set-Content $configPath (@('PasswordAuthentication no') + $config)
}
Restart-Service sshd
Set-Service sshd -StartupType Automatic

Step 'ssh - firewall'
if (-not (Get-NetFirewallRule -Name OpenSSH-Server-In-TCP -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -Name OpenSSH-Server-In-TCP -DisplayName 'OpenSSH Server (sshd)' `
        -Direction Inbound -Protocol TCP -LocalPort 22 -Action Allow | Out-Null
}
# the built-in rule can be limited to private networks, and Windows marks new ones as public
Set-NetFirewallRule -Name OpenSSH-Server-In-TCP -Enabled True -Profile Any

Step 'DONE'
Write-Host 'Reboot once for the clock. Connect from the same network with:'
(Get-NetIPConfiguration | Where-Object IPv4DefaultGateway).IPv4Address.IPAddress |
    ForEach-Object { Write-Host "ssh `"$env:USERNAME@$_`"" }
