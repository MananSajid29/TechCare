"""TechCare expert knowledge base: categories, symptoms, red flags and diagnostic rules.

Rule fields
-----------
id          unique identifier (PREFIX-NN)
category    one of CATEGORIES
problem     short title of the suggested cause
description why the cause is plausible
symptoms    {symptom_id: integer weight}  (evidence that supports the rule)
excludes    {symptom_id: integer penalty} (evidence that argues against the rule)
solutions   ordered, safe actions
priority    High | Medium | Low   (how soon the user should act)
severity    1-5                   (potential damage / data-loss impact)
difficulty  Easy | Moderate | Technician
minutes     rough time needed for the first action
devices     optional list of device types the rule applies to
warning     optional safety warning shown with the rule
"""

DEVICE_TYPES = ["Laptop", "Desktop PC", "All-in-one PC", "Not sure"]
OPERATING_SYSTEMS = ["Windows 11", "Windows 10", "macOS", "Linux", "Other / not sure"]

CATEGORY_INFO = {
    "Power": {"icon": "🔌", "blurb": "Won't start, charging, shutdowns, restarts"},
    "Performance": {"icon": "⚡", "blurb": "Slow, freezing, noisy fans, pop-ups"},
    "Display": {"icon": "🖥️", "blurb": "No signal, flicker, artifacts, colours"},
    "Network": {"icon": "📶", "blurb": "Wi-Fi, Ethernet, slow or no internet"},
    "Audio": {"icon": "🔊", "blurb": "Speakers, microphone, Bluetooth audio"},
    "Storage": {"icon": "💾", "blurb": "Drive noises, missing files, slow copying"},
    "Peripherals": {"icon": "⌨️", "blurb": "Keyboard, mouse, USB, printer, webcam"},
    "Software": {"icon": "🧩", "blurb": "Blue screens, boot loops, crashes, updates"},
    "Security": {"icon": "🛡️", "blurb": "Malware, hijacked browser, scams, accounts"},
}
CATEGORIES = list(CATEGORY_INFO)

SYMPTOMS = {
    "Power": {
        "no_power": "Computer does not turn on",
        "no_light": "No power or charging light",
        "fan_black": "Fan runs but screen stays black",
        "shutdown": "Computer shuts down unexpectedly",
        "beep": "Beep sounds during startup",
        "not_charging": "Laptop battery does not charge",
        "restart": "Computer restarts on its own",
        "battery_drain": "Battery drains unusually fast",
        "hot": "Case or keyboard feels very hot",
    },
    "Performance": {
        "slow_start": "Computer takes a long time to start",
        "slow_apps": "Applications respond slowly",
        "fan_loud": "Fan is constantly loud",
        "storage": "Storage space is almost full",
        "freeze": "Computer frequently freezes",
        "popups": "Unexpected pop-ups or browser redirects",
        "ram_high": "Memory usage is always very high",
        "after_update": "Slowness began after an update or new software",
        "old_pc": "Computer is more than five years old",
    },
    "Display": {
        "no_signal": "Monitor says No Signal",
        "flicker": "Screen flickers",
        "dim": "Screen is unusually dim",
        "external": "External monitor works but built-in screen does not",
        "artifacts": "Strange lines, blocks, or visual artifacts",
        "wrong_res": "Wrong resolution or stretched display",
        "color_tint": "Colours look wrong or tinted",
        "impact": "Dark patches or lines appeared after a knock or drop",
    },
    "Network": {
        "no_wifi": "Wi-Fi network is not visible",
        "no_internet": "Connected to Wi-Fi but no internet",
        "slow_net": "Internet is unusually slow",
        "disconnect": "Connection frequently disconnects",
        "one_site": "Only one website or service does not load",
        "no_ethernet": "Ethernet cable connected but no link",
        "limited": "'Limited connectivity' or warning icon on network",
        "vpn": "Problem started after turning on a VPN or proxy",
        "all_devices": "Other devices on the same network are also affected",
        "one_device": "Only this computer is affected; other devices work",
    },
    "Audio": {
        "no_sound": "No sound from speakers or headphones",
        "low_sound": "Sound is very low or distorted",
        "mic": "Microphone is not detected",
        "one_app": "Sound fails in only one application",
        "crackle": "Crackling or popping sound",
        "bt": "Bluetooth audio device will not connect",
        "echo": "Echo or feedback during calls",
    },
    "Storage": {
        "disk_noise": "Clicking or grinding noise from the drive",
        "file_corrupt": "Files are missing or corrupted",
        "disk_100": "Disk usage stays at 100%",
        "drive_missing": "Drive is not detected",
        "slow_copy": "File copying is very slow",
        "format_prompt": "External drive asks to be formatted",
    },
    "Peripherals": {
        "kb_dead": "Keyboard is not responding",
        "mouse_dead": "Mouse or touchpad is not responding",
        "usb_none": "USB device is not recognised",
        "printer_offline": "Printer shows offline or will not print",
        "print_quality": "Printed pages are faded or streaked",
        "cam_no": "Webcam not detected or shows a black image",
        "keys_wrong": "Keys type the wrong characters",
    },
    "Software": {
        "bsod": "Blue screen or system crash error",
        "boot_loop": "Stuck on startup or repeated restart loop",
        "app_crash": "One application keeps crashing",
        "update_fail": "System updates fail to install",
        "no_os": "'Operating system not found' message",
        "driver_err": "Device warning icon or driver error",
    },
    "Security": {
        "ransom": "Files are locked and a ransom message appears",
        "unknown_login": "Unrecognised sign-in alerts on your accounts",
        "browser_hijack": "Home page or search engine changed by itself",
        "av_off": "Antivirus or firewall turned itself off",
        "fake_calls": "Pop-up tells you to call a 'support' number",
    },
}

# Safety red flags: shown before diagnosis; any one triggers a Critical alert.
RED_FLAGS = {
    "rf_smoke": ("Smoke or sparks from the device", "Unplug only if it is safe to do so, move away and do not use the device."),
    "rf_burn": ("Burning or chemical smell", "Power off, unplug if safe and stop using the device."),
    "rf_liquid": ("Liquid was spilled on the device", "Power off immediately, unplug, do not turn it on and seek service."),
    "rf_swollen": ("Battery looks swollen or case is bulging", "Stop charging and using it. Swollen batteries can ignite; seek service."),
    "rf_wire": ("Exposed or damaged wiring or a melted plug", "Stop using the cable or adapter and replace it."),
    "rf_hotburn": ("Device too hot to touch", "Power off, unplug and let it cool in a ventilated area."),
}


def _r(id, category, problem, description, symptoms, solutions, priority="Medium",
       severity=2, difficulty="Easy", minutes=10, excludes=None, devices=None, warning=None, **details):
    rule = {"id": id, "category": category, "problem": problem, "description": description,
            "symptoms": symptoms, "solutions": solutions, "priority": priority,
            "severity": severity, "difficulty": difficulty, "minutes": minutes}
    if excludes:
        rule["excludes"] = excludes
    if devices:
        rule["devices"] = devices
    if warning:
        rule["warning"] = warning
    rule.update(dict(likelihood="Common", os=["Any"], tools_needed=[], prerequisites="Save open work if safe.", estimated_cost="Free", data_loss_risk="Low", when_to_call_technician="Seek qualified service if the recommended checks do not resolve the issue.", prevention_tips=["Keep supported software updated.", "Maintain current backups."], verification_step="Repeat the original task and check whether the symptom returns.", related_rules=[], sources=[]))
    rule.update(details)
    return rule


RULES = [
    # ---------------------------------------------------------------- Power
    _r("PWR-01", "Power", "Power adapter, cable, or power supply issue",
       "The symptoms suggest that the computer may not be receiving stable power.",
       {"no_power": 3, "no_light": 3},
       ["Check that the power cable is firmly connected at both ends.", "Test the wall outlet with another working device.",
        "If safe, try a compatible known-good adapter.", "Have a desktop power supply inspected by a technician."],
       "High", 3, "Easy", 10, warning="Never open a power supply or adapter."),
    _r("PWR-02", "Power", "Battery or charging circuit issue",
       "Charging symptoms may indicate a battery, adapter, charging-port, or charging-circuit problem.",
       {"not_charging": 3, "no_light": 1},
       ["Check the adapter and cable for visible damage.", "Use only a compatible charger with the correct rating.",
        "Do not insert metal objects into the charging port.", "If the battery is swollen or hot, stop using the device and seek service."],
       "High", 3, "Moderate", 15, devices=["Laptop", "All-in-one PC"]),
    _r("PWR-03", "Power", "Possible overheating",
       "Unexpected shutdowns, hot surfaces and loud fans can indicate thermal protection.",
       {"shutdown": 3, "fan_loud": 2, "hot": 2},
       ["Place the computer on a hard, flat surface.", "Keep air vents clear.", "Allow the device to cool.",
        "Ask a technician to inspect the cooling system if shutdowns continue."],
       "High", 4, "Moderate", 20),
    _r("PWR-04", "Power", "Startup hardware or display initialization issue",
       "A running fan with a black screen or startup beeps can indicate a hardware initialization problem.",
       {"fan_black": 3, "beep": 2},
       ["Disconnect external USB devices and restart once.", "Check monitor input and brightness.",
        "Note any beep pattern and consult the manufacturer's support guide.", "Have memory and display hardware checked by a technician."],
       "Medium", 3, "Technician", 30),
    _r("PWR-05", "Power", "Worn-out battery",
       "Rapid battery drain, sudden shutdowns and poor charging are typical of an aged battery.",
       {"battery_drain": 3, "not_charging": 1, "shutdown": 1},
       ["Check battery health in system settings or the manufacturer's utility.", "Reduce screen brightness and close background apps.",
        "Replace the battery with an official part if capacity is low.", "Do not use unofficial chargers."],
       "Medium", 2, "Moderate", 20, devices=["Laptop"]),
    _r("PWR-06", "Power", "Unstable power supply or failing memory",
       "Random restarts often come from an under-performing power supply, overheating, or faulty RAM.",
       {"restart": 3, "beep": 1, "shutdown": 1, "hot": 1},
       ["Run the built-in memory diagnostic tool.", "Reseat RAM only if you are comfortable and the computer is unplugged.",
        "Check temperatures and vent cleanliness.", "Have the power supply tested by a technician."],
       "High", 4, "Technician", 30),
    # ---------------------------------------------------------- Performance
    _r("PER-01", "Performance", "Insufficient free storage",
       "Low available storage can reduce performance and prevent updates or temporary files from being created.",
       {"storage": 3, "slow_start": 1, "slow_apps": 1},
       ["Review storage usage in system settings.", "Uninstall applications you no longer use.",
        "Move personal files only after backing them up.", "Use the operating system's built-in storage cleanup tool."],
       "Medium", 2, "Easy", 15),
    _r("PER-02", "Performance", "Too many startup apps or background processes",
       "Many programs running at startup can slow boot and application response.",
       {"slow_start": 3, "slow_apps": 2, "freeze": 1},
       ["Review startup applications in Task Manager or system settings.", "Disable only apps you recognize and do not need at startup.",
        "Restart and compare startup time.", "Install operating-system updates from official settings."],
       "Medium", 1, "Easy", 10),
    _r("PER-03", "Performance", "Possible overheating or thermal throttling",
       "A constantly loud fan with slow performance may indicate heat-related throttling.",
       {"fan_loud": 3, "slow_apps": 1, "freeze": 1, "hot": 2},
       ["Ensure vents are not blocked.", "Use the computer on a hard surface.", "Close demanding applications.",
        "Seek cooling-system service if the fan remains loud."],
       "Medium", 3, "Moderate", 20),
    _r("PER-04", "Performance", "Possible unwanted software or browser adware",
       "Unexpected pop-ups or redirects can be signs of unwanted extensions or software.",
       {"popups": 3, "slow_apps": 1},
       ["Avoid clicking suspicious pop-ups.", "Remove browser extensions you do not recognize.",
        "Run the operating system's built-in security scan.", "Download software only from official sources."],
       "High", 3, "Easy", 20),
    _r("PER-05", "Performance", "Not enough memory (RAM)",
       "Constantly high memory use makes the system swap to disk, causing slowness and freezes.",
       {"ram_high": 3, "slow_apps": 2, "freeze": 1, "old_pc": 1},
       ["Open Task Manager / Activity Monitor and sort by memory.", "Close browser tabs and unused apps.",
        "Check whether your model supports a RAM upgrade.", "Restart to clear leaked memory."],
       "Medium", 2, "Moderate", 20),
    _r("PER-06", "Performance", "Aging hardware or mechanical hard drive",
       "Older computers, especially with spinning hard drives, start and open apps slowly.",
       {"old_pc": 2, "slow_start": 2, "slow_apps": 1},
       ["Check whether the main drive is an SSD or a hard disk.", "Back up important data.",
        "Consider an SSD upgrade or RAM upgrade.", "Keep the system updated and remove unused software."],
       "Low", 2, "Technician", 60),
    _r("PER-07", "Performance", "Recent update or software conflict",
       "Slowness that began right after an update or install suggests a conflict or incompatible driver.",
       {"after_update": 3, "freeze": 1, "slow_apps": 1},
       ["Uninstall the most recently installed software.", "Use System Restore (Windows) or Time Machine (macOS) if available.",
        "Check the vendor site for a patch.", "Update drivers from official sources."],
       "Medium", 2, "Moderate", 25),
    # -------------------------------------------------------------- Display
    _r("DSP-01", "Display", "Monitor connection or input-source issue",
       "A No Signal message often means the monitor is not receiving a video signal.",
       {"no_signal": 3},
       ["Confirm the monitor is powered on.", "Select the correct monitor input source.",
        "Reconnect the video cable at both ends.", "Try a known-good cable or display port."],
       "Medium", 2, "Easy", 10),
    _r("DSP-02", "Display", "Display cable, panel, or refresh-rate issue",
       "Flickering may relate to a loose cable, driver, refresh-rate setting, or panel fault.",
       {"flicker": 3, "dim": 1},
       ["Restart and check whether flickering remains.", "Reconnect an external display cable if used.",
        "Check brightness and refresh-rate settings.", "Update graphics drivers from the manufacturer's support page."],
       "Medium", 2, "Easy", 15),
    _r("DSP-03", "Display", "Built-in display hardware may need inspection",
       "If an external monitor works but the built-in display does not, the internal panel or connection may be involved.",
       {"external": 3, "dim": 1, "flicker": 1},
       ["Adjust brightness using the keyboard or settings.", "Restart and check the display before signing in.",
        "Back up important data if using an external monitor.", "Have the internal display cable and panel inspected."],
       "Medium", 3, "Technician", 30, devices=["Laptop", "All-in-one PC"]),
    _r("DSP-04", "Display", "Graphics hardware or driver issue",
       "Visual artifacts can be associated with drivers, overheating, or graphics hardware faults.",
       {"artifacts": 3, "flicker": 1},
       ["Restart and check whether artifacts appear during startup.", "Install graphics updates from the manufacturer's official site.",
        "Ensure vents are clear.", "Seek professional diagnosis if artifacts persist."],
       "High", 3, "Moderate", 25),
    _r("DSP-05", "Display", "Resolution or graphics-driver setting problem",
       "A stretched or blurry picture is usually a scaling, resolution or missing-driver problem.",
       {"wrong_res": 3, "artifacts": 1},
       ["Open display settings and choose the recommended resolution.", "Set scaling to the recommended value.",
        "Reinstall the graphics driver from the manufacturer.", "Check that the cable supports the resolution."],
       "Low", 1, "Easy", 10),
    _r("DSP-06", "Display", "Physical panel damage",
       "Dark patches or lines after an impact are typically caused by cracked or damaged panel layers.",
       {"impact": 3, "artifacts": 2, "flicker": 1},
       ["Stop using the screen to avoid worsening the damage.", "Connect an external monitor to access data and back up.",
        "Do not press on the damaged area.", "Have the panel replaced by a qualified technician."],
       "High", 3, "Technician", 60, warning="Cracked glass can cut; handle with care."),
    _r("DSP-07", "Display", "Colour profile or video-cable fault",
       "Tinted colours often come from a loose cable pin, a wrong colour profile, or night-light settings.",
       {"color_tint": 3, "flicker": 1},
       ["Turn off Night Light / True Tone / colour filters.", "Reset the colour profile in display settings.",
        "Reseat or replace the video cable.", "Test with another monitor."],
       "Low", 1, "Easy", 10),
    # -------------------------------------------------------------- Network
    _r("NET-01", "Network", "Wi-Fi adapter, wireless switch, or driver issue",
       "If no wireless networks are visible, the adapter may be disabled or not functioning correctly.",
       {"no_wifi": 3, "disconnect": 1, "one_device": 2}, 
       ["Ensure Airplane Mode is off and Wi-Fi is enabled.", "Restart the router and computer.",
        "Check whether other devices can see the network.", "Use the manufacturer's official support page for driver updates."],
       "Medium", 2, "Easy", 15, excludes={"all_devices": 2}),
    _r("NET-02", "Network", "Router or internet service interruption",
       "A Wi-Fi connection without internet may be caused by the router, modem, or internet provider.",
       {"no_internet": 3, "disconnect": 1, "all_devices": 2},
       ["Check whether other devices also lack internet.", "Restart the router normally.",
        "Check your provider's outage information.", "Contact the provider if all devices are affected."],
       "Medium", 2, "Easy", 10, excludes={"one_device": 2}),
    _r("NET-03", "Network", "Weak signal or network congestion",
       "Slow speeds and disconnections can be caused by weak signal, interference, or heavy network use.",
       {"slow_net": 3, "disconnect": 2},
       ["Move closer to the router and retest.", "Pause large downloads on other devices.", "Restart the router.",
        "Contact your provider if speeds remain unusually low."],
       "Low", 1, "Easy", 10),
    _r("NET-04", "Network", "Website-specific or browser issue",
       "If only one website fails, the issue may be limited to that service, browser cache, or DNS resolution.",
       {"one_site": 3},
       ["Try another browser or a private window.", "Check the site on another device or network.",
        "Clear the browser cache for that site.", "Wait and retry if the service itself may be unavailable."],
       "Low", 1, "Easy", 5, excludes={"all_devices": 1}),
    _r("NET-05", "Network", "IP address or DNS configuration problem",
       "A 'limited connectivity' warning usually means the computer did not get a valid IP address or DNS.",
       {"limited": 3, "no_internet": 2, "one_device": 1},
       ["Disconnect and reconnect to the network.", "Restart the computer and router.",
        "Run the network troubleshooter in system settings.", "Renew the IP address or try a public DNS in settings."],
       "Medium", 2, "Moderate", 15),
    _r("NET-06", "Network", "Ethernet cable or port fault",
       "No link on a wired connection is typically a damaged cable, a dead switch port or a disabled adapter.",
       {"no_ethernet": 3, "one_device": 1},
       ["Reseat the cable at both ends.", "Try a different cable and router port.", "Check the adapter is enabled in settings.",
        "Look for bent pins or dirt in the port."],
       "Medium", 2, "Easy", 10),
    _r("NET-07", "Network", "VPN or proxy misconfiguration",
       "Problems that started after enabling a VPN or proxy are often caused by that tunnel or its settings.",
       {"vpn": 3, "one_site": 1, "slow_net": 1},
       ["Disconnect the VPN and test again.", "Turn off any manual proxy in network settings.",
        "Try a different VPN server.", "Update or reinstall the VPN client."],
       "Low", 1, "Easy", 10),
    # ---------------------------------------------------------------- Audio
    _r("AUD-01", "Audio", "Output device or audio settings issue",
       "No sound may occur when the wrong output device is selected or audio is muted.",
       {"no_sound": 3, "one_app": 1},
       ["Check system volume and mute settings.", "Select the correct output device.",
        "Reconnect headphones or speakers.", "Test sound with another application."],
       "Medium", 1, "Easy", 5),
    _r("AUD-02", "Audio", "Audio driver or device connection issue",
       "Low or distorted audio can be related to the connected device, cable, or audio driver.",
       {"low_sound": 3, "no_sound": 1},
       ["Check speaker or headphone connections and volume.", "Test another headset or speaker if available.",
        "Restart the computer.", "Install audio-driver updates from the manufacturer's official page."],
       "Low", 1, "Easy", 15),
    _r("AUD-03", "Audio", "Microphone permission or input-device issue",
       "A microphone may not work if the wrong input is selected or application permission is disabled.",
       {"mic": 3},
       ["Select the correct microphone in sound settings.", "Check microphone privacy permissions.",
        "Check any physical mute switch.", "Test the microphone in another application."],
       "Medium", 1, "Easy", 5),
    _r("AUD-04", "Audio", "Application-specific audio setting",
       "If sound fails in one application only, its internal settings or permissions may be responsible.",
       {"one_app": 3},
       ["Check the application's volume and output-device settings.", "Close and reopen the application.",
        "Check permissions and update it from its official source.", "Test audio in another application."],
       "Low", 1, "Easy", 5),
    _r("AUD-05", "Audio", "Bluetooth pairing or profile issue",
       "Bluetooth audio failures are commonly caused by stale pairings, low battery or a disabled adapter.",
       {"bt": 3, "no_sound": 1},
       ["Turn Bluetooth off and on.", "Remove the device and pair it again.", "Charge the headset.",
        "Move other Bluetooth devices away and retry."],
       "Low", 1, "Easy", 10),
    _r("AUD-06", "Audio", "Faulty jack, cable or speaker hardware",
       "Crackling or popping typically points to a loose connector, damaged cable or failing speaker.",
       {"crackle": 3, "low_sound": 1},
       ["Try different headphones or speakers.", "Wiggle-test the plug gently and clean the jack with a dry brush.",
        "Disable audio enhancements in sound settings.", "Seek repair if the built-in speakers crackle."],
       "Low", 1, "Moderate", 15),
    _r("AUD-07", "Audio", "Echo or feedback loop",
       "Echo during calls is usually speakers feeding back into the microphone.",
       {"echo": 3, "mic": 1},
       ["Use headphones.", "Lower speaker volume and mic gain.", "Enable echo cancellation in the call app.",
        "Make sure only one device is using the call audio."],
       "Low", 1, "Easy", 5),
    # -------------------------------------------------------------- Storage
    _r("STO-01", "Storage", "Failing internal drive",
       "Clicking noises, corrupted files and a drive that disappears are classic signs of drive failure.",
       {"disk_noise": 3, "file_corrupt": 2, "drive_missing": 2, "slow_copy": 1},
       ["Back up important data immediately.", "Run the manufacturer's drive health tool or SMART check.",
        "Avoid heavy use and do not run repair tools on a clicking drive.", "Replace the drive and restore from backup."],
       "High", 5, "Technician", 45, warning="Stop using a clicking drive; further use can destroy recoverable data."),
    _r("STO-02", "Storage", "Disk constantly at 100% usage",
       "A drive that is always busy points to background indexing, updates, antivirus scans or a slow drive.",
       {"disk_100": 3, "slow_copy": 1, "slow_apps": 1},
       ["Open Task Manager and see which process uses the disk.", "Pause indexing and update downloads for a while.",
        "Check drive health.", "Consider moving from a hard disk to an SSD."],
       "Medium", 2, "Moderate", 20),
    _r("STO-03", "Storage", "File-system error on external drive",
       "A prompt to format usually means the file system is damaged or was not removed safely.",
       {"format_prompt": 3, "drive_missing": 1},
       ["Do NOT format the drive.", "Try another USB port and computer.", "Run the system's disk check/first-aid tool.",
        "Use recovery software before formatting if data matters."],
       "High", 4, "Moderate", 30),
    _r("STO-04", "Storage", "USB port, cable or enclosure fault",
       "An undetected or slow external drive is often a poor cable, port or enclosure.",
       {"drive_missing": 3, "slow_copy": 1, "usb_none": 1},
       ["Try another cable and another USB port.", "Plug directly into the computer, not a hub.",
        "Check Disk Management / Disk Utility for the drive.", "Test the drive on another computer."],
       "Medium", 2, "Easy", 10),
    # ---------------------------------------------------------- Peripherals
    _r("PRP-01", "Peripherals", "Keyboard connection, battery, or driver issue",
       "A keyboard that stops responding is usually a dead battery, loose receiver or driver problem.",
       {"kb_dead": 3, "usb_none": 1},
       ["Replace batteries or charge a wireless keyboard.", "Reconnect the USB cable or receiver.",
        "Try another USB port.", "Restart; if still dead, test on another computer."],
       "Medium", 1, "Easy", 5),
    _r("PRP-02", "Peripherals", "Mouse or touchpad issue",
       "A dead mouse or touchpad commonly comes from batteries, a disabled touchpad or a dirty sensor.",
       {"mouse_dead": 3, "usb_none": 1},
       ["Check batteries or charge level.", "Look for a touchpad enable key (Fn combination).",
        "Clean the sensor and use a plain surface.", "Try another USB port or receiver."],
       "Medium", 1, "Easy", 5),
    _r("PRP-03", "Peripherals", "USB port or hub power issue",
       "When several devices are not recognised, a port, hub or driver is more likely at fault than the device.",
       {"usb_none": 3, "kb_dead": 1, "mouse_dead": 1},
       ["Plug the device directly into the computer.", "Try other USB ports and another cable.",
        "Restart and check Device Manager for USB errors.", "Disable USB power saving in power settings."],
       "Medium", 2, "Easy", 10),
    _r("PRP-04", "Peripherals", "Printer connection or print-queue problem",
       "An offline printer is usually a connection, queue or default-printer problem.",
       {"printer_offline": 3},
       ["Check that the printer is on and connected to the same network.", "Clear stuck jobs from the print queue.",
        "Set the printer as default and untick 'Use Printer Offline'.", "Reinstall the printer driver from the manufacturer."],
       "Low", 1, "Easy", 10),
    _r("PRP-05", "Peripherals", "Low ink/toner or clogged print head",
       "Faded or streaked printouts are normally low ink, toner or a dirty print head.",
       {"print_quality": 3},
       ["Check ink or toner levels.", "Run the printer's head-cleaning cycle.", "Use the correct paper type.",
        "Replace cartridges with compatible ones."],
       "Low", 1, "Easy", 10),
    _r("PRP-06", "Peripherals", "Webcam privacy or permission setting",
       "A black webcam image is often a privacy switch, a blocked permission or another app using it.",
       {"cam_no": 3},
       ["Check the physical privacy shutter or key.", "Allow camera access for the app in privacy settings.",
        "Close other apps that may be using the camera.", "Update the camera driver."],
       "Low", 1, "Easy", 5),
    _r("PRP-07", "Peripherals", "Keyboard layout or language setting",
       "Wrong characters are normally a layout or input-language mismatch.",
       {"keys_wrong": 3},
       ["Switch the input language shortcut (often Win+Space or Alt+Shift).", "Remove unused keyboard layouts.",
        "Check Num Lock / Caps Lock.", "Test in a plain text editor."],
       "Low", 1, "Easy", 5),
    # ------------------------------------------------------------- Software
    _r("SOF-01", "Software", "Corrupted system files or boot configuration",
       "Boot loops and startup failures often follow interrupted updates or corrupted system files.",
       {"boot_loop": 3, "no_os": 2, "bsod": 1},
       ["Use the recovery environment (Startup Repair).", "Boot into Safe Mode and remove recent changes.",
        "Run system file repair tools.", "Back up data from recovery before reinstalling."],
       "High", 4, "Moderate", 45),
    _r("SOF-02", "Software", "Driver or hardware conflict",
       "Blue screens with device warnings frequently trace back to faulty drivers or failing hardware.",
       {"bsod": 3, "driver_err": 2},
       ["Note the stop-code shown on the blue screen.", "Roll back or update the driver named in the error.",
        "Disconnect newly added hardware.", "Run a memory and disk health check."],
       "High", 3, "Moderate", 30),
    _r("SOF-03", "Software", "Application-specific fault",
       "If only one application crashes, the app or its settings are the likely cause.",
       {"app_crash": 3},
       ["Update the application from its official source.", "Restart the computer and reopen the app.",
        "Reset its settings or reinstall it.", "Check the vendor's known-issues page."],
       "Low", 1, "Easy", 10),
    _r("SOF-04", "Software", "Update failure",
       "Updates can fail because of low disk space, corrupted update cache or lost connectivity.",
       {"update_fail": 3, "storage": 1},
       ["Free at least 10 GB of disk space.", "Restart and try again on a stable connection.",
        "Run the built-in update troubleshooter.", "Install pending updates one at a time."],
       "Medium", 2, "Easy", 20),
    _r("SOF-05", "Software", "Boot drive not found",
       "'OS not found' can be a boot-order setting, damaged boot record or a disconnected or failing drive.",
       {"no_os": 3, "drive_missing": 1, "beep": 1},
       ["Remove USB drives and discs, then restart.", "Check the boot order in BIOS/UEFI.",
        "Check whether the drive is detected in BIOS.", "Use recovery media to repair the boot record."],
       "High", 4, "Technician", 40),
    # ------------------------------------------------------------- Security
    _r("SEC-01", "Security", "Possible ransomware infection",
       "Locked files with a payment demand are the hallmark of ransomware.",
       {"ransom": 3, "file_corrupt": 1},
       ["Disconnect from Wi-Fi and unplug the network cable now.", "Do not pay the ransom and do not delete anything.",
        "Do not use external backups on the infected computer.", "Contact a professional or your national cyber-incident service."],
       "High", 5, "Technician", 60, warning="Isolate the device from every network immediately."),
    _r("SEC-02", "Security", "Possible account compromise",
       "Unrecognised sign-ins may mean a password has leaked or been guessed.",
       {"unknown_login": 3, "browser_hijack": 1},
       ["Change the password from a trusted device.", "Turn on two-factor authentication.",
        "Sign out all other sessions.", "Check recovery email and phone for changes."],
       "High", 4, "Easy", 20),
    _r("SEC-03", "Security", "Browser hijacker or unwanted extension",
       "A changed home page or search engine usually comes from an unwanted extension or bundled software.",
       {"browser_hijack": 3, "popups": 2},
       ["Remove unknown extensions.", "Reset browser settings.", "Uninstall recently added unknown software.",
        "Run a full security scan."],
       "High", 3, "Easy", 20),
    _r("SEC-04", "Security", "Technical-support scam",
       "Pop-ups that demand you call a number are scams, not real system alerts.",
       {"fake_calls": 3, "popups": 1},
       ["Do not call the number or allow remote access.", "Close the browser (force-quit if needed).",
        "Clear notifications and extensions from the browser.", "If you paid or gave access, contact your bank and change passwords."],
       "High", 4, "Easy", 10),
    _r("SEC-05", "Security", "Malware disabling protection",
       "Security software that turns itself off may have been tampered with by malware.",
       {"av_off": 3, "slow_apps": 1, "popups": 1},
       ["Re-enable protection from the operating system's security settings.", "Run an offline or boot-time scan.",
        "Update the operating system.", "Seek help if protection cannot be re-enabled."],
       "High", 4, "Moderate", 40),
]

CATEGORY_INFO['Gaming & Graphics'] = {'icon': '🎮', 'blurb': 'GPU and game rendering'}
SYMPTOMS['Gaming & Graphics'] = {}
SYMPTOMS['Gaming & Graphics'].update({'ext_1_a': 'Game frame rate stays at a fixed limit', 'ext_1_b': 'Frame rate matches refresh rate'})
RULES.append(_r('X1-01', 'Gaming & Graphics', 'Frame rate cap', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_1_a': 3, 'ext_1_b': 2}, ["Check the game's frame limiter and vertical sync settings.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_2_a': 'Game stutters after a graphics update', 'ext_2_b': 'Stutter decreases on repeated visits'})
RULES.append(_r('X1-02', 'Gaming & Graphics', 'Shader compilation', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_2_a': 3, 'ext_2_b': 2}, ['Allow the game to finish its built-in shader preparation.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_3_a': 'Game stutters with high texture quality', 'ext_3_b': 'Lower textures improve smoothness'})
RULES.append(_r('X1-03', 'Gaming & Graphics', 'Texture memory pressure', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_3_a': 3, 'ext_3_b': 2}, ['Reduce texture quality one level.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_4_a': 'Game crashes when overlay appears', 'ext_4_b': 'Game works with overlay disabled'})
RULES.append(_r('X1-04', 'Gaming & Graphics', 'Game overlay conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_4_a': 3, 'ext_4_b': 2}, ['Disable optional game overlays one at a time.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_5_a': 'Games crash after graphics driver update', 'ext_5_b': 'Several games fail after the same update'})
RULES.append(_r('X1-05', 'Gaming & Graphics', 'Graphics driver regression', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_5_a': 3, 'ext_5_b': 2}, ["Check the GPU vendor's supported driver rollback instructions.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_6_a': 'Game uses integrated graphics', 'ext_6_b': 'Dedicated GPU remains idle'})
RULES.append(_r('X1-06', 'Gaming & Graphics', 'Wrong graphics adapter', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_6_a': 3, 'ext_6_b': 2}, ['Choose the high performance GPU in supported graphics settings.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_7_a': 'HDR game looks washed out', 'ext_7_b': 'SDR desktop looks normal'})
RULES.append(_r('X1-07', 'Gaming & Graphics', 'HDR configuration', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_7_a': 3, 'ext_7_b': 2}, ['Check display HDR calibration and game HDR settings.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_8_a': 'Game controller buttons are mapped incorrectly', 'ext_8_b': 'Other games recognize controller correctly'})
RULES.append(_r('X1-08', 'Gaming & Graphics', 'Controller mapping conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_8_a': 3, 'ext_8_b': 2}, ["Reset the affected game's controller mapping.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_9_a': 'One game fails loading a level', 'ext_9_b': 'Built-in file verification reports errors'})
RULES.append(_r('X1-09', 'Gaming & Graphics', 'Game file corruption', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_9_a': 3, 'ext_9_b': 2}, ['Use the official launcher file verification feature.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Gaming & Graphics'].update({'ext_10_a': 'Game reports unsupported graphics API', 'ext_10_b': 'GPU lacks required feature in game requirements'})
RULES.append(_r('X1-10', 'Gaming & Graphics', 'Unsupported graphics feature', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_10_a': 3, 'ext_10_b': 2}, ['Compare the GPU specifications with official game requirements.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Browser & Email'] = {'icon': '🌐', 'blurb': 'Web browsing and mail'}
SYMPTOMS['Browser & Email'] = {}
SYMPTOMS['Browser & Email'].update({'ext_11_a': 'Web pages fail in normal browser mode', 'ext_11_b': 'Private window loads the same page'})
RULES.append(_r('X2-11', 'Browser & Email', 'Browser extension conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_11_a': 3, 'ext_11_b': 2}, ['Disable optional extensions individually.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_12_a': 'Website login loops', 'ext_12_b': 'Site reports blocked cookies'})
RULES.append(_r('X2-12', 'Browser & Email', 'Cookie restriction', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_12_a': 3, 'ext_12_b': 2}, ['Review cookie permissions for the trusted site only.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_13_a': 'Website shows outdated layout', 'ext_13_b': 'Fresh browser profile shows correct layout'})
RULES.append(_r('X2-13', 'Browser & Email', 'Browser cache mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_13_a': 3, 'ext_13_b': 2}, ['Clear cached files for the affected site.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_14_a': 'Mailbox rejects incoming messages', 'ext_14_b': 'Provider reports mailbox full'})
RULES.append(_r('X2-14', 'Browser & Email', 'Mail quota reached', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_14_a': 3, 'ext_14_b': 2}, ['Review mailbox quota and archive backed-up messages.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_15_a': 'Email with attachment will not send', 'ext_15_b': 'Small plain text email sends successfully'})
RULES.append(_r('X2-15', 'Browser & Email', 'Mail attachment limit', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_15_a': 3, 'ext_15_b': 2}, ['Check the provider attachment size limit.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_16_a': 'Mail client repeatedly requests sign-in', 'ext_16_b': 'Webmail login works'})
RULES.append(_r('X2-16', 'Browser & Email', 'Expired mail authorization', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_16_a': 3, 'ext_16_b': 2}, ["Reconnect the account using the provider's official sign-in flow.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_17_a': 'Expected email appears in junk', 'ext_17_b': 'Sender messages match a mail filter'})
RULES.append(_r('X2-17', 'Browser & Email', 'Mail filter misrouting', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_17_a': 3, 'ext_17_b': 2}, ['Review junk and inbox filtering rules.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Browser & Email'].update({'ext_18_a': 'Website notifications appear on desktop', 'ext_18_b': 'Browser lists unwanted site permissions'})
RULES.append(_r('X2-18', 'Browser & Email', 'Browser notification permission', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_18_a': 3, 'ext_18_b': 2}, ['Revoke notification permission for unwanted sites.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Bluetooth & Wireless'] = {'icon': '📡', 'blurb': 'Pairing and radio connectivity'}
SYMPTOMS['Bluetooth & Wireless'] = {}
SYMPTOMS['Bluetooth & Wireless'].update({'ext_19_a': 'Previously paired accessory will not reconnect', 'ext_19_b': 'Accessory connects to another host'})
RULES.append(_r('X3-19', 'Bluetooth & Wireless', 'Bluetooth pairing record stale', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_19_a': 3, 'ext_19_b': 2}, ['Remove the old pairing and pair again using manufacturer instructions.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Bluetooth & Wireless'].update({'ext_20_a': 'Wireless accessory disconnects repeatedly', 'ext_20_b': 'Accessory reports low battery'})
RULES.append(_r('X3-20', 'Bluetooth & Wireless', 'Bluetooth accessory battery low', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_20_a': 3, 'ext_20_b': 2}, ['Charge the accessory using its approved charger.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Bluetooth & Wireless'].update({'ext_21_a': 'Headset connects to wrong computer', 'ext_21_b': 'Second paired device is active'})
RULES.append(_r('X3-21', 'Bluetooth & Wireless', 'Bluetooth multipoint conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_21_a': 3, 'ext_21_b': 2}, ['Disconnect the accessory from the other host.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Bluetooth & Wireless'].update({'ext_22_a': 'Wireless mouse skips near USB hub', 'ext_22_b': 'Mouse works farther from hub'})
RULES.append(_r('X3-22', 'Bluetooth & Wireless', 'Wireless interference', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_22_a': 3, 'ext_22_b': 2}, ['Move the receiver away from the hub.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Bluetooth & Wireless'].update({'ext_23_a': 'Wireless radios are unavailable', 'ext_23_b': 'Airplane mode indicator is active'})
RULES.append(_r('X3-23', 'Bluetooth & Wireless', 'Airplane mode enabled', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_23_a': 3, 'ext_23_b': 2}, ['Turn off airplane mode if wireless use is permitted.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Bluetooth & Wireless'].update({'ext_24_a': 'Bluetooth settings cannot discover devices', 'ext_24_b': 'Bluetooth adapter appears in system information'})
RULES.append(_r('X3-24', 'Bluetooth & Wireless', 'Bluetooth service unavailable', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_24_a': 3, 'ext_24_b': 2}, ['Restart the computer and check Bluetooth settings again.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Bluetooth & Wireless'].update({'ext_25_a': 'Accessory cannot join wireless network', 'ext_25_b': 'Accessory supports only a different Wi-Fi band'})
RULES.append(_r('X3-25', 'Bluetooth & Wireless', 'Wireless band incompatibility', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_25_a': 3, 'ext_25_b': 2}, ['Check supported bands in the accessory manual.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Printers & Scanners'] = {'icon': '🖨️', 'blurb': 'Printing and scanning'}
SYMPTOMS['Printers & Scanners'] = {}
SYMPTOMS['Printers & Scanners'].update({'ext_26_a': 'Print jobs remain queued', 'ext_26_b': 'Printer queue shows paused'})
RULES.append(_r('X4-26', 'Printers & Scanners', 'Paused print queue', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_26_a': 3, 'ext_26_b': 2}, ['Resume the queue in printer settings.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_27_a': 'Documents print on another printer', 'ext_27_b': 'Selected printer name differs from intended device'})
RULES.append(_r('X4-27', 'Printers & Scanners', 'Wrong default printer', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_27_a': 3, 'ext_27_b': 2}, ['Select the intended printer in the print dialog.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_28_a': 'Printer reports paper jam', 'ext_28_b': 'Paper is visible in accessible paper path'})
RULES.append(_r('X4-28', 'Printers & Scanners', 'Paper feed obstruction', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_28_a': 3, 'ext_28_b': 2}, ['Follow the printer manual for safe jam removal.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_29_a': 'Print output has missing colors', 'ext_29_b': 'Printer reports depleted ink'})
RULES.append(_r('X4-29', 'Printers & Scanners', 'Empty ink cartridge', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_29_a': 3, 'ext_29_b': 2}, ['Check cartridge levels and replace approved consumables if needed.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_30_a': 'Inkjet prints have repeated white bands', 'ext_30_b': 'Nozzle check pattern has gaps'})
RULES.append(_r('X4-30', 'Printers & Scanners', 'Clogged inkjet nozzles', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_30_a': 3, 'ext_30_b': 2}, ['Run the built-in nozzle check and recommended cleaning cycle.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_31_a': 'Scanner produces blank page', 'ext_31_b': 'Document is on glass but feeder selected'})
RULES.append(_r('X4-31', 'Printers & Scanners', 'Scanner source mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_31_a': 3, 'ext_31_b': 2}, ['Choose the correct scan source.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_32_a': 'Network printer appears offline', 'ext_32_b': 'Printer network status shows new address'})
RULES.append(_r('X4-32', 'Printers & Scanners', 'Printer address changed', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_32_a': 3, 'ext_32_b': 2}, ['Re-add the printer using operating system discovery.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Printers & Scanners'].update({'ext_33_a': 'Printer outputs unreadable characters', 'ext_33_b': 'Test page from printer itself is normal'})
RULES.append(_r('X4-33', 'Printers & Scanners', 'Print driver mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_33_a': 3, 'ext_33_b': 2}, ['Install the supported driver from the printer manufacturer.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Cloud & Sync'] = {'icon': '☁️', 'blurb': 'File synchronization'}
SYMPTOMS['Cloud & Sync'] = {}
SYMPTOMS['Cloud & Sync'].update({'ext_34_a': 'Cloud uploads stop', 'ext_34_b': 'Cloud account reports storage limit'})
RULES.append(_r('X5-34', 'Cloud & Sync', 'Cloud quota exhausted', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_34_a': 3, 'ext_34_b': 2}, ['Review account storage usage before removing any files.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Cloud & Sync'].update({'ext_35_a': 'Cloud files stop updating', 'ext_35_b': 'Sync client shows paused'})
RULES.append(_r('X5-35', 'Cloud & Sync', 'Sync paused', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_35_a': 3, 'ext_35_b': 2}, ['Resume synchronization on an approved network.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Cloud & Sync'].update({'ext_36_a': 'One file refuses to sync', 'ext_36_b': 'Sync client reports invalid filename'})
RULES.append(_r('X5-36', 'Cloud & Sync', 'File name restriction', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_36_a': 3, 'ext_36_b': 2}, ['Rename the file to a supported name.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Cloud & Sync'].update({'ext_37_a': 'Expected cloud folders are missing', 'ext_37_b': 'Client shows a different account'})
RULES.append(_r('X5-37', 'Cloud & Sync', 'Cloud account mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_37_a': 3, 'ext_37_b': 2}, ['Confirm the signed-in account without deleting local files.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Cloud & Sync'].update({'ext_38_a': 'Cloud file cannot open offline', 'ext_38_b': 'File has online-only status'})
RULES.append(_r('X5-38', 'Cloud & Sync', 'Online-only file unavailable', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_38_a': 3, 'ext_38_b': 2}, ['Reconnect and mark required files available offline.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Cloud & Sync'].update({'ext_39_a': 'Cloud folder contains conflicting copies', 'ext_39_b': 'File was edited on two devices'})
RULES.append(_r('X5-39', 'Cloud & Sync', 'Sync conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_39_a': 3, 'ext_39_b': 2}, ['Preserve both copies and compare changes before merging.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Cloud & Sync'].update({'ext_40_a': 'Shared cloud folder cannot open', 'ext_40_b': 'Owner changed sharing permissions'})
RULES.append(_r('X5-40', 'Cloud & Sync', 'Cloud permission revoked', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_40_a': 3, 'ext_40_b': 2}, ['Ask the owner to confirm access permissions.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Boot & BIOS'] = {'icon': '⚙️', 'blurb': 'Startup and firmware'}
SYMPTOMS['Boot & BIOS'] = {}
SYMPTOMS['Boot & BIOS'].update({'ext_41_a': 'Computer boots from removable media', 'ext_41_b': 'Boot menu lists USB before internal drive'})
RULES.append(_r('X6-41', 'Boot & BIOS', 'Wrong boot target', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_41_a': 3, 'ext_41_b': 2}, ['Disconnect unnecessary removable media before restarting.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Boot & BIOS'].update({'ext_42_a': 'Firmware date resets after shutdown', 'ext_42_b': 'Clock resets even after operating system time correction'})
RULES.append(_r('X6-42', 'Boot & BIOS', 'Firmware clock reset', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_42_a': 3, 'ext_42_b': 2}, ['Check manufacturer guidance for clock battery service.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Boot & BIOS'].update({'ext_43_a': 'Startup reports secure boot violation', 'ext_43_b': 'Issue began after installing another operating system'})
RULES.append(_r('X6-43', 'Boot & BIOS', 'Secure boot compatibility', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_43_a': 3, 'ext_43_b': 2}, ['Consult the operating system and device vendor compatibility instructions without disabling protection.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Boot & BIOS'].update({'ext_44_a': 'Startup asks for disk recovery key', 'ext_44_b': 'Firmware or hardware change preceded prompt'})
RULES.append(_r('X6-44', 'Boot & BIOS', 'Recovery key required', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_44_a': 3, 'ext_44_b': 2}, ['Retrieve the recovery key through the official account or organization administrator.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Boot & BIOS'].update({'ext_45_a': 'Firmware reports no bootable device', 'ext_45_b': 'Internal drive absent from firmware inventory'})
RULES.append(_r('X6-45', 'Boot & BIOS', 'Boot device absent', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_45_a': 3, 'ext_45_b': 2}, ['Stop repeated boot attempts and arrange drive assessment.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Boot & BIOS'].update({'ext_46_a': 'Computer fails startup after firmware update', 'ext_46_b': 'Vendor recovery indicator appears'})
RULES.append(_r('X6-46', 'Boot & BIOS', 'Firmware update interrupted', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_46_a': 3, 'ext_46_b': 2}, ["Follow the exact model's official firmware recovery guidance or contact support.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Boot & BIOS'].update({'ext_47_a': 'Startup hangs with dock connected', 'ext_47_b': 'Startup succeeds with dock removed'})
RULES.append(_r('X6-47', 'Boot & BIOS', 'External device startup conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_47_a': 3, 'ext_47_b': 2}, ['Disconnect nonessential external devices before startup.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Laptop Hardware'] = {'icon': '💻', 'blurb': 'Portable computer components'}
SYMPTOMS['Laptop Hardware'] = {}
SYMPTOMS['Laptop Hardware'].update({'ext_48_a': 'Laptop touchpad stops responding', 'ext_48_b': 'External mouse works and touchpad setting is off'})
RULES.append(_r('X7-48', 'Laptop Hardware', 'Touchpad disabled', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_48_a': 3, 'ext_48_b': 2}, ['Enable the touchpad in system settings.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
SYMPTOMS['Laptop Hardware'].update({'ext_49_a': 'Laptop keys produce unexpected characters', 'ext_49_b': 'Input language differs from keyboard layout'})
RULES.append(_r('X7-49', 'Laptop Hardware', 'Keyboard layout mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_49_a': 3, 'ext_49_b': 2}, ['Select the matching keyboard layout.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
SYMPTOMS['Laptop Hardware'].update({'ext_50_a': 'Laptop hinge makes grinding noise', 'ext_50_b': 'Display housing separates near hinge'})
RULES.append(_r('X7-50', 'Laptop Hardware', 'Hinge damage', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_50_a': 3, 'ext_50_b': 2}, ['Stop moving the lid and arrange qualified repair.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
SYMPTOMS['Laptop Hardware'].update({'ext_51_a': 'Laptop stops charging at a fixed percentage', 'ext_51_b': 'Vendor utility shows charge limit enabled'})
RULES.append(_r('X7-51', 'Laptop Hardware', 'Battery charge threshold', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_51_a': 3, 'ext_51_b': 2}, ["Review the manufacturer's battery conservation setting.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
SYMPTOMS['Laptop Hardware'].update({'ext_52_a': 'Laptop runtime has gradually shortened', 'ext_52_b': 'Battery health report indicates reduced capacity'})
RULES.append(_r('X7-52', 'Laptop Hardware', 'Worn laptop battery', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_52_a': 3, 'ext_52_b': 2}, ['Review the built-in battery health report.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
SYMPTOMS['Laptop Hardware'].update({'ext_53_a': 'Laptop camera shows black image', 'ext_53_b': 'Physical privacy shutter is closed'})
RULES.append(_r('X7-53', 'Laptop Hardware', 'Webcam privacy shutter', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_53_a': 3, 'ext_53_b': 2}, ['Open the camera privacy shutter when appropriate.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
SYMPTOMS['Laptop Hardware'].update({'ext_54_a': 'Laptop sleeps with lid open', 'ext_54_b': 'Sleep occurs when magnetic accessory is nearby'})
RULES.append(_r('X7-54', 'Laptop Hardware', 'Lid sensor issue', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_54_a': 3, 'ext_54_b': 2}, ['Move magnetic accessories away from the laptop.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=['Laptop']))
CATEGORY_INFO['Virtualization & Dev Tools'] = {'icon': '🧰', 'blurb': 'Development environments'}
SYMPTOMS['Virtualization & Dev Tools'] = {}
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_55_a': 'Virtual machine reports virtualization unavailable', 'ext_55_b': 'Host reports hardware virtualization disabled'})
RULES.append(_r('X8-55', 'Virtualization & Dev Tools', 'Virtualization unavailable', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_55_a': 3, 'ext_55_b': 2}, ['Consult the device vendor instructions for supported virtualization configuration.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_56_a': 'Virtual machine fails with insufficient memory', 'ext_56_b': 'Host memory is nearly exhausted'})
RULES.append(_r('X8-56', 'Virtualization & Dev Tools', 'VM memory allocation', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_56_a': 3, 'ext_56_b': 2}, ['Close unused host applications and reduce guest memory within supported limits.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_57_a': 'Guest operating system reports disk full', 'ext_57_b': 'Host still has free storage'})
RULES.append(_r('X8-57', 'Virtualization & Dev Tools', 'Virtual disk full', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_57_a': 3, 'ext_57_b': 2}, ['Review guest storage usage and back up important guest data.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_58_a': 'Container fails to bind a port', 'ext_58_b': 'Another local service uses the same port'})
RULES.append(_r('X8-58', 'Virtualization & Dev Tools', 'Container port conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_58_a': 3, 'ext_58_b': 2}, ['Choose an unused permitted local port.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_59_a': 'Python import fails after package installation', 'ext_59_b': 'Package is installed in a different interpreter'})
RULES.append(_r('X8-59', 'Virtualization & Dev Tools', 'Python environment mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_59_a': 3, 'ext_59_b': 2}, ['Select the intended virtual environment interpreter.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_60_a': 'Git remote rejects authentication', 'ext_60_b': 'Repository access works in official web interface'})
RULES.append(_r('X8-60', 'Virtualization & Dev Tools', 'Git authentication expired', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_60_a': 3, 'ext_60_b': 2}, ["Renew credentials using the hosting provider's official workflow.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
SYMPTOMS['Virtualization & Dev Tools'].update({'ext_61_a': 'Local development HTTPS reports expired certificate', 'ext_61_b': 'Certificate expiry date has passed'})
RULES.append(_r('X8-61', 'Virtualization & Dev Tools', 'Development certificate expired', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_61_a': 3, 'ext_61_b': 2}, ['Regenerate the development certificate using supported tooling.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Any'], likelihood="Occasional", devices=None))
CATEGORY_INFO['Mac & Linux'] = {'icon': '🐧', 'blurb': 'Platform-specific troubleshooting'}
SYMPTOMS['Mac & Linux'] = {}
SYMPTOMS['Mac & Linux'].update({'ext_62_a': 'Mac application cannot access microphone', 'ext_62_b': 'macOS privacy settings deny microphone access'})
RULES.append(_r('X9-62', 'Mac & Linux', 'macOS application permission', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_62_a': 3, 'ext_62_b': 2}, ['Grant microphone permission only to the trusted application.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['macOS'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_63_a': 'Mac storage remains occupied after deleting files', 'ext_63_b': 'Storage utility reports substantial system data'})
RULES.append(_r('X9-63', 'Mac & Linux', 'macOS storage snapshots', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_63_a': 3, 'ext_63_b': 2}, ['Review Apple storage management guidance and backup status.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['macOS'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_64_a': 'Mac slows immediately after login', 'ext_64_b': 'Problem disappears when optional login items are disabled'})
RULES.append(_r('X9-64', 'Mac & Linux', 'macOS login item conflict', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_64_a': 3, 'ext_64_b': 2}, ['Disable optional login items individually.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['macOS'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_65_a': 'Linux package manager reports lock held', 'ext_65_b': 'Another package manager process is active'})
RULES.append(_r('X9-65', 'Mac & Linux', 'Linux package lock', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_65_a': 3, 'ext_65_b': 2}, ['Wait for the active package operation to finish.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Linux'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_66_a': 'Linux reports failed mount at startup', 'ext_66_b': 'Configured removable volume is disconnected'})
RULES.append(_r('X9-66', 'Mac & Linux', 'Linux filesystem mount failure', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_66_a': 3, 'ext_66_b': 2}, ['Reconnect the expected volume and review mount configuration with an administrator.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Linux'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_67_a': 'Linux sound output uses wrong profile', 'ext_67_b': 'Audio settings show unexpected output profile'})
RULES.append(_r('X9-67', 'Mac & Linux', 'Linux audio output profile', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_67_a': 3, 'ext_67_b': 2}, ['Select the correct output profile in sound settings.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Linux'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_68_a': 'Linux application cannot write project folder', 'ext_68_b': 'Folder ownership differs from current user'})
RULES.append(_r('X9-68', 'Mac & Linux', 'Linux permissions mismatch', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_68_a': 3, 'ext_68_b': 2}, ['Review folder ownership and request appropriate access.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Linux'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_69_a': 'Linux application fails screen sharing', 'ext_69_b': 'Application reports unsupported display capture backend'})
RULES.append(_r('X9-69', 'Mac & Linux', 'Linux display server compatibility', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_69_a': 3, 'ext_69_b': 2}, ['Check application support for the current desktop session.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Linux'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_70_a': 'Linux hardware stops working after kernel update', 'ext_70_b': 'Previous supported kernel works'})
RULES.append(_r('X9-70', 'Mac & Linux', 'Linux kernel regression', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_70_a': 3, 'ext_70_b': 2}, ["Use the distribution's documented previous-kernel boot option.", 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['Linux'], likelihood="Occasional", devices=None))
SYMPTOMS['Mac & Linux'].update({'ext_71_a': 'Mac external display shows incorrect scaling', 'ext_71_b': 'Display settings show unexpected resolution'})
RULES.append(_r('X9-71', 'Mac & Linux', 'macOS external display mode', 'This cause is plausible when the reported behavior is accompanied by the distinguishing observation.', {'ext_71_a': 3, 'ext_71_b': 2}, ['Choose a supported resolution in Displays settings.', 'Repeat the affected operation if it is safe to do so.', 'Contact the relevant vendor or qualified technician if the issue persists.'], os=['macOS'], likelihood="Occasional", devices=None))
SYMPTOMS["Gaming & Graphics"].update({'ext_72_a': 'Game cannot save progress', 'ext_72_b': 'Save folder reports access denied'})
RULES.append(_r("X1-72", "Gaming & Graphics", 'Game save permission', 'Save folder reports access denied', {'ext_72_a': 3, 'ext_72_b': 2}, ['Check the game save folder permissions.', 'Restart the game after saving work.', 'Contact official game support if the issue persists.']))
SYMPTOMS["Gaming & Graphics"].update({'ext_73_a': 'Online game cannot join matches', 'ext_73_b': 'Official status page reports outage'})
RULES.append(_r("X1-73", "Gaming & Graphics", 'Game server outage', 'Official status page reports outage', {'ext_73_a': 3, 'ext_73_b': 2}, ['Check the official service status and wait for recovery.', 'Restart the game after saving work.', 'Contact official game support if the issue persists.']))
SYMPTOMS["Gaming & Graphics"].update({'ext_74_a': 'Game sound uses wrong output', 'ext_74_b': 'Other applications use intended output'})
RULES.append(_r("X1-74", "Gaming & Graphics", 'Game audio device mismatch', 'Other applications use intended output', {'ext_74_a': 3, 'ext_74_b': 2}, ['Select the intended audio device in game settings.', 'Restart the game after saving work.', 'Contact official game support if the issue persists.']))
SYMPTOMS["Gaming & Graphics"].update({'ext_75_a': 'Game opens outside visible screen', 'ext_75_b': 'Windowed mode displays correctly'})
RULES.append(_r("X1-75", "Gaming & Graphics", 'Game resolution mismatch', 'Windowed mode displays correctly', {'ext_75_a': 3, 'ext_75_b': 2}, ['Choose a supported resolution in windowed mode.', 'Restart the game after saving work.', 'Contact official game support if the issue persists.']))
CATEGORIES[:] = list(CATEGORY_INFO)
for rule in RULES:
    if rule['id'] == 'PER-06':
        rule['symptoms']['old_pc'] = 3
    if rule['severity'] >= 4:
        rule['data_loss_risk'] = 'High'
    rule['related_rules'] = [other['id'] for other in RULES if other['category'] == rule['category'] and other['id'] != rule['id']][:2]



# Additional differential observations and targeted causes.
SYMPTOMS['Power'].update({ 'pro_1_a': 'Charging stops when the connector moves', 'pro_1_b': 'Charging resumes with a known-compatible adapter' })
RULES.append(_r('PWR-07', 'Power', 'Intermittent charging connection', 'Charging resumes with a known-compatible adapter', {'pro_1_a': 3, 'pro_1_b': 2}, ['Stop moving the connector and inspect the external cable for damage.', 'Have the charging port inspected if a compatible adapter does not resolve the issue.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Performance'].update({ 'pro_2_a': 'Computer slows only during large file transfers', 'pro_2_b': 'Task Manager shows high disk activity during the transfer' })
RULES.append(_r('PER-08', 'Performance', 'Storage workload contention', 'Task Manager shows high disk activity during the transfer', {'pro_2_a': 3, 'pro_2_b': 2}, ['Pause nonessential file transfers and observe system responsiveness.', 'Schedule large transfers when the computer is idle.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Display'].update({ 'pro_3_a': 'External monitor goes blank only when connected through a dock', 'pro_3_b': 'Direct connection to the monitor works normally' })
RULES.append(_r('DSP-08', 'Display', 'Dock display compatibility issue', 'Direct connection to the monitor works normally', {'pro_3_a': 3, 'pro_3_b': 2}, ['Connect the monitor directly using a supported cable.', 'Check the dock manufacturer’s compatibility and firmware guidance.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Network'].update({ 'pro_4_a': 'Internet fails only on a guest Wi-Fi network', 'pro_4_b': 'Guest network asks for browser sign-in' })
RULES.append(_r('NET-08', 'Network', 'Captive portal authentication required', 'Guest network asks for browser sign-in', {'pro_4_a': 3, 'pro_4_b': 2}, ['Open the network sign-in page using the operating system notification.', 'Verify the network identity before entering any credentials.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Audio'].update({ 'pro_5_a': 'Microphone works but recording is very quiet', 'pro_5_b': 'Input level meter barely moves while speaking' })
RULES.append(_r('AUD-08', 'Audio', 'Microphone input gain too low', 'Input level meter barely moves while speaking', {'pro_5_a': 3, 'pro_5_b': 2}, ['Select the intended microphone in sound settings.', 'Increase input gain gradually and test a short recording.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Storage'].update({ 'pro_6_a': 'USB drive disconnects during file transfers', 'pro_6_b': 'Drive works reliably with a different cable' })
RULES.append(_r('STO-05', 'Storage', 'Intermittent external storage cable', 'Drive works reliably with a different cable', {'pro_6_a': 3, 'pro_6_b': 2}, ['Stop transfers and safely eject the drive when possible.', 'Replace the cable with a compatible one and verify a small nonessential file transfer.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Peripherals'].update({ 'pro_7_a': 'Wireless mouse cursor jumps or stutters', 'pro_7_b': 'Mouse works normally on a plain matte surface' })
RULES.append(_r('PRP-08', 'Peripherals', 'Optical mouse tracking surface issue', 'Mouse works normally on a plain matte surface', {'pro_7_a': 3, 'pro_7_b': 2}, ['Clean the external sensor gently according to manufacturer guidance.', 'Use a plain matte mouse pad and test cursor movement.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Software'].update({ 'pro_8_a': 'Application cannot start because a runtime is missing', 'pro_8_b': 'Error identifies a missing supported runtime component' })
RULES.append(_r('SOF-06', 'Software', 'Missing application runtime dependency', 'Error identifies a missing supported runtime component', {'pro_8_a': 3, 'pro_8_b': 2}, ['Check the application vendor’s documented runtime requirements.', 'Install the required runtime only from its official publisher.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))
SYMPTOMS['Security'].update({ 'pro_9_a': 'Browser warns that a website certificate is not trusted', 'pro_9_b': 'Warning occurs on a single unfamiliar website' })
RULES.append(_r('SEC-06', 'Security', 'Untrusted website certificate', 'Warning occurs on a single unfamiliar website', {'pro_9_a': 3, 'pro_9_b': 2}, ['Close the website without proceeding past the certificate warning or entering credentials.', 'Confirm the website address through a trusted source or contact its administrator.', "Seek qualified assistance if the issue remains unresolved."], likelihood="Occasional", verification_step="Check whether the original observation persists after the recommended checks."))

ALL_SYMPTOMS = {sid: label for group in SYMPTOMS.values() for sid, label in group.items()}
SYMPTOM_CATEGORY = {sid: cat for cat, group in SYMPTOMS.items() for sid in group}

# Quick demo scenarios used by the interface and by the regression tests.
SCENARIOS = {
    "Dead computer": ["no_power", "no_light"],
    "Slow after startup": ["slow_start", "slow_apps"],
    "Black screen, fan spinning": ["fan_black", "beep"],
    "Wi-Fi connected, no internet": ["no_internet", "all_devices"],
    "Microphone missing": ["mic"],
    "Clicking hard drive": ["disk_noise", "file_corrupt"],
    "Phishing / scam pop-ups": ["fake_calls", "popups"],
}
