# Disable AD account (offboarding) — maps to POST /ad/users/<sam>/disable in the lab API

param(
    [Parameter(Mandatory=$true)][string]$SamAccountName
)

Disable-ADAccount -Identity $SamAccountName
Write-Host "Disabled: $SamAccountName"
