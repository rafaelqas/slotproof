# Reproduce the development comparisons in fresh directories. Requires the Git bundle,
# installed runtime, Chrome or Edge, and a new run name for every attempt.
param([Parameter(Mandatory)][ValidatePattern('^[a-z0-9_-]+$')][string]$Name)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$out="runs/$Name"
if(Test-Path -LiteralPath $out){throw 'Choose a fresh run directory'}
function Invoke-StudyCommand {
    param([string]$Exe,[string[]]$Params)
    & $Exe @Params
    if($LASTEXITCODE){throw "Failed $Exe $Params"}
}
$python='.venv/Scripts/python.exe'
$freeze=Get-Content lab/frozen.json -Raw | ConvertFrom-Json
$versions=[ordered]@{v21='8d59d6a';v1='b3433f0';v2='70c8df3';direct='035ef00';roles='b90dcbb';control='cb1fe28';adaptive=$freeze.revision}
foreach($arm in $versions.Keys){
    $id="$Name-$arm"
    ./lab/stage.ps1 -Revision $versions[$arm] -Name $id
    $hostDir=".local/stage-$id"
    if($arm -eq 'control'){Invoke-StudyCommand $python @('lab/ablate.py',$id)}
    foreach($panel in @('contrast','sealed')){
        # Keep the exact earlier matched V1/V2/V2.1 runs on the 28 inputs.
        if($panel -eq 'sealed' -and $arm -in @('v1','v2','v21')){continue}
        $source="lab/$panel/input.txt"
        $target="$out/$panel/$arm"
        if($arm -eq 'adaptive'){
            Invoke-StudyCommand $python @('-X','utf8','lab/blind.py','run',$hostDir,$source,$target)
        }else{
            Invoke-StudyCommand node @("$hostDir/run.mjs",$source,$target)
        }
        Invoke-StudyCommand node @('lab/calendar.mjs',$panel,"$out/$panel",$arm)
    }
}
foreach($example in @('studio','oficinas','holdout')){
    Invoke-StudyCommand $python @('-X','utf8','lab/blind.py','run',".local/stage-$Name-adaptive","examples/$example.txt","$out/tour/$example")
}
Invoke-StudyCommand node @('tools/walkthrough.mjs',"$out/tour")
Invoke-StudyCommand node @('lab/journal.mjs',"$out/tour",'--record')
Invoke-StudyCommand node @('tools/spotlight.mjs',$out)
Invoke-StudyCommand $python @('-X','utf8','lab/study.py',$out,'--write')
Invoke-StudyCommand $python @('-X','utf8','lab/study.py',$out)
