"""Guía técnica, español. Mismos marcadores que guide_en.py."""

UI = dict(
    crumb_home="ISOs de Windows", crumb_guide="Guía técnica", toc="En esta página",
    legend_lab="De mi laboratorio: lo que hago de verdad", legend_ex="Ejemplo: una muestra para adaptar",
    lab="De mi laboratorio", warn="Comprueba esto", check="Verificar",
    to_wds="Captura con WDS y solución de problemas", to_guide="Volver a la guía técnica", to_home="Volver a las descargas",
    nav_guide="Guía técnica",
)

GUIDE = dict(
    title="Cómo creo los medios de instalación de Windows 11 - Guía técnica de PcNinja",
    desc="Paso a paso: exportar Windows 11 Pro con DISM, añadir programas con SetupComplete.cmd, Sysprep y captura con WDS, un WIM de tres índices, imágenes divididas para FAT32 y una ISO BIOS/UEFI con Oscdimg.",
    h1="Cómo creo los medios de instalación de Windows 11",
    lede="El proceso completo detrás de las ISOs de PcNinja, escrito para técnicos. Cambia los programas por los tuyos y podrás repetir cada paso con las herramientas de Microsoft: DISM, Sysprep, WDS y Oscdimg.",
    sections=[
("about", "Antes de empezar", '''
<p>Esta guía sigue el orden en que trabajo: una imagen Pro limpia, después la imagen All-in-one (AIO) con programas, y después la imagen Preinstalada 3 en 1, que parte de la AIO. Los comandos son ejemplos con nombres y rutas neutros. Cambia las rutas, los nombres de imagen y los programas por los tuyos.</p>
<div class="legend"><span class="lab">[[ui:legend_lab]]</span><span class="ex">[[ui:legend_ex]]</span></div>
<h3>Qué necesitas</h3>
<ul>
<li>El medio de instalación oficial de Windows 11 <b>en-US</b> de Microsoft (una ISO).</li>
<li>Un PC técnico con Windows, PowerShell con permisos de administrador y las <b>Deployment Tools</b> del Windows ADK (DISM y Oscdimg).</li>
<li>Un equipo de referencia. Una máquina virtual sirve.</li>
<li>Un servidor WDS con una imagen de arranque de despliegue y una imagen de captura, solo para la versión Preinstalada (ver <a href="[[wds]]">Captura con WDS y solución de problemas</a>).</li>
<li>Tus instaladores y tu propio archivo de respuesta, sin contraseñas ni claves reales.</li>
</ul>
<p>Todos los ejemplos usan estas variables, así que solo cambias una línea:</p>
[[code:vars]]
'''),
("export", "1. Exportar solo Pro", '''
<span class="step">Paso 1</span>
<p>Cada versión parte del medio oficial en-US de Microsoft. Monta la ISO, mira las imágenes dentro de <code>sources\\install.wim</code> (algunos medios traen <code>install.esd</code>), busca <b>Windows 11 Pro</b> por su nombre y exporta solo ese índice a un WIM de trabajo nuevo.</p>
[[code:export]]
<p>Después comprueba el resultado:</p>
[[code:verify_export]]
<p>El archivo nuevo tiene una sola imagen, así que Pro es ahora el índice 1. Es normal: al exportar, la imagen recibe un índice nuevo en el archivo nuevo, sea cual sea su número en el archivo de Microsoft. No toques <code>pro.wim</code>: más adelante será la opción Vanilla.</p>
'''),
("aio", "2. Crear la imagen All-in-one", '''
<span class="step">Paso 2</span>
<p><b>Crea primero la AIO. Es la base para preparar la imagen Preinstalada 3 en 1.</b> Para las imágenes que llevan programas (Completa y Básica), monta una copia del WIM de Pro y copia los archivos directamente en <code>Windows\\Setup\\Scripts</code> dentro del punto de montaje:</p>
[[code:tree]]
[[code:mount_copy]]
<p><code>/Commit</code> guarda los cambios en el archivo WIM y lo desmonta. Desmonta siempre antes de copiar, dividir o añadir al WIM. Un WIM que sigue montado, o un montaje que quedó abierto tras un fallo, da errores después. <code>dism /Get-MountedWimInfo</code> muestra los montajes abiertos y <code>dism /Cleanup-Wim</code> elimina los dañados.</p>
<h3>SetupComplete.cmd</h3>
<p>Windows Setup busca <code>%WINDIR%\\Setup\\Scripts\\SetupComplete.cmd</code> al final de la instalación y lo ejecuta. Mi script se sitúa en su propia carpeta con <code>cd /d "%~dp0"</code>, así los nombres de los instaladores que están a su lado funcionan como rutas relativas. Luego inicia cada instalador y espera a que termine antes de iniciar el siguiente: 7-Zip desde el archivo local, Office con la Office Deployment Tool y el XML que está a su lado, y después Chrome.</p>
[[code:setupcomplete]]
[[code:odt_xml]]
<div class="callout lab"><b>[[ui:lab]]</b><p>En mi AIO, Office y Chrome se descargan durante la instalación, por eso la ISO All-in-one necesita internet. 7-Zip se instala desde el archivo local. Completa y Básica tienen los <b>mismos programas</b>: Office, 7-Zip y Chrome. Vanilla es Pro sin ellos.</p></div>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li><b>Parámetros.</b> <code>/S</code> para el instalador de 7-Zip y <code>setup.exe /configure archivo.xml</code> para la Office Deployment Tool están documentados por sus fabricantes. Para el descargador ChromeSetup uso <code>/silent /install</code>. Se usa mucho, pero no es el método empresarial documentado por Google (ese es el MSI). Prueba cada parámetro con la versión exacta del instalador que incluyes.</li>
<li><b>Contexto.</b> El script se ejecuta como <b>SYSTEM</b>, antes de que nadie inicie sesión. Usa instaladores que permitan instalar para todo el equipo, y recuerda que un paso con descarga necesita red en ese momento.</li>
<li><b>Esperar.</b> <code>start /wait</code> espera al proceso que inicia. Si un instalador pasa el trabajo a un proceso hijo y termina, el siguiente puede empezar antes de tiempo. Revisa el registro.</li>
<li><b>Sin errores ni reinicios.</b> Setup no revisa los códigos de salida del script, y Microsoft advierte que no se debe reiniciar el equipo desde SetupComplete.cmd.</li>
<li><b>Claves OEM.</b> Microsoft documenta que SetupComplete.cmd se desactiva cuando se usa una clave de producto OEM, salvo en las ediciones Enterprise y en Windows Server.</li>
</ul></div>
<h3>Cambiar un programa</h3>
<ol>
<li>Pon el instalador nuevo en tu carpeta <code>$Apps</code> y quita el antiguo.</li>
<li>Cambia su línea en SetupComplete.cmd: nombre del archivo y parámetros silenciosos. Mantén <code>start "" /wait</code>.</li>
<li>Instálalo una vez a mano, como SYSTEM si puedes, para confirmar los parámetros y el código de salida.</li>
<li>Vuelve a crear la AIO desde una copia nueva de <code>pro.wim</code>, para que no queden archivos antiguos en la imagen.</li>
</ol>
'''),
("reference", "3. Preparar la imagen Preinstalada", '''
<span class="step">Paso 3</span>
<p>La imagen Preinstalada se crea instalando la AIO en un equipo de referencia. Cuando el usuario final instala, la imagen Preinstalada que elige ya contiene sus programas, así que se instala y funciona sin internet.</p>
<ol>
<li><b>Instala la AIO en el equipo de referencia por PXE.</b> En WDS habilito solo la imagen de arranque de despliegue. El arranque desatendido de WDS llega hasta la selección de disco y partición, donde elijo el destino. Después la instalación continúa hasta OOBE.</li>
<li><b>En OOBE pulsa <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F3</kbd>.</b> Windows se reinicia en modo auditoría (Audit Mode), con la sesión del Administrador integrado y la herramienta de preparación del sistema abierta.</li>
<li><b>Revísala antes de Sysprep.</b> En modo auditoría verifico la instalación preparada: los programas de SetupComplete.cmd están instalados y se abren, y el registro (<code>%WINDIR%\\Logs\\SetupComplete.log</code> en el ejemplo) muestra sus códigos de salida. También borro cachés y compruebo si quedan cuentas o perfiles de la instalación. Si la cuenta de instalación <code>defaultuser0</code> sigue ahí, quito esa cuenta y los archivos de su perfil antes de Sysprep y de la captura. Conserva la plantilla del perfil predeterminado de Windows, <code>C:\\Users\\Default</code>, y todas las cuentas integradas.</li>
<li><b>Revisa la partición de Windows, todavía en modo auditoría y antes de Sysprep.</b> En DiskPart, identifica la partición de Windows y examina sus atributos GPT. Cuando hace falta, borro los atributos de esa partición verificada, para que el asistente de captura vea el volumen. Los números de disco y de partición dependen del equipo, y el texto después de las flechas es una nota: no lo escribas. No toques las particiones EFI, MSR y de recuperación.</li>
</ol>
[[code:dp_ready]]
<ol start="5">
<li><b>Ejecuta Sysprep con OOBE, Generalize y Quit.</b> En la herramienta de preparación del sistema elige <i>Enter System Out-of-Box Experience (OOBE)</i>, marca <i>Generalize</i> y en <i>Shutdown Options</i> elige <i>Quit</i>. El comando de abajo hace lo mismo. Espera a que Sysprep termine correctamente y después apaga a mano.</li>
</ol>
[[code:sysprep]]
<ol start="6">
<li><b>Captura por PXE.</b> Con el equipo apagado, dejo habilitada solo mi imagen de captura de WDS ya preparada y arranco por PXE directamente en el asistente de captura. El Windows generalizado no debe iniciarse desde el disco local entre medias: un inicio normal ejecuta la fase specialize y OOBE, y la imagen deja de estar generalizada. La página siguiente explica la captura.</li>
</ol>
<div class="callout lab"><b>[[ui:lab]]</b><p>En mis builds, cuando reviso en modo auditoría, los scripts de instalación ya no están en <code>%WINDIR%\\Setup\\Scripts</code>, sin ningún paso manual para quitarlos.</p></div>
<div class="callout warn"><b>[[ui:warn]]</b><p>La <a href="https://learn.microsoft.com/es-es/windows-hardware/manufacture/desktop/add-a-custom-script-to-windows-setup?view=windows-11">documentación de Microsoft sobre SetupComplete</a> explica cómo se ejecuta el script y dónde lo registra Setup. No promete que se borren un script personalizado ni los instaladores que están a su lado. Antes de capturar, mira <code>%WINDIR%\\Setup\\Scripts</code> en tu propio equipo de referencia: lo que quede ahí entra en la imagen Preinstalada, y Windows Setup ejecuta el SetupComplete.cmd que encuentre al final de la siguiente instalación.</p></div>
'''),
("capture", "4. Capturar con WDS", '''
<span class="step">Paso 4</span>
<p>WDS captura el volumen de Windows generalizado del equipo de referencia en un WIM. Ese WIM es la opción <b>Completa</b> de la ISO Preinstalada. Escribe un nombre de imagen claro en el asistente de captura, por ejemplo <code>Windows 11 Pro Full</code>: es el nombre que verán los usuarios en la instalación.</p>
<p>La captura es un WIM de volumen: guarda los archivos del volumen de Windows que eliges, no la tabla de particiones del disco. Si el asistente no muestra el volumen de Windows, la solución depende de la causa, y un comando de disco equivocado puede dañar las particiones que el equipo necesita para arrancar. Tiene su propia página: <a href="[[wds]]">Captura con WDS y solución de problemas</a>, que incluye <a href="[[wds]]#layout">el esquema de particiones del disco de referencia</a>.</p>
'''),
("assemble", "5. Montar el WIM de tres índices", '''
<span class="step">Paso 5</span>
<p>El orden importa, porque el número de índice es el número de opción en la instalación. Este ejemplo sigue una de mis builds Preinstaladas 3 en 1:</p>
<ol>
<li>Copia la <b>captura completa de WDS</b> como WIM de trabajo combinado. Ya aporta el <b>índice 1 (Completa)</b>.</li>
<li>Añade la carpeta de la <b>Básica preparada</b> como <b>índice 2</b>.</li>
<li>Añade la carpeta de <b>Vanilla limpia</b> como <b>índice 3</b>.</li>
</ol>
[[code:assemble]]
<p><code>/ImageFile</code> es el <b>archivo</b> WIM en el que escribe DISM. <code>/CaptureDir</code> es una <b>carpeta</b> con archivos de Windows, aquí una imagen montada. Para añadir desde un archivo WIM primero lo montas, como arriba. Da a cada índice un nombre legible y después verifica los tres:</p>
[[code:verify_3]]
<div class="callout lab"><b>[[ui:lab]]</b><p>Cambio el orden entre builds a propósito, como un pequeño huevo de pascua: a veces la opción limpia va primero y la más personalizada al final, y a veces al revés. No des por hecho el número de índice de ninguna imagen de PcNinja, tampoco de la All-in-one. Lista las imágenes con <code>dism /Get-WimInfo</code>, busca la opción por su <b>nombre</b> y solo entonces usa su índice.</p></div>
'''),
("split", "6. Dividir antes de crear la ISO", '''
<span class="step">Paso 6</span>
<p>Conserva <code>3in1.wim</code> como original editable. La ISO recibe copias divididas: <code>install.swm</code>, <code>install2.swm</code>, etc., todas juntas en la carpeta <code>sources</code> del árbol del medio, en lugar de <code>install.wim</code>. Windows Setup las lee como una sola imagen.</p>
[[code:split]]
<ul>
<li><b>3800 MB es el tamaño de ejemplo de Microsoft</b>, no una regla. Una parte puede quedar más grande de lo pedido si dentro de la imagen hay un archivo grande, así que comprueba los tamaños reales. FAT32 no puede guardar un archivo de 4 GiB o más.</li>
<li><b>El número de partes no tiene nada que ver con las tres opciones.</b> Solo depende del tamaño del WIM. Los tres índices quedan repartidos entre las partes.</li>
<li><b>Por qué importa para USB.</b> Si ningún archivo supera el límite, puedes copiar el medio extraído a una memoria USB con formato FAT32. El firmware UEFI lee FAT32 directamente, y Microsoft documenta FAT32 para unidades que arrancan tanto equipos BIOS como UEFI (para BIOS la partición también debe estar activa).</li>
<li><b>Secure Boot es una comprobación aparte.</b> Revisa la firma del cargador de arranque que inicia el firmware (los archivos <code>.efi</code> del medio de Microsoft), no el sistema de archivos ni tu WIM. Tus cambios dentro del WIM no modifican los archivos de arranque firmados.</li>
</ul>
'''),
("iso", "7. Crear la ISO con Oscdimg", '''
<span class="step">Paso 7</span>
<p>Pon tu archivo de respuesta en la raíz del árbol del medio como <code>Autounattend.xml</code> y crea la ISO con <b>Oscdimg</b> del Windows ADK. Uso <code>-m -o -u2 -udfver102</code> y dos entradas de arranque El Torito: BIOS con <code>etfsboot.com</code> y UEFI con <code>efisys.bin</code>.</p>
[[code:oscdimg]]
<ul>
<li><code>-m</code> ignora el límite de tamaño de la imagen, <code>-o</code> guarda una sola vez los archivos duplicados, <code>-u2</code> escribe solo el sistema de archivos UDF y <code>-udfver102</code> usa UDF 1.02.</li>
<li><code>-bootdata:2</code> indica dos entradas. <code>p0</code> es BIOS, <code>pEF</code> es UEFI, <code>e</code> desactiva la emulación de disquete y <code>b</code> es el archivo de arranque.</li>
<li>Igual que mi propio comando, el ejemplo toma los dos archivos de arranque de la carpeta <code>amd64\\Oscdimg</code> del ADK, junto a oscdimg.exe.</li>
<li><b>Espacios.</b> La ruta predeterminada del ADK tiene espacios, y la página de Oscdimg de Microsoft dice que no se usen espacios en las opciones de arranque. El ejemplo pone comillas alrededor de cada ruta, como se escribiría en cmd, y pasa la línea completa a oscdimg.exe sin cambios. <b>Probé esta forma en PowerShell con un árbol de medio mínimo de prueba</b>, también con espacios en las rutas de origen y de salida: Oscdimg 2.56 devolvió 0 y creó la ISO. Esa prueba no cubrió una ISO de instalación completa, el arranque ni un despliegue. Si Oscdimg la rechaza en tu equipo, copia los dos archivos de arranque a una carpeta sin espacios y apunta <code>$Etfs</code> y <code>$Efi</code> a ella.</li>
<li><code>efisys.bin</code> pide "pulsar cualquier tecla" antes de arrancar desde el DVD o la ISO. <code>efisys_noprompt.bin</code> no lo pide.</li>
</ul>
<div class="callout lab"><b>[[ui:lab]]</b><p>Cuando un usuario arranca el medio terminado, elige la imagen (Completa, Básica o Vanilla) y el disco de destino. Después la instalación sigue sola hasta el escritorio.</p></div>
'''),
("answer", "El archivo de respuesta, fase por fase", '''
<p>Windows Setup lee automáticamente el <code>Autounattend.xml</code> que está en la raíz del medio. Cada ajuste pertenece a una <b>fase de configuración</b> (configuration pass), y cada uno es una decisión aparte. Son extractos depurados, no mi archivo, pero usan los mismos mecanismos que mi archivo: LabConfig para las tres comprobaciones de Setup, BypassNRO en specialize y PreventDeviceEncryption en <code>Microsoft-Windows-SecureStartup-FilterDriver</code>. Crea el tuyo con Windows System Image Manager y añade el espacio de nombres <code>xmlns:wcm</code> al elemento raíz <code>&lt;unattend&gt;</code>.</p>
<h3>windowsPE: la propia instalación</h3>
[[code:xml_pe]]
<ul>
<li>Acepta la licencia y fija el idioma de pantalla <b>en-US</b>, el formato regional <b>he-IL</b> y el teclado <b>US</b>. Son tres ajustes distintos: cámbialos según el usuario.</li>
<li>Pide a Setup que omita sus comprobaciones de TPM, Secure Boot y RAM. Esto solo cambia lo que <b>comprueba Setup</b>. No activa ni desactiva Secure Boot: eso es un ajuste del firmware del equipo.</li>
</ul>
<h3>specialize: antes de OOBE</h3>
[[code:xml_spec]]
<p>Pide el comportamiento BypassNRO, para que OOBE permita seguir sin red. Microsoft ha cambiado este comportamiento en versiones recientes, así que pruébalo en la versión exacta que publicas.</p>
<h3>oobeSystem: el primer inicio</h3>
[[code:xml_oobe]]
<ul>
<li>Oculta varias páginas de OOBE.</li>
<li>Inicia sesión automáticamente como <b>Administrador</b> local, con <code>LogonCount</code> 3: después de tres inicios automáticos se detiene.</li>
<li>Evita el cifrado automático del dispositivo. Microsoft recomienda mantenerlo activado y describe este ajuste sobre todo para fabricantes que incluyen su propio cifrado. Toma esta decisión a conciencia.</li>
</ul>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li><b>Depende de la versión.</b> LabConfig no está documentado por Microsoft, y BypassNRO ha cambiado entre versiones. Prueba cada uno en la versión que publicas.</li>
<li><b>Borrar el archivo entero afecta a todas las fases.</b> Sin <code>Autounattend.xml</code> pierdes el inicio de sesión automático, y también el idioma y la región, el paso de la licencia, BypassNRO, el ajuste de cifrado y los ajustes de comprobación de hardware. En un equipo que no cumple los requisitos, Setup puede detenerse.</li>
<li><b>Equipos no aptos.</b> Microsoft no recomienda instalar Windows 11 en un equipo que no cumple los requisitos mínimos. Dice que ese equipo no tiene soporte y que no tiene garantizadas las actualizaciones. Consulta <a href="https://support.microsoft.com/es-es/windows/installing-windows-11-on-devices-that-don-t-meet-minimum-system-requirements-0b2dc4a2-5933-4ad4-9c09-ef0a331518f1">el artículo de Microsoft</a>.</li>
</ul></div>
'''),
("lab", "Mi laboratorio y pruebas a realizar", '''
<div class="callout lab"><b>[[ui:lab]]</b><p>Desde hace más de 15 años uso mi laboratorio para practicar despliegues y para ayudar a amigos y a otras personas a preparar sus equipos. Mantengo la misma topología en VMware Workstation y en Microsoft Hyper-V: un servidor WDS virtual despliega por mi red doméstica a máquinas virtuales o a equipos físicos. Por eso WDS está en esta guía: muestra cómo mantengo útil una herramienta veterana.</p></div>
<p>Abajo hay una lista de pruebas <b>propuesta</b> para cada versión nueva. Es una lista para ejecutar, no un registro de resultados.</p>
<div class="callout check"><b>[[ui:check]]</b>
<ul>
<li>La instalación muestra Completa, Básica y Vanilla, e instala la que eliges en el disco que eliges.</li>
<li>La instalación llega al escritorio sin preguntas.</li>
<li>Completa y Básica tienen Office, 7-Zip y Chrome. Vanilla no tiene ninguno.</li>
<li>Una opción Preinstalada se instala sin cable de red y sin Wi-Fi.</li>
<li>La opción All-in-one descarga Office y Chrome durante la instalación, y <code>SetupComplete.log</code> muestra los códigos de salida.</li>
<li>La copia en USB arranca en el hardware BIOS y UEFI que tengas, con Secure Boot activado donde el equipo lo admita.</li>
</ul></div>
'''),
("refs", "Referencias de Microsoft", '''
<ul>
<li><a href="https://learn.microsoft.com/es-es/windows-hardware/manufacture/desktop/dism-image-management-command-line-options-s14?view=windows-11">Opciones de administración de imágenes de DISM</a></li>
<li><a href="https://learn.microsoft.com/es-es/windows-hardware/manufacture/desktop/add-a-custom-script-to-windows-setup?view=windows-11">Agregar un script personalizado a Windows Setup (SetupComplete.cmd)</a></li>
<li><a href="https://learn.microsoft.com/es-es/windows-hardware/manufacture/desktop/boot-windows-to-audit-mode-or-oobe?view=windows-11">Arrancar Windows en modo auditoría u OOBE</a></li>
<li><a href="https://learn.microsoft.com/es-es/windows/deployment/wds-boot-support">Compatibilidad de boot.wim con WDS</a></li>
<li><a href="https://learn.microsoft.com/es-es/windows-hardware/manufacture/desktop/install-windows-from-a-usb-flash-drive?view=windows-11">Instalar Windows desde una unidad USB (FAT32 e imágenes divididas)</a></li>
<li><a href="https://learn.microsoft.com/es-es/windows-hardware/manufacture/desktop/oscdimg-command-line-options?view=windows-11">Opciones de línea de comandos de Oscdimg</a></li>
</ul>
<div class="nextprev"><a class="btn btn-line" href="[[home]]">[[ui:to_home]]</a><a class="btn btn-line" href="[[wds]]">[[ui:to_wds]]</a></div>
'''),
    ],
)

WDS = dict(
    title="Captura con WDS y solución de problemas - Guía técnica de PcNinja",
    desc="Capturar con WDS un equipo de referencia con Windows 11 tras Sysprep, averiguar por qué el asistente no muestra el volumen de Windows y qué significa la retirada de WDS por parte de Microsoft.",
    h1="Captura con WDS y solución de problemas",
    lede="Paso 4 de la guía técnica: capturar el equipo de referencia generalizado con Windows Deployment Services, y qué revisar cuando el asistente de captura no muestra el volumen de Windows.",
    sections=[
("capture", "Capturar el equipo de referencia", '''
<p>El equipo de referencia pasa por dos arranques PXE. Para cada uno habilito solo una imagen de arranque en WDS:</p>
<ol>
<li><b>Despliegue.</b> Solo está habilitada la imagen de arranque de despliegue. El arranque desatendido de WDS llega a la selección de disco y partición, donde elijo el destino. La instalación continúa hasta OOBE, donde entro en modo auditoría con <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F3</kbd>.</li>
<li><b>Captura.</b> En modo auditoría reviso primero en DiskPart los atributos GPT de la partición de Windows y, si hace falta, los borro en esa partición verificada (ver <a href="[[guide]]#reference">el paso 3 de la guía</a>). Después ejecuto Sysprep con OOBE, Generalize y Quit, espero a que termine, apago el equipo a mano, dejo habilitada solo mi imagen de captura de WDS ya preparada, y el siguiente arranque PXE lleva el equipo directamente al asistente de captura.</li>
</ol>
<p>En el asistente de captura:</p>
<ol>
<li>Elige el volumen de Windows que vas a capturar.</li>
<li>Escribe el nombre de imagen que verán los usuarios, por ejemplo <code>Windows 11 Pro Full</code>, y una descripción.</li>
<li>Guarda el WIM en una carpeta compartida de red, en este orden:
<ol type="a">
<li>Activa la opción de subir la imagen al servidor WDS, conéctate y escribe las credenciales que pide el asistente.</li>
<li>Solo después de esa conexión, elige como destino del archivo de captura una carpeta compartida con permiso de escritura en el equipo que aloja las máquinas virtuales, por ejemplo <code>\\\\vmhost\\captures\\Win11-Pro-Full.wim</code>.</li>
<li>Vuelve a desactivar la opción de subida a WDS, comprueba que la ruta de la carpeta compartida sigue seleccionada y empieza la captura.</li>
</ol></li>
</ol>
<div class="callout lab"><b>[[ui:lab]]</b><p>En mi entorno de captura, elegir el destino de red antes de esa conexión no funciona; por eso me conecto primero. Además, para mí guardar en la carpeta compartida es más rápido que subir directamente a WDS.</p></div>
<p>El WIM queda guardado en la carpeta compartida del equipo anfitrión, y puedes importarlo a WDS más tarde si quieres. También es la captura completa que será el índice 1 (Completa) en <a href="[[guide]]#assemble">el paso 5 de la guía</a>, donde el ejemplo la llama <code>capture-full.wim</code>.</p>
'''),
("volume", "No aparece el volumen de Windows", '''
<p>Si el asistente sigue sin mostrar el volumen de Windows, usa como alternativa los pasos de abajo, en modo auditoría antes de Sysprep o en el entorno de captura si el tuyo ofrece un símbolo del sistema. Averigua primero cuál de estos dos problemas tienes:</p>
<div class="tbl"><table>
<thead><tr><th>Lo que muestra diskpart</th><th>Causa probable</th><th>Qué hacer</th></tr></thead>
<tbody>
<tr><td><code>list disk</code> no muestra el disco</td><td>El entorno de captura no tiene controlador para la controladora de almacenamiento.</td><td>Añade el controlador de almacenamiento correcto a la imagen de arranque de captura. No cambies ninguna partición.</td></tr>
<tr><td>El disco y la partición de Windows están, pero la partición no tiene una letra de unidad utilizable</td><td>La partición existe, pero el entorno de captura no la monta con letra.</td><td>Examínala primero (abajo). Cambia solo la partición que identificaste como Windows.</td></tr>
</tbody></table></div>
<h3>Examina antes de cambiar nada</h3>
<p>Muchas imágenes basadas en WinPE abren un símbolo del sistema con <kbd>Shift</kbd>+<kbd>F10</kbd>. No lo he comprobado en mi imagen de captura y no forma parte de mi procedimiento. Si la tuya no tiene símbolo del sistema, haz esta revisión en modo auditoría antes de Sysprep.</p>
<p>Abre un símbolo del sistema y mira el disco, el tipo de partición y sus atributos. El texto después de las flechas es una nota: no lo escribas.</p>
[[code:dp_inspect]]
<p>En un disco GPT, el <b>Type</b> de la partición indica qué es cada una:</p>
<div class="tbl"><table>
<thead><tr><th>GUID de tipo</th><th>Partición</th><th>¿Tocarla?</th></tr></thead>
<tbody>
<tr><td><code>ebd0a0a2-b9e5-4433-87c0-68b6b72699c7</code></td><td>Datos básicos: la partición de Windows (y otras de datos)</td><td>Solo la que identificaste como Windows</td></tr>
<tr><td><code>c12a7328-f81f-11d2-ba4b-00a0c93ec93b</code></td><td>Partición de sistema EFI</td><td>No</td></tr>
<tr><td><code>e3c9e316-0b5c-4db8-817d-f92df00215ae</code></td><td>Reservada de Microsoft (MSR)</td><td>No</td></tr>
<tr><td><code>de94bba4-06d1-4d40-a16a-bfd50179d6ac</code></td><td>Recuperación</td><td>No</td></tr>
</tbody></table></div>
<p>Confirma que es la partición de Windows por su tamaño y su tipo, y con <code>list volume</code> (sistema de archivos NTFS). Después lee sus atributos en <code>detail partition</code>: <i>Hidden</i>, <i>Required</i>, <i>No default drive letter</i>.</p>
<h3>La solución que uso</h3>
<div class="callout lab"><b>[[ui:lab]]</b><p>Hago este cambio en modo auditoría, antes de Sysprep (<a href="[[guide]]#reference">el paso 3 de la guía</a>): en la partición de Windows identificada borro sus atributos GPT. En un equipo fue el disco 0, partición 3. Es un ejemplo, no un número para copiar.</p></div>
[[code:dp_fix]]
<p>Si haces el cambio en el entorno de captura, asigna además una letra de unidad a la partición y pulsa <b>Atrás</b> y luego <b>Siguiente</b> en el asistente para que vuelva a buscar los volúmenes.</p>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li>Nunca copies un número de partición de una guía. Selecciona el disco y la partición que identificaste en <b>este</b> equipo, y vuelve a revisar <code>detail partition</code> antes de cambiarla.</li>
<li>No toques las particiones EFI, MSR y de recuperación. Cambiarlas puede impedir que el equipo arranque o romper la recuperación de Windows.</li>
<li>En un disco MBR (un equipo de referencia con Legacy BIOS) no hay atributos GPT. Revisa <code>list volume</code> y solo asigna una letra.</li>
</ul></div>
'''),
("layout", "Esquema de particiones del disco de referencia", '''
<p>Mi laboratorio mezcla equipos e imágenes de arranque de varias generaciones de Windows, y a veces un disco de referencia tiene un esquema que no esperaba. Separa dos cosas:</p>
<ul>
<li><b>Lo que guarda la captura.</b> El asistente escribe un WIM de volumen: los archivos del único volumen de Windows que eliges. No guarda la tabla de particiones del disco.</li>
<li><b>Lo que pertenece al disco de referencia.</b> Los números de partición, el orden de las particiones y los atributos GPT son propiedades de ese disco. No están dentro del WIM.</li>
</ul>
<p>Aun así, el esquema importa en dos momentos: al identificar el volumen correcto durante la captura (ver arriba) y al preparar el disco de destino para que arranque. En el destino, Windows Setup crea particiones nuevas (o las crea tu propio script, con BCDBoot, si aplicas el WIM de otra forma), así que la numeración del disco de referencia no se traslada.</p>
<div class="callout warn"><b>[[ui:warn]]</b><p>No tengo ningún caso observado que relacione un esquema o un atributo concreto con una imagen de arranque concreta, así que esta guía no lo afirma. Identifica la partición de Windows en cada equipo por su tipo, su tamaño y su sistema de archivos.</p></div>
'''),
("status", "WDS hoy: qué admite Microsoft", '''
<p>WDS es antiguo y Microsoft lo está retirando paso a paso. Lo que dice hoy la <a href="https://learn.microsoft.com/es-es/windows/deployment/wds-boot-support">página de Microsoft sobre WDS y boot.wim</a>:</p>
<ul>
<li><b>En desuso.</b> WDS queda en desuso a partir de la versión de Windows Server posterior a Windows Server 2025. Incluye el rol, sus herramientas y su arranque PXE.</li>
<li><b>La instalación de Windows 11 en modo WDS está bloqueada.</b> Esta parte de la tabla de soporte de Microsoft trata de un solo flujo: arrancar el <code>boot.wim</code> del medio de instalación y ejecutar Windows Setup en modo WDS. Eso no está admitido para Windows 11, así que no se puede hacer un despliegue completo de Windows 11 solo con WDS.</li>
<li><b>El arranque PXE de imágenes de arranque personalizadas sigue funcionando.</b> Microsoft dice que el cambio no afecta al arranque PXE con imágenes de arranque personalizadas.</li>
<li><b>Despliegue sin intervención.</b> Desde la versión de abril de 2026, WDS ya no admite por defecto el despliegue sin intervención (hands-free). Microsoft enlaza su guía de refuerzo desde la misma página.</li>
</ul>
<p>La tabla no trata las imágenes de captura, así que no la uso para valorar el paso de captura. Abajo está la configuración habitual de mi laboratorio. En la parte del despliegue, la página de Microsoft indica como no admitidos tanto desplegar Windows 11 con un <code>boot.wim</code> en modo WDS como usar <code>boot.wim</code> en WDS sobre Windows Server 2025. Así que esta tabla describe lo que uso en mi laboratorio, no una configuración que Microsoft admita.</p>
<h3>Imágenes de arranque en mi laboratorio</h3>
<div class="tbl"><table>
<tbody>
<tr><td>Orígenes de las imágenes de arranque que uso habitualmente (confirmado)</td><td>De Windows Server 2022, de versiones anteriores de Windows 11 o de Windows 10</td></tr>
<tr><td>Sistema operativo del servidor WDS</td><td>Windows Server 2025 (la configuración habitual de mi laboratorio)</td></tr>
<tr><td>Imagen de arranque de despliegue (llega a la selección de disco)</td><td>Normalmente el <code>boot.wim</code> del medio de instalación de Windows Server 2022</td></tr>
<tr><td>Imagen de captura</td><td>Creada a partir de ese mismo <code>boot.wim</code> de Windows Server 2022, como entrada aparte en WDS. Después de Sysprep solo queda habilitada la imagen de captura para el siguiente arranque PXE.</td></tr>
<tr><td>Números exactos de build y de parche</td><td>Sin especificar</td></tr>
</tbody></table></div>
<div class="nextprev"><a class="btn btn-line" href="[[guide]]">[[ui:to_guide]]</a><a class="btn btn-line" href="[[home]]">[[ui:to_home]]</a></div>
'''),
    ],
)
