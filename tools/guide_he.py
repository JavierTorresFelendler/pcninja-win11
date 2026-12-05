"""מדריך טכנאים, עברית. אותם סימונים כמו ב-guide_en.py."""

UI = dict(
    crumb_home="קבצי ISO של Windows", crumb_guide="מדריך טכנאים", toc="בעמוד הזה",
    legend_lab="מהמעבדה שלי: מה שאני עושה בפועל", legend_ex="דוגמה: קוד להתאמה",
    lab="מהמעבדה שלי", warn="כדאי לבדוק", check="בדיקה",
    to_wds="לכידה עם WDS ופתרון תקלות", to_guide="חזרה למדריך הטכנאים", to_home="חזרה להורדות",
    nav_guide="מדריך טכנאים",
)

GUIDE = dict(
    title="איך אני בונה מדיית התקנה של Windows 11 - מדריך טכנאים של PcNinja",
    desc="שלב אחר שלב: ייצוא Windows 11 Pro עם DISM, הוספת תוכנות עם SetupComplete.cmd, Sysprep ולכידה עם WDS, קובץ WIM עם שלושה אינדקסים, פיצול ל-FAT32 ו-ISO ל-BIOS ול-UEFI עם Oscdimg.",
    h1="איך אני בונה מדיית התקנה של Windows 11",
    lede="תהליך העבודה המלא מאחורי קבצי ה-ISO של PcNinja, בשביל טכנאים. מחליפים את התוכנות בתוכנות שלכם, ואפשר לחזור על כל שלב עם הכלים של Microsoft:‏ DISM,‏ Sysprep,‏ WDS ו-Oscdimg.",
    sections=[
("about", "לפני שמתחילים", '''
<p>המדריך הולך לפי הסדר שבו אני עובד: Image נקי של Pro, אחריו ה-Image של All-in-one (AIO) עם התוכנות, ואחריו ה-Image המותקן מראש <bdi dir="ltr">3-in-1</bdi>, שנבנה מתוך ה-AIO. הפקודות הן דוגמאות עם שמות ונתיבים כלליים. החליפו את הנתיבים, את שמות ה-Image ואת התוכנות בשלכם.</p>
<div class="legend"><span class="lab">[[ui:legend_lab]]</span><span class="ex">[[ui:legend_ex]]</span></div>
<h3>מה צריך</h3>
<ul>
<li>מדיית ההתקנה הרשמית של Windows 11 <b dir="ltr">en-US</b> מ-Microsoft (קובץ ISO).</li>
<li>מחשב טכנאי עם Windows, PowerShell בהרשאות מנהל, ורכיב <b>Deployment Tools</b> של Windows ADK (DISM ו-Oscdimg).</li>
<li>מחשב ייחוס (Reference). גם מכונה וירטואלית מתאימה.</li>
<li>שרת WDS עם Boot Image להתקנה ו-Capture Image ללכידה, רק בשביל הגרסה המותקנת מראש (ראו <a href="[[wds]]">לכידה עם WDS ופתרון תקלות</a>).</li>
<li>קובצי ההתקנה שלכם, וקובץ תשובות משלכם בלי סיסמאות או מפתחות אמיתיים.</li>
</ul>
<p>כל הדוגמאות משתמשות במשתנים האלה, כך שמשנים שורה אחת בלבד:</p>
[[code:vars]]
'''),
("export", "1. לייצא רק את Pro", '''
<span class="step">שלב 1</span>
<p>כל גרסה מתחילה מהמדיה הרשמית של Microsoft באנגלית (en-US). טוענים (Mount) את ה-ISO, בודקים אילו Images יש בתוך <code>sources\\install.wim</code> (בחלק מהמדיות יש <code>install.esd</code> במקומו), מוצאים את <b>Windows 11 Pro</b> לפי השם שלו, ומייצאים רק את האינדקס הזה לקובץ WIM חדש לעבודה.</p>
[[code:export]]
<p>אחר כך בודקים את התוצאה:</p>
[[code:verify_export]]
<p>בקובץ החדש יש Image אחד, ולכן Pro הוא עכשיו אינדקס 1. זה תקין: בייצוא ה-Image מקבל אינדקס חדש בקובץ החדש, לא משנה מה היה המספר שלו בקובץ של Microsoft. לא נוגעים ב-<code>pro.wim</code>. בהמשך הוא יהיה אפשרות Vanilla.</p>
'''),
("aio", "2. לבנות את ה-Image של All-in-one", '''
<span class="step">שלב 2</span>
<p><b>בונים קודם את ה-AIO. ממנו מכינים את ה-Image המותקן מראש <bdi dir="ltr">3-in-1</bdi>.</b> בשביל ה-Images שכוללים תוכנות (מלאה ובסיסית), טוענים עותק של ה-WIM של Pro ומעתיקים את הקבצים ישירות לתיקייה <code>Windows\\Setup\\Scripts</code> בתוך נקודת הטעינה:</p>
[[code:tree]]
[[code:mount_copy]]
<p><code>/Commit</code> שומר את השינויים בקובץ ה-WIM ומנתק אותו. תמיד מנתקים (Unmount) לפני שמעתיקים, מפצלים או מוסיפים ל-WIM. קובץ WIM שעדיין טעון, או טעינה שנשארה פתוחה אחרי קריסה, יגרמו לשגיאות בהמשך. <code>dism /Get-MountedWimInfo</code> מציג טעינות פתוחות, ו-<code>dism /Cleanup-Wim</code> מנקה טעינות פגומות.</p>
<h3>SetupComplete.cmd</h3>
<p>בסוף ההתקנה Windows Setup מחפש את <code>%WINDIR%\\Setup\\Scripts\\SetupComplete.cmd</code> ומריץ אותו. הסקריפט שלי עובר לתיקייה של עצמו עם <code>cd /d "%~dp0"</code>, כך ששמות קובצי ההתקנה שלידו עובדים כנתיבים יחסיים. אחר כך הוא מפעיל כל התקנה ומחכה שתסתיים לפני שהוא מפעיל את הבאה: 7-Zip מהקובץ המקומי, Office דרך Office Deployment Tool עם קובץ ה-XML שלידו, ואחריהם Chrome.</p>
[[code:setupcomplete]]
[[code:odt_xml]]
<div class="callout lab"><b>[[ui:lab]]</b><p>ב-AIO שלי, Office ו-Chrome יורדים בזמן ההתקנה, ולכן ה-ISO של All-in-one צריך אינטרנט בזמן ההתקנה. 7-Zip מותקן מהקובץ המקומי. במלאה ובבסיסית יש <b>אותן תוכנות</b>: Office, 7-Zip ו-Chrome. Vanilla הוא Pro בלעדיהן.</p></div>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li><b>מתגים.</b> <code>/S</code> למתקין של 7-Zip ו-<code>setup.exe /configure file.xml</code> ל-Office Deployment Tool מתועדים על ידי היצרנים. למוריד ChromeSetup אני משתמש ב-<code>/silent /install</code>. זה נפוץ מאוד, אבל זו לא השיטה הארגונית ש-Google מתעדת (שם מדובר ב-MSI). בדקו כל מתג מול הגרסה המדויקת של המתקין שאתם מכניסים.</li>
<li><b>הקשר הריצה.</b> הסקריפט רץ בתור <b dir="ltr">SYSTEM</b>, לפני שמישהו מתחבר. השתמשו במתקינים שתומכים בהתקנה לכל המחשב, וזכרו ששלב שמוריד קבצים צריך רשת באותו רגע.</li>
<li><b>המתנה.</b> <code>start /wait</code> מחכה לתהליך שהוא הפעיל. אם מתקין מעביר את העבודה לתהליך בן ונסגר, ההתקנה הבאה עלולה להתחיל מוקדם מדי. בדקו את הלוג.</li>
<li><b>בלי בדיקת שגיאות ובלי הפעלה מחדש.</b> Setup לא בודק את קודי היציאה של הסקריפט, ו-Microsoft מזהירה לא להפעיל מחדש את המחשב מתוך SetupComplete.cmd.</li>
<li><b>מפתחות OEM.</b> לפי התיעוד של Microsoft, SetupComplete.cmd מושבת כשמשתמשים במפתח מוצר OEM, חוץ ממהדורות Enterprise ו-Windows Server.</li>
</ul></div>
<h3>להחליף תוכנה</h3>
<ol>
<li>שימו את המתקין החדש בתיקייה <code>$Apps</code>, ומחקו את הישן.</li>
<li>שנו את השורה שלו ב-SetupComplete.cmd: שם הקובץ והמתגים השקטים. השאירו את <code>start "" /wait</code>.</li>
<li>התקינו אותו פעם אחת ידנית, אם אפשר בתור SYSTEM, כדי לוודא את המתגים ואת קוד היציאה.</li>
<li>בנו את ה-AIO מחדש מעותק חדש של <code>pro.wim</code>, כדי שלא יישארו קבצים ישנים ב-Image.</li>
</ol>
'''),
("reference", "3. להכין את ה-Image המותקן מראש", '''
<span class="step">שלב 3</span>
<p>ה-Image המותקן מראש נוצר מהתקנה של ה-AIO על מחשב ייחוס. כשמשתמש הקצה מתקין, ה-Image המותקן מראש שהוא בוחר כבר כולל את התוכנות שלו, ולכן הוא מותקן ועובד בלי אינטרנט.</p>
<ol>
<li><b>מתקינים את ה-AIO על מחשב הייחוס דרך PXE.</b> ב-WDS אני מפעיל רק את ה-Boot Image של ההתקנה. אתחול ה-WDS האוטומטי מגיע עד בחירת הדיסק והמחיצה, ושם אני בוחר את היעד. אחר כך ההתקנה ממשיכה עד OOBE.</li>
<li><b>במסך OOBE לוחצים <bdi dir="ltr"><kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F3</kbd></bdi>.</b> Windows מופעל מחדש במצב Audit Mode, מחובר כ-Administrator המובנה, עם כלי System Preparation פתוח.</li>
<li><b>בודקים לפני Sysprep.</b> ב-Audit Mode אני מוודא את ההתקנה המוכנה: התוכנות מ-SetupComplete.cmd מותקנות ונפתחות, והלוג (<code>%WINDIR%\\Logs\\SetupComplete.log</code> בדוגמה) מציג את קודי היציאה שלהן. אני גם מנקה מטמונים ובודק אם נשארו מההתקנה חשבונות או פרופילים. אם חשבון ההתקנה <code>defaultuser0</code> עדיין קיים, אני מסיר את החשבון ואת קובצי הפרופיל שלו לפני Sysprep והלכידה. משאירים את תבנית פרופיל ברירת המחדל של Windows, ‏<code>C:\\Users\\Default</code>, ואת כל החשבונות המובנים.</li>
<li><b>בודקים את מחיצת ה-Windows, עדיין ב-Audit Mode ולפני Sysprep.</b> ב-DiskPart מזהים את מחיצת ה-Windows ובודקים את מאפייני ה-GPT שלה. כשצריך, אני מנקה את המאפיינים במחיצה המאומתת הזו, כדי שאשף הלכידה יראה את הכונן. מספרי הדיסק והמחיצה תלויים במחשב, והטקסט שאחרי החיצים הוא הערה, לא מקלידים אותו. לא נוגעים במחיצות EFI, ‏MSR ו-Recovery.</li>
</ol>
[[code:dp_ready]]
<ol start="5">
<li><b>מריצים Sysprep עם OOBE, ‏Generalize ו-Quit.</b> בכלי System Preparation בוחרים <i dir="ltr">Enter System Out-of-Box Experience (OOBE)</i>, מסמנים <i>Generalize</i>, וב-<i dir="ltr">Shutdown Options</i> בוחרים <i>Quit</i>. הפקודה שלמטה עושה את אותו הדבר. מחכים ש-Sysprep יסתיים בהצלחה, ואז מכבים ידנית.</li>
</ol>
[[code:sysprep]]
<ol start="6">
<li><b>לוכדים דרך PXE.</b> כשהמחשב כבוי, אני משאיר ב-WDS מופעל רק את ה-Capture Image שהכנתי מראש, ומאתחל ב-PXE ישר לאשף הלכידה. אסור ש-Windows המוכלל יעלה מהדיסק המקומי באמצע: הפעלה רגילה מריצה את שלב specialize ואת OOBE, וה-Image כבר לא מוכלל. העמוד הבא מסביר את הלכידה.</li>
</ol>
<div class="callout lab"><b>[[ui:lab]]</b><p>ב-Builds שלי, כשאני בודק ב-Audit Mode, סקריפטי ההתקנה כבר לא נמצאים ב-<code>%WINDIR%\\Setup\\Scripts</code>, בלי שום שלב ידני שמוחק אותם.</p></div>
<div class="callout warn"><b>[[ui:warn]]</b><p><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/add-a-custom-script-to-windows-setup?view=windows-11">התיעוד של Microsoft על SetupComplete</a> מתאר איך הסקריפט רץ ואיפה Setup רושם אותו בלוג. הוא לא מבטיח שסקריפט מותאם, או המתקינים שלידו, יימחקו. לפני הלכידה, בדקו את <code>%WINDIR%\\Setup\\Scripts</code> במחשב הייחוס שלכם: מה שנשאר שם נכנס ל-Image המותקן מראש, ו-Windows Setup מריץ את SetupComplete.cmd שהוא מוצא בסוף ההתקנה הבאה.</p></div>
'''),
("capture", "4. לכידה עם WDS", '''
<span class="step">שלב 4</span>
<p>‏WDS לוכד את כונן ה-Windows המוכלל של מחשב הייחוס לקובץ WIM. קובץ ה-WIM הזה הוא האפשרות <b>המלאה</b> ב-ISO המותקן מראש. באשף הלכידה כתבו שם ברור ל-Image, למשל <code>Windows 11 Pro Full</code>: זה השם שהמשתמשים יראו בהתקנה.</p>
<p>הלכידה היא WIM של כונן (Volume): הוא שומר את הקבצים של כונן ה-Windows שבחרתם, לא את טבלת המחיצות של הדיסק. אם האשף לא מציג את כונן ה-Windows, הפתרון תלוי בסיבה, ופקודת דיסק שגויה עלולה לפגוע במחיצות שהמחשב צריך כדי לעלות. יש לזה עמוד נפרד: <a href="[[wds]]">לכידה עם WDS ופתרון תקלות</a>, כולל <a href="[[wds]]#layout">מבנה המחיצות בדיסק הייחוס</a>.</p>
'''),
("assemble", "5. להרכיב WIM עם שלושה אינדקסים", '''
<span class="step">שלב 5</span>
<p>הסדר חשוב, כי מספר האינדקס הוא מספר האפשרות בהתקנה. הדוגמה כאן היא לפי אחד מה-Builds של <bdi dir="ltr">3-in-1</bdi> המותקן מראש שלי:</p>
<ol>
<li>מעתיקים את <b>הלכידה המלאה מ-WDS</b> כקובץ ה-WIM המשולב לעבודה. היא כבר מספקת את <b>אינדקס 1 (מלאה)</b>.</li>
<li>מוסיפים את תיקיית <b>הבסיסית המוכנה</b> כ<b>אינדקס 2</b>.</li>
<li>מוסיפים את תיקיית <b>Vanilla הנקייה</b> כ<b>אינדקס 3</b>.</li>
</ol>
[[code:assemble]]
<p><code>/ImageFile</code> הוא <b>קובץ</b> ה-WIM ש-DISM כותב אליו. <code>/CaptureDir</code> הוא <b>תיקייה</b> מלאה בקובצי Windows, כאן Image טעון. כדי להוסיף מקובץ WIM, טוענים אותו קודם, כמו למעלה. תנו לכל אינדקס שם קריא, ואז בדקו את שלושתם:</p>
[[code:verify_3]]
<div class="callout lab"><b>[[ui:lab]]</b><p>אני משנה בכוונה את הסדר בין Builds, כמו ביצת פסחא קטנה: לפעמים האפשרות הנקייה ראשונה והמותאמת ביותר אחרונה, ולפעמים להפך. אל תניחו מספר אינדקס לאף Image של PcNinja, גם לא ל-All-in-one. מציגים את ה-Images עם <code>dism /Get-WimInfo</code>, מזהים את האפשרות לפי <b>השם</b> שלה, ורק אז משתמשים באינדקס שלה.</p></div>
'''),
("split", "6. לפצל לפני שבונים את ה-ISO", '''
<span class="step">שלב 6</span>
<p>שומרים את <code>3in1.wim</code> כמקור שאפשר לערוך. ה-ISO מקבל עותקים מפוצלים: <code>install.swm</code>, ‏<code>install2.swm</code> וכן הלאה, כולם יחד בתיקייה <code>sources</code> של עץ המדיה, במקום <code>install.wim</code>. ‏Windows Setup קורא אותם כ-Image אחד.</p>
[[code:split]]
<ul>
<li><b>‏3800 MB הוא גודל הדוגמה של Microsoft</b>, לא חובה. חלק יכול לצאת גדול מהמבוקש אם יש בתוך ה-Image קובץ גדול, ולכן בודקים את הגדלים בפועל. ‏FAT32 לא יכול לשמור קובץ של 4 GiB ומעלה.</li>
<li><b>מספר החלקים לא קשור לשלוש האפשרויות.</b> הוא תלוי רק בגודל ה-WIM. שלושת האינדקסים מתפזרים על פני החלקים.</li>
<li><b>למה זה חשוב ל-USB.</b> כשאין קובץ מעל המגבלה, אפשר להעתיק את המדיה המחולצת לכונן USB מפורמט ב-FAT32. קושחת UEFI קוראת FAT32 ישירות, ו-Microsoft מתעדת FAT32 לכוננים שמאתחלים גם מחשבי BIOS וגם מחשבי UEFI (ב-BIOS המחיצה צריכה גם להיות פעילה).</li>
<li><b>‏Secure Boot היא בדיקה נפרדת.</b> היא בודקת את החתימה של מנהל האתחול שהקושחה מפעילה (קובצי <code>.efi</code> מהמדיה של Microsoft), לא את מערכת הקבצים ולא את ה-WIM שלכם. השינויים שלכם בתוך ה-WIM לא משנים את קובצי האתחול החתומים.</li>
</ul>
'''),
("iso", "7. לבנות את ה-ISO עם Oscdimg", '''
<span class="step">שלב 7</span>
<p>שמים את קובץ התשובות בשורש עץ המדיה בשם <code>Autounattend.xml</code>, ובונים את ה-ISO עם <b>Oscdimg</b> מתוך Windows ADK. אני משתמש ב-<code>-m -o -u2 -udfver102</code> ובשתי רשומות אתחול El Torito: ‏BIOS עם <code>etfsboot.com</code> ו-UEFI עם <code>efisys.bin</code>.</p>
[[code:oscdimg]]
<ul>
<li><code>-m</code> מתעלם ממגבלת הגודל של ה-Image, <code>-o</code> שומר קבצים כפולים פעם אחת, <code>-u2</code> כותב מערכת קבצים UDF בלבד, ו-<code>-udfver102</code> משתמש ב-UDF 1.02.</li>
<li><code>-bootdata:2</code> אומר שתי רשומות. <code>p0</code> הוא BIOS, ‏<code>pEF</code> הוא UEFI, ‏<code>e</code> מבטל אמולציית דיסקט ו-<code>b</code> הוא קובץ האתחול.</li>
<li>כמו בפקודה שלי, הדוגמה לוקחת את שני קובצי האתחול מהתיקייה <code>amd64\\Oscdimg</code> של ‏ADK, ליד oscdimg.exe.</li>
<li><b>רווחים.</b> בנתיב ברירת המחדל של ADK יש רווחים, ובעמוד של Microsoft על Oscdimg כתוב לא להשתמש ברווחים באפשרויות האתחול. הדוגמה שמה מירכאות סביב כל נתיב, כמו שמקלידים ב-cmd, ומעבירה את כל השורה ל-oscdimg.exe בלי שינוי. <b>בדקתי את הצורה הזו ב-PowerShell על עץ מדיה מינימלי לבדיקה</b>, גם עם רווחים בנתיבי המקור והפלט: ‏Oscdimg 2.56 החזיר 0 ויצר את ה-ISO. הבדיקה הזו לא כללה ISO התקנה מלא, אתחול או התקנה. אם Oscdimg לא מקבל אותה במחשב שלכם, העתיקו את שני קובצי האתחול לתיקייה בלי רווחים והפנו אליה את <code>$Etfs</code> ו-<code>$Efi</code>.</li>
<li><code>efisys.bin</code> מבקש "press any key" לפני אתחול מה-DVD או מה-ISO. <code>efisys_noprompt.bin</code> לא מבקש.</li>
</ul>
<div class="callout lab"><b>[[ui:lab]]</b><p>כשמשתמש מאתחל מהמדיה המוכנה, הוא בוחר את ה-Image (מלאה, בסיסית או Vanilla) ואת דיסק היעד. מכאן ההתקנה ממשיכה לבד עד שולחן העבודה.</p></div>
'''),
("answer", "קובץ התשובות, שלב אחר שלב", '''
<p>‏Windows Setup קורא אוטומטית את <code>Autounattend.xml</code> שבשורש המדיה. כל הגדרה שייכת ל<b>שלב תצורה</b> (Configuration Pass), וכל אחת היא החלטה נפרדת. אלה קטעים מנוקים, לא הקובץ שלי, אבל הם משתמשים באותם מנגנונים כמו הקובץ שלי: ‏LabConfig לשלוש הבדיקות של Setup, ‏BypassNRO בשלב specialize, ו-PreventDeviceEncryption ברכיב <code>Microsoft-Windows-SecureStartup-FilterDriver</code>. צרו קובץ משלכם ב-Windows System Image Manager, והוסיפו את מרחב השמות <code>xmlns:wcm</code> לאלמנט השורש <code>&lt;unattend&gt;</code>.</p>
<h3>‏windowsPE: ההתקנה עצמה</h3>
[[code:xml_pe]]
<ul>
<li>מאשר את תנאי הרישיון, וקובע שפת תצוגה <b dir="ltr">en-US</b>, הגדרות אזוריות <b dir="ltr">he-IL</b> ומקלדת <b dir="ltr">US</b>. אלה שלוש הגדרות שונות: התאימו אותן למשתמש.</li>
<li>מבקש מ-Setup לדלג על בדיקות ה-TPM, ‏Secure Boot וה-RAM שלו. זה משנה רק את מה ש<b>Setup בודק</b>. זה לא מפעיל ולא מכבה את Secure Boot: זו הגדרה בקושחה של המחשב.</li>
</ul>
<h3>‏specialize: לפני OOBE</h3>
[[code:xml_spec]]
<p>מבקש את ההתנהגות של BypassNRO, כדי ש-OOBE יאפשר להמשיך בלי רשת. ‏Microsoft שינתה את ההתנהגות הזו בגרסאות האחרונות, אז בדקו אותה על הגרסה המדויקת שאתם מפרסמים.</p>
<h3>‏oobeSystem: ההפעלה הראשונה</h3>
[[code:xml_oobe]]
<ul>
<li>מסתיר כמה מסכים של OOBE.</li>
<li>מתחבר אוטומטית למשתמש <b>Administrator</b> המקומי, עם <code>LogonCount</code> ‏3: אחרי שלוש כניסות אוטומטיות זה נפסק.</li>
<li>מונע הצפנת מכשיר אוטומטית. ‏Microsoft ממליצה להשאיר את הצפנת המכשיר פעילה, ומתארת את ההגדרה הזו בעיקר ליצרני מחשבים שמספקים הצפנה משלהם. עשו את הבחירה הזו בכוונה.</li>
</ul>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li><b>תלוי גרסה.</b> ‏LabConfig לא מתועד על ידי Microsoft, ו-BypassNRO השתנה בין גרסאות. בדקו כל אחד מהם על הגרסה שאתם מפרסמים.</li>
<li><b>מחיקת הקובץ כולו משפיעה על כל השלבים.</b> בלי <code>Autounattend.xml</code> מאבדים את הכניסה האוטומטית, וגם את הגדרות השפה והאזור, את שלב הרישיון, את BypassNRO, את הגדרת ההצפנה ואת ההגדרות של בדיקות החומרה. במחשב שלא עומד בדרישות, Setup עלול לעצור.</li>
<li><b>מחשבים שלא עומדים בדרישות.</b> ‏Microsoft לא ממליצה להתקין Windows 11 על מחשב שלא עומד בדרישות המינימום. לפי Microsoft, מחשב כזה לא נתמך ואין הבטחה שיקבל עדכונים. ראו <a href="https://support.microsoft.com/he-il/windows/installing-windows-11-on-devices-that-don-t-meet-minimum-system-requirements-0b2dc4a2-5933-4ad4-9c09-ef0a331518f1">את המאמר של Microsoft</a>.</li>
</ul></div>
'''),
("lab", "המעבדה שלי ובדיקות להרצה", '''
<div class="callout lab"><b>[[ui:lab]]</b><p>כבר יותר מ-15 שנה אני משתמש במעבדה שלי כדי להתאמן בהתקנות ולעזור לחברים ולאחרים להכין את המחשבים שלהם. אני מחזיק את אותו מבנה מעבדה גם ב-VMware Workstation וגם ב-Microsoft Hyper-V: שרת WDS וירטואלי מתקין דרך הרשת הביתית שלי למכונות וירטואליות או למחשבים פיזיים. בגלל זה WDS נמצא במדריך: הוא מראה איך אני שומר כלי ותיק שימושי.</p></div>
<p>למטה יש רשימת בדיקות <b>מוצעת</b> לכל גרסה חדשה. זו רשימה להרצה, לא תיעוד של תוצאות.</p>
<div class="callout check"><b>[[ui:check]]</b>
<ul>
<li>ההתקנה מציגה מלאה, בסיסית ו-Vanilla, ומתקינה את מה שבחרתם על הדיסק שבחרתם.</li>
<li>ההתקנה מגיעה לשולחן העבודה בלי שאלות.</li>
<li>במלאה ובבסיסית יש Office, ‏7-Zip ו-Chrome. ב-Vanilla אין אף אחד מהם.</li>
<li>אפשרות מותקנת מראש מותקנת בלי כבל רשת ובלי Wi-Fi.</li>
<li>אפשרות All-in-one מורידה את Office ו-Chrome בזמן ההתקנה, ו-<code>SetupComplete.log</code> מציג קודי יציאה.</li>
<li>העותק ב-USB עולה על חומרת BIOS ו-UEFI שיש לכם, עם Secure Boot פעיל איפה שהמחשב תומך בזה.</li>
</ul></div>
'''),
("refs", "מקורות של Microsoft", '''
<ul>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/dism-image-management-command-line-options-s14?view=windows-11">DISM image management options</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/add-a-custom-script-to-windows-setup?view=windows-11">Add a custom script to Windows Setup (SetupComplete.cmd)</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/boot-windows-to-audit-mode-or-oobe?view=windows-11">Boot Windows to Audit Mode or OOBE</a></li>
<li><a href="https://learn.microsoft.com/windows/deployment/wds-boot-support">WDS boot.wim support</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/install-windows-from-a-usb-flash-drive?view=windows-11">Install Windows from a USB flash drive</a></li>
<li><a href="https://learn.microsoft.com/windows-hardware/manufacture/desktop/oscdimg-command-line-options?view=windows-11">Oscdimg command-line options</a></li>
</ul>
<div class="nextprev"><a class="btn btn-line" href="[[home]]">[[ui:to_home]]</a><a class="btn btn-line" href="[[wds]]">[[ui:to_wds]]</a></div>
'''),
    ],
)

WDS = dict(
    title="לכידה עם WDS ופתרון תקלות - מדריך טכנאים של PcNinja",
    desc="לכידה עם WDS של מחשב ייחוס עם Windows 11 אחרי Sysprep, למה אשף הלכידה לא מציג את כונן ה-Windows, ומה המשמעות של הוצאת WDS משימוש על ידי Microsoft.",
    h1="לכידה עם WDS ופתרון תקלות",
    lede="שלב 4 במדריך הטכנאים: לכידה של מחשב הייחוס המוכלל עם Windows Deployment Services, ומה לבדוק כשאשף הלכידה לא מציג את כונן ה-Windows.",
    sections=[
("capture", "לכידת מחשב הייחוס", '''
<p>מחשב הייחוס עובר שני אתחולי PXE. בכל אחד מהם אני מפעיל ב-WDS רק Boot Image אחד:</p>
<ol>
<li><b>התקנה.</b> רק ה-Boot Image של ההתקנה מופעל. אתחול ה-WDS האוטומטי מגיע לבחירת הדיסק והמחיצה, ושם אני בוחר את היעד. ההתקנה ממשיכה עד OOBE, ושם אני נכנס ל-Audit Mode עם <bdi dir="ltr"><kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>F3</kbd></bdi>.</li>
<li><b>לכידה.</b> ב-Audit Mode אני בודק קודם ב-DiskPart את מאפייני ה-GPT של מחיצת ה-Windows, ואם צריך מנקה אותם במחיצה המאומתת הזו (ראו <a href="[[guide]]#reference">שלב 3 במדריך</a>). אחר כך אני מריץ Sysprep עם OOBE, ‏Generalize ו-Quit, מחכה שיסתיים, מכבה ידנית, משאיר מופעל רק את ה-Capture Image שהכנתי מראש, ואתחול ה-PXE הבא מכניס את המחשב ישר לאשף הלכידה.</li>
</ol>
<p>באשף הלכידה:</p>
<ol>
<li>בוחרים את כונן ה-Windows ללכידה.</li>
<li>כותבים את שם ה-Image שהמשתמשים יראו, למשל <code>Windows 11 Pro Full</code>, ותיאור.</li>
<li>שומרים את ה-WIM בתיקייה משותפת ברשת, בסדר הזה:
<ol type="a">
<li>מפעילים את האפשרות להעלות את ה-Image לשרת ה-WDS, מתחברים ומקלידים את פרטי ההתחברות שהאשף מבקש.</li>
<li>רק אחרי החיבור הזה, בוחרים כיעד של קובץ הלכידה תיקייה משותפת עם הרשאת כתיבה במחשב שמארח את המכונות הווירטואליות, למשל <code>\\\\vmhost\\captures\\Win11-Pro-Full.wim</code>.</li>
<li>מכבים שוב את אפשרות ההעלאה ל-WDS, בודקים שהנתיב לתיקייה המשותפת עדיין נבחר, ומתחילים את הלכידה.</li>
</ol></li>
</ol>
<div class="callout lab"><b>[[ui:lab]]</b><p>בסביבת הלכידה שלי, בחירה של יעד ברשת לפני החיבור הזה לא עובדת, ולכן אני מתחבר קודם. בנוסף, אצלי השמירה לתיקייה המשותפת מהירה יותר מהעלאה ישירה ל-WDS.</p></div>
<p>קובץ ה-WIM נשמר בתיקייה המשותפת של המחשב המארח, ואפשר לייבא אותו ל-WDS אחר כך אם רוצים. זו גם הלכידה המלאה שהופכת לאינדקס 1 (מלאה) ב<a href="[[guide]]#assemble">שלב 5 במדריך</a>, ושם הדוגמה קוראת לה <code>capture-full.wim</code>.</p>
'''),
("volume", "כונן ה-Windows לא מופיע", '''
<p>אם האשף עדיין לא מציג את כונן ה-Windows, משתמשים כחלופה בשלבים שלמטה, ב-Audit Mode לפני Sysprep, או בסביבת הלכידה אם יש בה שורת פקודה. קודם בודקים איזו משתי הבעיות יש לכם:</p>
<div class="tbl"><table>
<thead><tr><th>מה diskpart מציג</th><th>סיבה סבירה</th><th>מה לעשות</th></tr></thead>
<tbody>
<tr><td><code>list disk</code> לא מציג את הדיסק</td><td>בסביבת הלכידה אין דרייבר לבקר האחסון.</td><td>מוסיפים את דרייבר האחסון המתאים ל-Boot Image של הלכידה. לא משנים אף מחיצה.</td></tr>
<tr><td>הדיסק ומחיצת ה-Windows קיימים, אבל למחיצה אין אות כונן שאפשר להשתמש בה</td><td>המחיצה קיימת, אבל סביבת הלכידה לא טוענת אותה עם אות.</td><td>קודם בודקים אותה (למטה). משנים רק את המחיצה שזיהיתם כמחיצת Windows.</td></tr>
</tbody></table></div>
<h3>בודקים לפני שמשנים משהו</h3>
<p>הרבה Images שמבוססים על WinPE פותחים שורת פקודה עם <bdi dir="ltr"><kbd>Shift</kbd>+<kbd>F10</kbd></bdi>. לא בדקתי את זה ב-Capture Image שלי, וזה לא חלק מהתהליך שלי. אם אין בסביבה שלכם שורת פקודה, עושים את הבדיקה הזו ב-Audit Mode לפני Sysprep.</p>
<p>פותחים שורת פקודה ובודקים את הדיסק, את סוג המחיצה ואת המאפיינים שלה. הטקסט שאחרי החיצים הוא הערה, לא מקלידים אותו.</p>
[[code:dp_inspect]]
<p>בדיסק GPT, ה-<b>Type</b> של המחיצה אומר מה היא:</p>
<div class="tbl"><table>
<thead><tr><th>GUID של הסוג</th><th>מחיצה</th><th>לגעת בה?</th></tr></thead>
<tbody>
<tr><td><code>ebd0a0a2-b9e5-4433-87c0-68b6b72699c7</code></td><td>Basic data: מחיצת ה-Windows (ומחיצות נתונים אחרות)</td><td>רק בזו שזיהיתם כ-Windows</td></tr>
<tr><td><code>c12a7328-f81f-11d2-ba4b-00a0c93ec93b</code></td><td>מחיצת המערכת EFI</td><td>לא</td></tr>
<tr><td><code>e3c9e316-0b5c-4db8-817d-f92df00215ae</code></td><td>‏Microsoft Reserved ‏(MSR)</td><td>לא</td></tr>
<tr><td><code>de94bba4-06d1-4d40-a16a-bfd50179d6ac</code></td><td>Recovery</td><td>לא</td></tr>
</tbody></table></div>
<p>מוודאים שזו מחיצת ה-Windows לפי הגודל והסוג, ולפי <code>list volume</code> (מערכת קבצים NTFS). אחר כך קוראים את המאפיינים שלה ב-<code>detail partition</code>: ‏<i dir="ltr">Hidden</i>, ‏<i dir="ltr">Required</i>, ‏<i dir="ltr">No default drive letter</i>.</p>
<h3>הפתרון שאני משתמש בו</h3>
<div class="callout lab"><b>[[ui:lab]]</b><p>אני עושה את השינוי הזה ב-Audit Mode, לפני Sysprep (<a href="[[guide]]#reference">שלב 3 במדריך</a>): במחיצת ה-Windows שזיהיתי אני מנקה את מאפייני ה-GPT שלה. במחשב אחד זה היה דיסק 0, מחיצה 3. זו דוגמה, לא מספר להעתיק.</p></div>
[[code:dp_fix]]
<p>אם עושים את השינוי בסביבת הלכידה, נותנים למחיצה גם אות כונן, ואז לוחצים באשף <b>Back</b> ואחר כך <b>Next</b> כדי שיסרוק את הכוננים מחדש.</p>
<div class="callout warn"><b>[[ui:warn]]</b>
<ul>
<li>אף פעם לא מעתיקים מספר מחיצה ממדריך. בוחרים את הדיסק והמחיצה שזיהיתם <b>במחשב הזה</b>, ובודקים שוב את <code>detail partition</code> לפני שמשנים.</li>
<li>לא נוגעים במחיצות EFI, ‏MSR ו-Recovery. שינוי שלהן עלול למנוע מהמחשב לעלות או לשבור את סביבת השחזור של Windows.</li>
<li>בדיסק MBR (מחשב ייחוס עם Legacy BIOS) אין מאפייני GPT. בודקים את <code>list volume</code> ורק נותנים אות.</li>
</ul></div>
'''),
("layout", "מבנה המחיצות בדיסק הייחוס", '''
<p>במעבדה שלי יש מחשבים ו-Boot Images מכמה דורות של Windows, ולפעמים בדיסק ייחוס יש מבנה שלא ציפיתי לו. חשוב להפריד בין שני דברים:</p>
<ul>
<li><b>מה הלכידה שומרת.</b> האשף כותב WIM של כונן: הקבצים של כונן ה-Windows האחד שבחרתם. הוא לא שומר את טבלת המחיצות של הדיסק.</li>
<li><b>מה שייך לדיסק הייחוס.</b> מספרי המחיצות, סדר המחיצות ומאפייני ה-GPT הם תכונות של הדיסק הזה. הם לא נמצאים בתוך ה-WIM.</li>
</ul>
<p>ובכל זאת, המבנה חשוב בשני מקומות: כשמזהים את הכונן הנכון בזמן הלכידה (ראו למעלה), וכשמכינים את דיסק היעד לאתחול. ביעד, ‏Windows Setup יוצר מחיצות חדשות (או הסקריפט שלכם, עם BCDBoot, אם אתם פורסים את ה-WIM בדרך אחרת), ולכן המספור של דיסק הייחוס לא עובר איתו.</p>
<div class="callout warn"><b>[[ui:warn]]</b><p>אין לי מקרה שראיתי בפועל שקושר מבנה מסוים או מאפיין מסוים ל-Boot Image מסוים, ולכן המדריך לא טוען דבר כזה. זהו את מחיצת ה-Windows בכל מחשב לפי הסוג, הגודל ומערכת הקבצים.</p></div>
'''),
("status", "‏WDS היום: מה Microsoft תומכת", '''
<p>‏WDS הוא כלי ותיק, ו-Microsoft מוציאה אותו משימוש בהדרגה. מה שכתוב היום ב<a href="https://learn.microsoft.com/windows/deployment/wds-boot-support">עמוד התמיכה של Microsoft על WDS</a>:</p>
<ul>
<li><b>יוצא משימוש (Deprecated).</b> ‏WDS יוצא משימוש החל מגרסת Windows Server שאחרי Windows Server 2025. זה כולל את התפקיד, את הכלים שלו ואת אתחול ה-PXE שלו.</li>
<li><b>התקנת Windows 11 במצב WDS חסומה.</b> החלק הזה בטבלת התמיכה של Microsoft עוסק בתהליך אחד: אתחול <code>boot.wim</code> ממדיית ההתקנה והרצת Windows Setup במצב WDS. זה לא נתמך ב-Windows 11, ולכן אי אפשר לבצע התקנה מלאה של Windows 11 עם WDS בלבד.</li>
<li><b>אתחול PXE של Boot Images מותאמים עדיין עובד.</b> לפי Microsoft, השינוי לא משפיע על אתחול PXE עם Boot Images מותאמים.</li>
<li><b>התקנה ללא מגע (Hands-free).</b> מאז הגרסה של אפריל 2026, ‏WDS כבר לא תומך כברירת מחדל בהתקנה ללא מגע. ‏Microsoft מקשרת מאותו עמוד להנחיות ההקשחה שלה.</li>
</ul>
<p>הטבלה לא עוסקת ב-Capture Images, ולכן אני לא משתמש בה כדי לשפוט את שלב הלכידה. למטה מופיעה התצורה הרגילה במעבדה שלי. בצד ההתקנה, העמוד של Microsoft מציין כלא נתמכים גם התקנת Windows 11 עם <code>boot.wim</code> במצב WDS וגם שימוש ב-<code>boot.wim</code> ב-WDS שרץ על Windows Server 2025. לכן הטבלה הזו מתארת את מה שאני משתמש בו במעבדה, לא תצורה ש-Microsoft תומכת בה.</p>
<h3>‏Boot Images במעבדה שלי</h3>
<div class="tbl"><table>
<tbody>
<tr><td>המקורות של ה-Boot Images שאני משתמש בהם באופן קבוע (מאומת)</td><td>מ-Windows Server 2022, מגרסאות קודמות של Windows 11 או מ-Windows 10</td></tr>
<tr><td>מערכת ההפעלה של שרת ה-WDS</td><td>Windows Server 2025 (התצורה הרגילה במעבדה שלי)</td></tr>
<tr><td>‏Boot Image להתקנה (מגיע לבחירת הדיסק)</td><td>בדרך כלל <code>boot.wim</code> ממדיית ההתקנה של Windows Server 2022</td></tr>
<tr><td>‏Capture Image</td><td>נוצר מאותו <code>boot.wim</code> של Windows Server 2022, כרשומה נפרדת ב-WDS. אחרי Sysprep רק ה-Capture Image מופעל לאתחול ה-PXE הבא.</td></tr>
<tr><td>מספרי Build ועדכון מדויקים</td><td>לא צוין</td></tr>
</tbody></table></div>
<div class="nextprev"><a class="btn btn-line" href="[[guide]]">[[ui:to_guide]]</a><a class="btn btn-line" href="[[home]]">[[ui:to_home]]</a></div>
'''),
    ],
)
