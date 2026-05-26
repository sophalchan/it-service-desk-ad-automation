# Example: create AD user on a real Windows domain (run on Domain Controller or RSAT)
# Lab equivalent: POST /ad/users on the Flask API

param(
    [Parameter(Mandatory=$true)][string]$SamAccountName,
    [Parameter(Mandatory=$true)][string]$DisplayName,
    [Parameter(Mandatory=$true)][string]$Email,
    [string]$Path = "OU=Users,DC=corp,DC=local",
    [string[]]$Groups = @("Domain Users")
)

$Password = Read-Host "Temporary password" -AsSecureString
New-ADUser `
    -SamAccountName $SamAccountName `
    -UserPrincipalName "$SamAccountName@corp.local" `
    -Name $DisplayName `
    -DisplayName $DisplayName `
    -EmailAddress $Email `
    -Path $Path `
    -AccountPassword $Password `
    -Enabled $true `
    -ChangePasswordAtLogon $true

foreach ($g in $Groups) {
    Add-ADGroupMember -Identity $g -Members $SamAccountName
}

Write-Host "Created AD user: $SamAccountName"
