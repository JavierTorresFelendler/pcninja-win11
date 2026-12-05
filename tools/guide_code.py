"""Command and file samples for the technician guide.

They are the same in every language: commands stay in English and left-to-right.
Each entry is (label, text). Every value here is a neutral sample: change the
paths, names and apps to your own. No keys, passwords or private details.
"""

CODE = {

"vars": ("PowerShell (admin)", r'''# Run everything in an elevated PowerShell. Change $Build to your own folder.
$Build = "C:\Build"
$Iso   = "$Build\iso\Win11_en-US_x64.iso"   # official Microsoft media
$Media = "$Build\media"                     # extracted ISO tree, becomes the new ISO
$Work  = "$Build\work"                      # WIM files you edit
$Mount = "$Build\mount"                     # empty folders for DISM mounts
$Apps  = "$Build\apps"                      # SetupComplete.cmd and the installers
New-Item -ItemType Directory -Force $Media, $Work, "$Mount\aio", "$Mount\basic", "$Mount\vanilla" | Out-Null'''),

"export": ("PowerShell (admin)", r'''# 1. Copy the official media to a writable folder
$img   = Mount-DiskImage -ImagePath $Iso -PassThru
$drive = ($img | Get-Volume).DriveLetter
robocopy "${drive}:\" $Media /E /NFL /NDL /NJH
if ($LASTEXITCODE -ge 8) { throw "robocopy failed: $LASTEXITCODE" }
Dismount-DiskImage -ImagePath $Iso | Out-Null
attrib -R "$Media\*" /S /D                 # files copied from an ISO keep the read-only flag

# 2. Find the install image (.wim or .esd) and list what is inside
$src = Get-ChildItem "$Media\sources\install.wim", "$Media\sources\install.esd" -ErrorAction SilentlyContinue |
       Select-Object -First 1
Get-WindowsImage -ImagePath $src.FullName | Format-Table ImageIndex, ImageName

# 3. Pick Pro by its name, not by a number you remember from last time
$pro = @(Get-WindowsImage -ImagePath $src.FullName | Where-Object ImageName -eq "Windows 11 Pro")
if ($pro.Count -ne 1) { throw "Expected exactly one image named 'Windows 11 Pro'" }

# 4. Export only that index to a fresh working WIM
dism /Export-Image /SourceImageFile:"$($src.FullName)" /SourceIndex:$($pro[0].ImageIndex) `
     /DestinationImageFile:"$Work\pro.wim" /Compress:max /CheckIntegrity
if ($LASTEXITCODE -ne 0) { throw "Export failed: $LASTEXITCODE" }'''),

"verify_export": ("PowerShell (admin)", r'''dism /Get-WimInfo /WimFile:"$Work\pro.wim"
# Expect a single image:  Index : 1   Name : Windows 11 Pro
# Index 1 here does not have to match the Pro index in Microsoft's file.'''),

"tree": ("Folder tree", r'''Windows/Setup/Scripts/
  SetupComplete.cmd
  7z2600-x64.exe
  ChromeSetup.exe
  Office2024/setup.exe
  Office2024/Office2024.xml'''),

"mount_copy": ("PowerShell (admin)", r'''Copy-Item "$Work\pro.wim" "$Work\aio.wim"        # pro.wim stays clean for Vanilla

dism /Mount-Image /ImageFile:"$Work\aio.wim" /Index:1 /MountDir:"$Mount\aio"
if ($LASTEXITCODE -ne 0) { throw "Mount failed: $LASTEXITCODE" }

$Scripts = "$Mount\aio\Windows\Setup\Scripts"
New-Item -ItemType Directory -Force $Scripts | Out-Null
Copy-Item "$Apps\*" $Scripts -Recurse -Force
Get-ChildItem $Scripts -Recurse | Select-Object FullName, Length   # compare with the tree above

# Commit writes the changes into aio.wim, then unmounts
dism /Unmount-Image /MountDir:"$Mount\aio" /Commit
# Made a mistake? /Unmount-Image /MountDir:"$Mount\aio" /Discard throws the changes away.'''),

"setupcomplete": ("SetupComplete.cmd", r'''@echo off
rem Runs as SYSTEM at the end of Windows Setup. Each installer finishes before the next starts.
cd /d "%~dp0"
rem The log lives outside the Scripts folder, so you can still read it later.
set "LOG=%WINDIR%\Logs\SetupComplete.log"

echo %DATE% %TIME% 7-Zip>>"%LOG%"
start "" /wait "7z2600-x64.exe" /S
echo   exit code %ERRORLEVEL%>>"%LOG%"

echo %DATE% %TIME% Office>>"%LOG%"
start "" /wait "Office2024\setup.exe" /configure "Office2024\Office2024.xml"
echo   exit code %ERRORLEVEL%>>"%LOG%"

echo %DATE% %TIME% Chrome>>"%LOG%"
start "" /wait "ChromeSetup.exe" /silent /install
echo   exit code %ERRORLEVEL%>>"%LOG%"'''),

"odt_xml": ("Office2024.xml (sample)", r'''<Configuration>
  <!-- Example values. Make your own file with the Office Customization Tool
       (config.office.com). No product key or licensing details belong here. -->
  <Add OfficeClientEdition="64" Channel="PerpetualVL2024">
    <Product ID="ProPlus2024Volume">
      <Language ID="en-us" />
    </Product>
  </Add>
  <!-- No SourcePath: Office downloads from Microsoft during deployment -->
  <Display Level="None" AcceptEULA="TRUE" />
</Configuration>'''),

"sysprep": ("Command Prompt (admin), in Audit Mode", r'''%WINDIR%\System32\Sysprep\sysprep.exe /generalize /oobe /quit
rem Wait for Sysprep to finish. If it fails, read:
rem %WINDIR%\System32\Sysprep\Panther\setuperr.log
rem When it has finished, shut down by hand:
shutdown /s /t 0
rem Then PXE-boot into the Capture Wizard, not from the disk'''),

"dp_ready": ("Command Prompt (admin), in Audit Mode, before Sysprep", r'''diskpart
list disk
select disk 0            <- the disk you identified; 0 is only an example
list partition
select partition 3       <- the Windows partition you identified; 3 is only an example
detail partition         <- check Type, size, the C: volume and the GPT attributes
gpt attributes=0x0000000000000000   <- only if needed, only on this verified partition
detail partition
exit'''),

"assemble": ("PowerShell (admin)", r'''# Index 1 (Full): the WDS capture becomes the combined master as it is
Copy-Item "$Work\capture-full.wim" "$Work\3in1.wim"

# Index 2 (Basic): mount the prepared Basic image as a folder, then append that folder
dism /Mount-Image /ImageFile:"$Work\basic.wim" /Index:1 /MountDir:"$Mount\basic" /ReadOnly
dism /Append-Image /ImageFile:"$Work\3in1.wim" /CaptureDir:"$Mount\basic" `
     /Name:"Windows 11 Pro Basic" /CheckIntegrity
if ($LASTEXITCODE -ne 0) { throw "Append Basic failed: $LASTEXITCODE" }
dism /Unmount-Image /MountDir:"$Mount\basic" /Discard

# Index 3 (Vanilla): the clean Pro export from step 1, appended the same way
dism /Mount-Image /ImageFile:"$Work\pro.wim" /Index:1 /MountDir:"$Mount\vanilla" /ReadOnly
dism /Append-Image /ImageFile:"$Work\3in1.wim" /CaptureDir:"$Mount\vanilla" `
     /Name:"Windows 11 Pro Vanilla" /CheckIntegrity
if ($LASTEXITCODE -ne 0) { throw "Append Vanilla failed: $LASTEXITCODE" }
dism /Unmount-Image /MountDir:"$Mount\vanilla" /Discard'''),

"verify_3": ("PowerShell (admin)", r'''dism /Get-WimInfo /WimFile:"$Work\3in1.wim"
# Expect exactly three images. In this worked example:
#   Index 1  Full      (the name you typed in the WDS capture wizard)
#   Index 2  Windows 11 Pro Basic
#   Index 3  Windows 11 Pro Vanilla
# The order can differ between builds: find each option by its Name,
# then use that Index.'''),

"split": ("PowerShell (admin)", r'''# Replace the single install image in the media tree with split parts
Remove-Item "$Media\sources\install.wim", "$Media\sources\install.esd" -ErrorAction SilentlyContinue
dism /Split-Image /ImageFile:"$Work\3in1.wim" /SWMFile:"$Media\sources\install.swm" /FileSize:3800
if ($LASTEXITCODE -ne 0) { throw "Split failed: $LASTEXITCODE" }

# Check every part against FAT32's per-file limit (4 GiB minus 1 byte)
Get-ChildItem "$Media\sources\install*.swm" | ForEach-Object {
  "{0,-14} {1,16:N0} bytes  {2}" -f $_.Name, $_.Length, $(if ($_.Length -lt 4GB) { "OK" } else { "TOO BIG" })
}'''),

"oscdimg": ("PowerShell (admin) - tested on a minimal fixture", r'''Copy-Item "$Build\Autounattend.xml" "$Media\Autounattend.xml"   # your own sanitized answer file

# oscdimg.exe and both boot files come from the ADK's amd64\Oscdimg folder.
# The default ADK path contains spaces ("Program Files (x86)").
$Adk     = Join-Path ${env:ProgramFiles(x86)} `
  "Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg"
$Oscdimg = Join-Path $Adk "oscdimg.exe"
$Etfs    = Join-Path $Adk "etfsboot.com"          # El Torito entry 1: BIOS
$Efi     = Join-Path $Adk "efisys.bin"            # El Torito entry 2: UEFI
$Out     = "$Build\Win11-Pro-3in1.iso"
foreach ($f in $Oscdimg, $Etfs, $Efi) { if (-not (Test-Path $f)) { throw "Missing: $f" } }

# Build the same command line you would type in cmd, quotes included, and pass it as ONE
# string: Start-Process hands a single string to the program unchanged.
$cmdLine = "-m -o -u2 -udfver102 -bootdata:2#p0,e,b`"$Etfs`"#pEF,e,b`"$Efi`" `"$Media`" `"$Out`""
$p = Start-Process -FilePath $Oscdimg -ArgumentList $cmdLine -NoNewWindow -Wait -PassThru
if ($p.ExitCode -ne 0) { throw "Oscdimg failed with exit code $($p.ExitCode)" }
Get-Item $Out | Select-Object Name, Length'''),

"xml_pe": ("Autounattend.xml - windowsPE (excerpt)", r'''<settings pass="windowsPE">
  <component name="Microsoft-Windows-International-Core-WinPE" processorArchitecture="amd64"
             publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
    <SetupUILanguage><UILanguage>en-US</UILanguage></SetupUILanguage>
    <UILanguage>en-US</UILanguage>          <!-- Windows display language -->
    <UserLocale>he-IL</UserLocale>          <!-- date, time, number and currency formats -->
    <InputLocale>0409:00000409</InputLocale> <!-- US keyboard -->
  </component>
  <component name="Microsoft-Windows-Setup" processorArchitecture="amd64"
             publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
    <UserData>
      <AcceptEula>true</AcceptEula>
    </UserData>
    <!-- Ask Setup to skip its own TPM, Secure Boot and RAM checks.
         LabConfig is widely used but not documented by Microsoft. -->
    <RunSynchronous>
      <RunSynchronousCommand wcm:action="add">
        <Order>1</Order>
        <Path>reg add HKLM\SYSTEM\Setup\LabConfig /v BypassTPMCheck /t REG_DWORD /d 1 /f</Path>
      </RunSynchronousCommand>
      <RunSynchronousCommand wcm:action="add">
        <Order>2</Order>
        <Path>reg add HKLM\SYSTEM\Setup\LabConfig /v BypassSecureBootCheck /t REG_DWORD /d 1 /f</Path>
      </RunSynchronousCommand>
      <RunSynchronousCommand wcm:action="add">
        <Order>3</Order>
        <Path>reg add HKLM\SYSTEM\Setup\LabConfig /v BypassRAMCheck /t REG_DWORD /d 1 /f</Path>
      </RunSynchronousCommand>
    </RunSynchronous>
  </component>
</settings>'''),

"xml_spec": ("Autounattend.xml - specialize (excerpt)", r'''<settings pass="specialize">
  <component name="Microsoft-Windows-Deployment" processorArchitecture="amd64"
             publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
    <RunSynchronous>
      <RunSynchronousCommand wcm:action="add">
        <Order>1</Order>
        <!-- Ask OOBE to offer setup without a network connection (BypassNRO) -->
        <Path>reg add HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\OOBE /v BypassNRO /t REG_DWORD /d 1 /f</Path>
      </RunSynchronousCommand>
    </RunSynchronous>
  </component>
</settings>'''),

"xml_oobe": ("Autounattend.xml - oobeSystem (excerpt)", r'''<settings pass="oobeSystem">
  <component name="Microsoft-Windows-Shell-Setup" processorArchitecture="amd64"
             publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
    <OOBE>                                   <!-- pages that OOBE does not show -->
      <HideEULAPage>true</HideEULAPage>
      <HideOEMRegistrationScreen>true</HideOEMRegistrationScreen>
      <HideOnlineAccountScreens>true</HideOnlineAccountScreens>
      <HideWirelessSetupInOOBE>true</HideWirelessSetupInOOBE>
    </OOBE>
    <UserAccounts>
      <AdministratorPassword>
        <Value>CHANGE-ME</Value>             <!-- placeholder, never a real password -->
        <PlainText>true</PlainText>
      </AdministratorPassword>
    </UserAccounts>
    <AutoLogon>                              <!-- local Administrator, first 3 sign-ins only -->
      <Enabled>true</Enabled>
      <Username>Administrator</Username>
      <Password><Value>CHANGE-ME</Value><PlainText>true</PlainText></Password>
      <LogonCount>3</LogonCount>
    </AutoLogon>
  </component>
  <component name="Microsoft-Windows-SecureStartup-FilterDriver" processorArchitecture="amd64"
             publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
    <PreventDeviceEncryption>true</PreventDeviceEncryption>  <!-- no automatic device encryption -->
  </component>
</settings>'''),

"dp_inspect": ("diskpart, in a command prompt in the capture environment, if yours offers one", r'''diskpart
list disk
select disk 0            <- the disk you identified; 0 is only an example
list partition
select partition 3       <- the Windows partition you identified; 3 is only an example
detail partition         <- read Type, Hidden, Required, Attrib and the volume line
list volume'''),

"dp_fix": ("diskpart - only on the identified Windows partition", r'''select disk 0            <- same example disk as above
select partition 3       <- same example partition: check it again before changing it
gpt attributes=0x0000000000000000
assign letter=W
detail partition         <- confirm: no Hidden / No default drive letter, volume now W
exit'''),
}
