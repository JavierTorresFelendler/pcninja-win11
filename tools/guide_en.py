"""Technician guide, English. [[code:key]] inserts a sample from guide_code.py;
[[guide]], [[wds]] and [[home]] become links to the pages in the same language."""

UI = dict(
    crumb_home="Windows ISOs", crumb_guide="Technician guide", toc="On this page",
    legend_lab="From my lab: what I actually do", legend_ex="Example: a sample to adapt",
    lab="From my lab", warn="Check this", check="Verify",
    to_wds="WDS capture and troubleshooting", to_guide="Back to the technician guide", to_home="Back to the downloads",
    nav_guide="Technician guide",
)

GUIDE = dict(
    title="How I build Windows 11 installation media - PcNinja technician guide",
    desc="Step by step: export Windows 11 Pro with DISM, add apps with SetupComplete.cmd, Sysprep and WDS capture, a three-index WIM, split images for FAT32 and an Oscdimg BIOS/UEFI ISO.",
    h1="How I build Windows 11 installation media",
    lede="The full workflow behind the PcNinja ISOs, written for technicians. Swap in your own applications and you can repeat every step with Microsoft's tools: DISM, Sysprep, WDS and Oscdimg.",
    sections=[
("about", "Before you start", '''
<p>This guide follows the order I build in: a clean Pro image, then the All-in-one (AIO) image with apps, then the Preinstalled 3-in-1 image that starts from the AIO. The commands are samples with neutral names and paths. Change the paths, the image names and the apps to your own.</p>
<div class="legend"><span class="lab">[[ui:legend_lab]]</span><span class="ex">[[ui:legend_ex]]</span></div>
<h3>What you need</h3>
<ul>
<li>Official Windows 11 <b>en-US</b> installation media from Microsoft (an ISO).</li>
<li>A Windows technician PC with an elevated PowerShell and the <b>Deployment Tools</b> of the Windows ADK (DISM and Oscdimg).</li>
<li>A reference machine. A virtual machine is fine.</li>
<li>A WDS server with a deployment boot image and a capture image, for the Preinstalled build only (see <a href="[[wds]]">WDS capture and troubleshooting</a>).</li>
<li>Your installers, and your own answer file with no real passwords or keys in it.</li>
</ul>
<p>Every sample below uses these variables, so you only change one line:</p>
[[code:vars]]
'''),
("export", "1. Export only Pro", '''
<span class="step">Step 1</span>
<p>Every release starts from Microsoft's official en-US media. Mount the ISO, look at the images inside <code>sources\\install.wim</code> (some media ship <code>install.esd</code> instead), find <b>Windows 11 Pro</b> by its name and export only that index into a new working WIM.</p>
[[code:export]]
<p>Then check the result:</p>
[[code:verify_export]]
<p>The new file has one image, so Pro is now index 1. That is normal: an export gives the image a new index in the new file, whatever its number was in Microsoft's file. Keep <code>pro.wim</code> untouched. It becomes the Vanilla option later.</p>
'''),
("aio", "2. Build the All-in-one image", '''
<span class="step">Step 2</span>
<p><b>Build the AIO first. It is the input for the Preinstalled 3-in-1 image.</b> For the images that carry apps (Full and Basic), mount a copy of the Pro WIM and copy the files straight into <code>Windows\\Setup\\Scripts</code> inside the mount:</p>
[[code:tree]]
[[code:mount_copy]]
<p><code>/Commit</code> saves the changes into the WIM file and unmounts it. Always unmount before you copy, split or append the WIM. A WIM that is still mounted, or a mount left over after a crash, gives errors later. <code>dism /Get-MountedWimInfo</code> lists open mounts and <code>dism /Cleanup-Wim</code> removes broken ones.</p>
<h3>SetupComplete.cmd</h3>
<p>Windows Setup looks for <code>%WINDIR%\\Setup\\Scripts\\SetupComplete.cmd</code> at the end of setup and runs it. My script moves to its own folder with <code>cd /d "%~dp0"</code>, so the installer names next to it work as relative paths. Then it starts each installer and waits for it before starting the next one: 7-Zip from the local file, Office through the Office Deployment Tool with the XML next to it, then Chrome.</p>
[[code:setupcomplete]]
[[code:odt_xml]]
<div class="callout lab"><b>[[ui:lab]]</b><p>In my AIO, Office and Chrome download during deployment, so the All-in-one ISO needs internet during setup. 7-Zip installs from the local file. Full and Basic have the <b>same apps</b>: Office, 7-Zip and Chrome. Vanilla is Pro without them.</p></div>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li><b>Switches.</b> <code>/S</code> for the 7-Zip installer and <code>setup.exe /configure file.xml</code> for the Office Deployment Tool are documented by their makers. For the ChromeSetup download stub I use <code>/silent /install</code>. It is widely used, but it is not Google's documented enterprise method (that is the MSI). Test every switch with the exact installer version you ship.</li>
<li><b>Context.</b> The script runs as <b>SYSTEM</b>, before anyone signs in. Use installers that support a machine-wide install, and remember that a download step needs a working network at that moment.</li>
<li><b>Waiting.</b> <code>start /wait</code> waits for the process it starts. If an installer hands the work to a child process and exits, the next one can start early. Check the log.</li>
<li><b>No errors, no reboots.</b> Setup does not check the script's exit codes, and Microsoft warns not to restart the machine from SetupComplete.cmd.</li>
<li><b>OEM keys.</b> Microsoft documents that SetupComplete.cmd is disabled when an OEM product key is used, except on Enterprise editions and Windows Server.</li>
</ul></div>
<h3>Replace an application</h3>
<ol>
<li>Put the new installer in your <code>$Apps</code> folder, and remove the old one.</li>
<li>Change its line in SetupComplete.cmd: file name and silent switches. Keep <code>start "" /wait</code>.</li>
<li>Install it once by hand, as SYSTEM if you can, to confirm the switches and the exit code.</li>
<li>Rebuild the AIO from a fresh copy of <code>pro.wim</code>, so no old files stay in the image.</li>
</ol>
'''),
("reference", "3. Prepare the Preinstalled image", '''
<span class="step">Step 3</span>
<p>The Preinstalled image is made by deploying the AIO on a reference machine. At end-user deployment the chosen Preinstalled image already contains its apps, so it installs and works offline.</p>
<ol>
<li><b>Deploy the AIO to the reference machine over PXE.</b> In WDS I enable only the deployment boot image. The unattended WDS boot goes as far as disk and partition selection, where I choose the destination. Setup then continues to OOBE.</li>
<li><b>At OOBE press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F3</kbd>.</b> Windows restarts into Audit Mode, signed in as the built-in Administrator, with the System Preparation Tool open.</li>
<li><b>Inspect it before Sysprep.</b> In Audit Mode I verify the prepared installation: the apps from SetupComplete.cmd are installed and open, and the log (<code>%WINDIR%\\Logs\\SetupComplete.log</code> in the sample) shows their exit codes. I also clear caches and check for accounts or profiles left over from setup. If the setup account <code>defaultuser0</code> is still there, I remove that account and its profile files before Sysprep and capture. Keep the Windows default profile template, <code>C:\\Users\\Default</code>, and every built-in account.</li>
<li><b>Check the Windows partition, still in Audit Mode, before Sysprep.</b> In DiskPart, identify the Windows partition and inspect its GPT attributes. When needed, I clear the attributes on that verified partition, so the Capture Wizard can see the volume. Disk and partition numbers depend on the machine, and the text after the arrows is a note, not something to type. Leave the EFI, MSR and Recovery partitions alone.</li>
</ol>
[[code:dp_ready]]
<ol start="5">
<li><b>Run Sysprep with OOBE, Generalize and Quit.</b> In the System Preparation Tool choose <i>Enter System Out-of-Box Experience (OOBE)</i>, tick <i>Generalize</i> and set <i>Shutdown Options</i> to <i>Quit</i>. The command below does the same. Wait until Sysprep finishes successfully, then shut down by hand.</li>
</ol>
[[code:sysprep]]
<ol start="6">
<li><b>Capture over PXE.</b> With the machine off, I leave only my prebuilt WDS Capture Image enabled and PXE-boot straight into the Capture Wizard. The generalized Windows must not start from the local disk in between: a normal start runs the specialize pass and OOBE, and the image is no longer generalized. The next page covers the capture.</li>
</ol>
<div class="callout lab"><b>[[ui:lab]]</b><p>On my builds, when I check in Audit Mode, the setup scripts are already gone from <code>%WINDIR%\\Setup\\Scripts</code>, without any manual step to remove them.</p></div>
<div class="callout warn"><b>[[ui:warn]]</b><p>Microsoft's <a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/add-a-custom-script-to-windows-setup?view=windows-11">SetupComplete documentation</a> describes how the script runs and where Setup logs it. It does not promise that a custom script, or the installers next to it, are deleted. Before you capture, look in <code>%WINDIR%\\Setup\\Scripts</code> on your own reference machine: anything left there goes into the Preinstalled image, and Windows Setup runs a SetupComplete.cmd it finds at the end of the next deployment.</p></div>
'''),
("capture", "4. Capture with WDS", '''
<span class="step">Step 4</span>
<p>WDS captures the generalized Windows volume of the reference machine into a WIM. That WIM is the <b>Full</b> option of the Preinstalled ISO. Type a clear image name in the capture wizard, for example <code>Windows 11 Pro Full</code>: it is the name users see in setup.</p>
<p>The capture is a volume WIM: it holds the files of the Windows volume you select, not the disk's partition table. If the wizard does not list the Windows volume, the fix depends on the cause, and a wrong disk command can damage the partitions you need to boot. It has its own page: <a href="[[wds]]">WDS capture and troubleshooting</a>, including <a href="[[wds]]#layout">partition layout on the reference disk</a>.</p>
'''),
("assemble", "5. Assemble the three-index WIM", '''
<span class="step">Step 5</span>
<p>The order matters, because the index number is the option number in setup. This worked example follows one of my Preinstalled 3-in-1 builds:</p>
<ol>
<li>Copy the <b>full WDS capture</b> to the combined working WIM. It already supplies <b>index 1 (Full)</b>.</li>
<li>Append the <b>prepared Basic</b> folder as <b>index 2</b>.</li>
<li>Append the <b>clean Vanilla</b> folder as <b>index 3</b>.</li>
</ol>
[[code:assemble]]
<p><code>/ImageFile</code> is the WIM <b>file</b> that DISM writes to. <code>/CaptureDir</code> is a <b>folder</b> full of Windows files, here a mounted image. To append from a WIM file you mount it first, as above. Give every index a name people can read, then verify all three:</p>
[[code:verify_3]]
<div class="callout lab"><b>[[ui:lab]]</b><p>I change the order between builds on purpose, as a small Easter egg: sometimes the clean option comes first and the most customized one last, sometimes the reverse. Do not assume an index number for any PcNinja image, including the All-in-one. List the images with <code>dism /Get-WimInfo</code>, find the option by its <b>name</b>, and only then use its index.</p></div>
'''),
("split", "6. Split before you master the ISO", '''
<span class="step">Step 6</span>
<p>Keep <code>3in1.wim</code> as the editable master. The ISO gets split copies: <code>install.swm</code>, <code>install2.swm</code> and so on, all together in the media tree's <code>sources</code> folder, in place of <code>install.wim</code>. Windows Setup reads them as one image.</p>
[[code:split]]
<ul>
<li><b>3800 MB is Microsoft's example size</b>, not a rule. A part can still end up larger than you asked when one file inside the image is large, so check the real sizes. FAT32 cannot store a file of 4 GiB or more.</li>
<li><b>The number of parts has nothing to do with the three options.</b> It only depends on the size of the WIM. All three indexes are spread across the parts.</li>
<li><b>Why this matters for USB.</b> With no file over the limit, you can copy the extracted media to a USB drive formatted as FAT32. UEFI firmware reads FAT32 directly, and Microsoft documents FAT32 for drives that boot both BIOS and UEFI PCs (for BIOS, the partition must also be active).</li>
<li><b>Secure Boot is a separate check.</b> It looks at the signature of the boot loader that the firmware starts (the <code>.efi</code> files from Microsoft's media), not at the file system or at your WIM. Your changes inside the WIM do not change the signed boot files.</li>
</ul>
'''),
("iso", "7. Build the ISO with Oscdimg", '''
<span class="step">Step 7</span>
<p>Put your answer file at the root of the media tree as <code>Autounattend.xml</code>, then master the ISO with <b>Oscdimg</b> from the Windows ADK. I use <code>-m -o -u2 -udfver102</code> and two El Torito boot entries: BIOS with <code>etfsboot.com</code> and UEFI with <code>efisys.bin</code>.</p>
[[code:oscdimg]]
<ul>
<li><code>-m</code> ignores the size limit for the image, <code>-o</code> stores duplicate files once, <code>-u2</code> writes a UDF-only file system, <code>-udfver102</code> uses UDF 1.02.</li>
<li><code>-bootdata:2</code> means two entries. <code>p0</code> is BIOS, <code>pEF</code> is UEFI, <code>e</code> turns off floppy emulation and <code>b</code> is the boot file.</li>
<li>Like my own command, the sample takes both boot files from the ADK's <code>amd64\\Oscdimg</code> folder, next to oscdimg.exe.</li>
<li><b>Spaces.</b> The default ADK path contains spaces, and Microsoft's Oscdimg page says not to use spaces in the boot options. The sample puts quotes around each path, the way you would type it in cmd, and passes the whole line to oscdimg.exe unchanged. <b>I tested this PowerShell form on a minimal test media tree</b>, with spaces in the source and output paths too: Oscdimg 2.56 returned 0 and wrote the ISO. That test did not cover a full installation ISO, booting or a deployment. If Oscdimg rejects it on your machine, copy the two boot files to a folder without spaces and point <code>$Etfs</code> and <code>$Efi</code> there.</li>
<li><code>efisys.bin</code> asks to "press any key" before booting from the DVD or ISO. <code>efisys_noprompt.bin</code> does not.</li>
</ul>
<div class="callout lab"><b>[[ui:lab]]</b><p>When a user boots the finished media, they pick the image (Full, Basic or Vanilla) and the destination disk. After that the installation runs unattended to the desktop.</p></div>
'''),
("answer", "The answer file, pass by pass", '''
<p><code>Autounattend.xml</code> at the root of the media is read by Windows Setup automatically. Each setting belongs to a <b>configuration pass</b>, and each one is a separate choice. These are sanitized excerpts, not my file, but they use the same mechanisms as my file: LabConfig for the three Setup checks, BypassNRO in specialize, and PreventDeviceEncryption in <code>Microsoft-Windows-SecureStartup-FilterDriver</code>. Make your own in Windows System Image Manager and add the <code>xmlns:wcm</code> namespace to the root <code>&lt;unattend&gt;</code> element.</p>
<h3>windowsPE: Setup itself</h3>
[[code:xml_pe]]
<ul>
<li>Accepts the license terms, and sets an <b>en-US</b> display language, <b>he-IL</b> regional formats and a <b>US</b> keyboard. These are three different settings: change them to suit the user.</li>
<li>Asks Setup to skip its TPM, Secure Boot and RAM checks. This only changes what <b>Setup checks</b>. It does not turn Secure Boot on or off: that is a setting in the PC's firmware.</li>
</ul>
<h3>specialize: before OOBE</h3>
[[code:xml_spec]]
<p>Requests the BypassNRO behavior, so OOBE lets you continue without a network. Microsoft has changed this behavior in recent builds, so test it on the exact build you ship.</p>
<h3>oobeSystem: the first start</h3>
[[code:xml_oobe]]
<ul>
<li>Hides several OOBE pages.</li>
<li>Signs in automatically as the local <b>Administrator</b>, with <code>LogonCount</code> 3: after three automatic sign-ins it stops.</li>
<li>Prevents automatic device encryption. Microsoft recommends keeping device encryption on, and describes this setting mainly for PC makers that ship their own encryption. Make this choice on purpose.</li>
</ul>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li><b>Build-dependent.</b> LabConfig is not documented by Microsoft, and BypassNRO has changed between builds. Test each one on the build you ship.</li>
<li><b>Deleting the whole file affects every pass.</b> Without <code>Autounattend.xml</code> you lose the automatic sign-in, and also the language and region choices, the license step, BypassNRO, the encryption setting and the hardware-check settings. On hardware that does not meet the requirements, Setup can then stop.</li>
<li><b>Ineligible devices.</b> Microsoft does not recommend installing Windows 11 on a device that does not meet the minimum requirements. It says such a device is not supported and is not guaranteed to receive updates. See <a href="https://support.microsoft.com/windows/installing-windows-11-on-devices-that-don-t-meet-minimum-system-requirements-0b2dc4a2-5933-4ad4-9c09-ef0a331518f1">Microsoft's article</a>.</li>
</ul></div>
'''),
("lab", "My lab, and tests to run", '''
<div class="callout lab"><b>[[ui:lab]]</b><p>For more than 15 years I have used my lab to practise deployment and to help friends and others set up their computers. I keep the same lab layout in both VMware Workstation and Microsoft Hyper-V: a virtual WDS server deploys over my home network to virtual machines or to physical computers. That is why WDS is in this guide: it shows how I keep a long-serving tool useful.</p></div>
<p>Below is a <b>proposed</b> test list for each new build. It is a checklist to run, not a record of results.</p>
<div class="callout check"><b>[[ui:check]]</b>
<ul>
<li>Setup lists Full, Basic and Vanilla, and installs the one you pick to the disk you pick.</li>
<li>The installation reaches the desktop without questions.</li>
<li>Full and Basic have Office, 7-Zip and Chrome. Vanilla has none of them.</li>
<li>A Preinstalled option installs with no network cable and no Wi-Fi.</li>
<li>The All-in-one option downloads Office and Chrome during setup, and <code>SetupComplete.log</code> shows exit codes.</li>
<li>The USB copy starts on the BIOS and UEFI hardware you have, with Secure Boot on where the PC supports it.</li>
</ul></div>
'''),
("refs", "Microsoft references", '''
<ul>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/dism-image-management-command-line-options-s14?view=windows-11">DISM image management options</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/add-a-custom-script-to-windows-setup?view=windows-11">Add a custom script to Windows Setup (SetupComplete.cmd)</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/boot-windows-to-audit-mode-or-oobe?view=windows-11">Boot Windows to Audit Mode or OOBE</a></li>
<li><a href="https://learn.microsoft.com/windows/deployment/wds-boot-support">WDS boot.wim support</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/install-windows-from-a-usb-flash-drive?view=windows-11">Install Windows from a USB flash drive (FAT32 and split images)</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/oscdimg-command-line-options?view=windows-11">Oscdimg command-line options</a></li>
</ul>
<div class="nextprev"><a class="btn btn-line" href="[[home]]">[[ui:to_home]]</a><a class="btn btn-line" href="[[wds]]">[[ui:to_wds]]</a></div>
'''),
    ],
)

WDS = dict(
    title="WDS capture and troubleshooting - PcNinja technician guide",
    desc="Capture a Sysprepped Windows 11 reference machine with WDS, find out why the capture wizard does not list the Windows volume, and what Microsoft's WDS deprecation means.",
    h1="WDS capture and troubleshooting",
    lede="Step 4 of the technician guide: capture the generalized reference machine with Windows Deployment Services, and what to check when the capture wizard does not show the Windows volume.",
    sections=[
("capture", "Capture the reference machine", '''
<p>The reference machine goes through two PXE boots. For each one I enable only one boot image in WDS:</p>
<ol>
<li><b>Deployment.</b> Only the deployment boot image is enabled. The unattended WDS boot reaches disk and partition selection, where I choose the destination. Setup continues to OOBE, where I enter Audit Mode with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F3</kbd>.</li>
<li><b>Capture.</b> In Audit Mode I first check the Windows partition's GPT attributes in DiskPart and clear them on that verified partition if needed (see <a href="[[guide]]#reference">step 3 of the guide</a>). Then I run Sysprep with OOBE, Generalize and Quit, wait for it to finish, shut the machine down by hand, leave only my prebuilt WDS Capture Image enabled, and the next PXE boot takes the machine directly into the Capture Wizard.</li>
</ol>
<p>In the Capture Wizard:</p>
<ol>
<li>Choose the Windows volume to capture.</li>
<li>Type the image name users will see, for example <code>Windows 11 Pro Full</code>, and a description.</li>
<li>Save the WIM to a network share, in this order:
<ol type="a">
<li>Turn on the option to upload the image to the WDS server, connect, and enter the credentials the wizard asks for.</li>
<li>Only after that connection, set the capture file destination to a writable share on the computer that hosts the VMs, for example <code>\\\\vmhost\\captures\\Win11-Pro-Full.wim</code>.</li>
<li>Turn the WDS upload option off again, check that the share path is still selected, and start the capture.</li>
</ol></li>
</ol>
<div class="callout lab"><b>[[ui:lab]]</b><p>In my capture environment, choosing the network destination before that connection does not work, which is why I connect first. Saving to the share is also faster for me than uploading straight to WDS.</p></div>
<p>The WIM is saved on the host's share, and you can import it into WDS later if you want. It is also the full capture that becomes index 1 (Full) in <a href="[[guide]]#assemble">step 5 of the guide</a>, where the sample calls it <code>capture-full.wim</code>.</p>
'''),
("volume", "The Windows volume is missing", '''
<p>If the wizard still does not list the Windows volume, use the steps below as a fallback, in Audit Mode before Sysprep or in the capture environment if yours offers a command prompt. First find out which of two problems you have:</p>
<div class="tbl"><table>
<thead><tr><th>What diskpart shows</th><th>Likely cause</th><th>What to do</th></tr></thead>
<tbody>
<tr><td><code>list disk</code> does not show the disk</td><td>The capture environment has no driver for the storage controller.</td><td>Add the right storage driver to the capture boot image. Do not change any partition.</td></tr>
<tr><td>The disk and the Windows partition are there, but the partition has no usable drive letter</td><td>The partition exists, but the capture environment does not mount it with a letter.</td><td>Inspect it first (below). Change only the partition you identified as Windows.</td></tr>
</tbody></table></div>
<h3>Inspect before you change anything</h3>
<p>Many WinPE-based images open a command prompt with <kbd>Shift</kbd>+<kbd>F10</kbd>. I have not verified that in my capture image, and it is not part of my procedure. If yours has no command prompt, do this check in Audit Mode before Sysprep.</p>
<p>Open a command prompt and look at the disk, the partition type and its attributes. The text after the arrows is a note, do not type it.</p>
[[code:dp_inspect]]
<p>On a GPT disk, the partition <b>Type</b> tells you what each partition is:</p>
<div class="tbl"><table>
<thead><tr><th>Type GUID</th><th>Partition</th><th>Touch it?</th></tr></thead>
<tbody>
<tr><td><code>ebd0a0a2-b9e5-4433-87c0-68b6b72699c7</code></td><td>Basic data: the Windows partition (and other data partitions)</td><td>Only the one you identified as Windows</td></tr>
<tr><td><code>c12a7328-f81f-11d2-ba4b-00a0c93ec93b</code></td><td>EFI system partition</td><td>No</td></tr>
<tr><td><code>e3c9e316-0b5c-4db8-817d-f92df00215ae</code></td><td>Microsoft reserved (MSR)</td><td>No</td></tr>
<tr><td><code>de94bba4-06d1-4d40-a16a-bfd50179d6ac</code></td><td>Recovery</td><td>No</td></tr>
</tbody></table></div>
<p>Confirm that it is the Windows partition from its size and type, and from <code>list volume</code> (file system NTFS). Then read its attributes in <code>detail partition</code>: <i>Hidden</i>, <i>Required</i>, <i>No default drive letter</i>.</p>
<h3>The fix I use</h3>
<div class="callout lab"><b>[[ui:lab]]</b><p>I make this change in Audit Mode, before Sysprep (<a href="[[guide]]#reference">step 3 of the guide</a>): on the identified Windows partition I clear its GPT attributes. On one machine that was disk 0, partition 3. That is an example, not a number to copy.</p></div>
[[code:dp_fix]]
<p>If you make the change in the capture environment instead, also give the partition a drive letter, then go <b>Back</b> and <b>Next</b> in the wizard so it scans the volumes again.</p>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li>Never copy a partition number from a guide. Select the disk and partition you identified on <b>this</b> machine, and check <code>detail partition</code> again before you change it.</li>
<li>Leave the EFI, MSR and Recovery partitions alone. Changing them can stop the machine from booting or break Windows Recovery.</li>
<li>On an MBR disk (a Legacy BIOS reference machine) there are no GPT attributes. Check <code>list volume</code> and only assign a letter.</li>
</ul></div>
'''),
("layout", "Partition layout on the reference disk", '''
<p>My lab mixes machines and boot images from several Windows generations, and sometimes a reference disk has a layout I did not expect. Keep two things apart:</p>
<ul>
<li><b>What the capture keeps.</b> The wizard writes a volume WIM: the files of the one Windows volume you select. It does not store the disk's partition table.</li>
<li><b>What belongs to the reference disk.</b> Partition numbers, partition order and GPT attributes are properties of that disk. They are not inside the WIM.</li>
</ul>
<p>The layout still matters in two places: when you identify the right volume during capture (see above), and when the target disk is prepared to boot. On the target, Windows Setup creates new partitions (or your own script does, with BCDBoot, if you apply the WIM another way), so the reference disk's numbering does not carry over.</p>
<div class="callout warn"><b>[[ui:warn]]</b><p>I have no observed example that ties a particular layout or attribute to a particular boot image, so this guide does not claim one. Identify the Windows partition on each machine by its type, size and file system.</p></div>
'''),
("status", "WDS today: what Microsoft supports", '''
<p>WDS is old, and Microsoft is retiring it step by step. What Microsoft's <a href="https://learn.microsoft.com/windows/deployment/wds-boot-support">WDS boot support page</a> says today:</p>
<ul>
<li><b>Deprecated.</b> WDS is deprecated beginning with the Windows Server version after Windows Server 2025. That includes the role, its tools and its PXE boot.</li>
<li><b>Windows 11 setup in WDS mode is blocked.</b> This part of Microsoft's support matrix is about one workflow: booting <code>boot.wim</code> from installation media and running Windows Setup in WDS mode. That is not supported for Windows 11, so an end-to-end Windows 11 deployment with WDS alone is not possible.</li>
<li><b>PXE boot of custom boot images still works.</b> Microsoft says the change does not affect PXE booting devices with custom boot images.</li>
<li><b>Hands-free deployment.</b> Since the April 2026 release, WDS no longer supports hands-free deployment by default. Microsoft links its hardening guidance from the same page.</li>
</ul>
<p>The matrix does not cover capture images, so I do not use it to judge the capture step. Below is my usual lab configuration. On the deployment side, Microsoft's page lists both deploying Windows 11 with a <code>boot.wim</code> in WDS mode and using <code>boot.wim</code> on WDS running Windows Server 2025 as not supported. So this table describes what I use in my lab, not a configuration Microsoft supports.</p>
<h3>Boot images in my lab</h3>
<div class="tbl"><table>
<tbody>
<tr><td>Boot image sources I use regularly (confirmed)</td><td>From Windows Server 2022, earlier Windows 11 releases, or Windows 10</td></tr>
<tr><td>WDS server operating system</td><td>Windows Server 2025 (my usual lab configuration)</td></tr>
<tr><td>Deployment boot image (reaches disk selection)</td><td>Usually <code>boot.wim</code> from Windows Server 2022 installation media</td></tr>
<tr><td>Capture Image</td><td>Created from that same Windows Server 2022 <code>boot.wim</code>, as a separate WDS entry. After Sysprep only the Capture Image is enabled for the next PXE boot.</td></tr>
<tr><td>Exact build and patch numbers</td><td>Not specified</td></tr>
</tbody></table></div>
<div class="nextprev"><a class="btn btn-line" href="[[guide]]">[[ui:to_guide]]</a><a class="btn btn-line" href="[[home]]">[[ui:to_home]]</a></div>
'''),
    ],
)
