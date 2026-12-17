"""Curated official support destinations; never infer a specific driver package."""
DRIVER_RULES = {'PER-07','DSP-02','DSP-04','DSP-05','NET-01','AUD-02','PRP-01','PRP-04','PRP-06','SOF-02','X1-05','X4-33'}
GRAPHICS = {'DSP-02','DSP-04','DSP-05','X1-05'}
PRINTER = {'PRP-04','X4-33'}

def resources_for(result, os_name=''):
    rid = result.get('rule_id')
    if rid not in DRIVER_RULES:
        return []
    os_name = (os_name or '').lower()
    if 'mac' in os_name:
        return [('Apple Support — software updates and device support','https://support.apple.com/')]
    if 'linux' in os_name:
        return [('Ubuntu documentation (Ubuntu only)','https://help.ubuntu.com/'), ('Fedora documentation (Fedora only)','https://docs.fedoraproject.org/')]
    if 'windows' not in os_name:
        return []
    links = [('Microsoft Support — Windows Update and drivers','https://support.microsoft.com/windows')]
    if rid in PRINTER:
        links += [('HP printer support','https://support.hp.com/'),('Epson support','https://epson.com/Support'),('Brother support','https://support.brother.com/'),('Canon support','https://www.usa.canon.com/support')]
    else:
        links += [('Dell drivers and downloads','https://www.dell.com/support/home/'),('HP drivers and support','https://support.hp.com/'),('Lenovo support','https://support.lenovo.com/')]
        if rid in GRAPHICS:
            links += [('NVIDIA drivers','https://www.nvidia.com/Download/index.aspx'),('AMD drivers and support','https://www.amd.com/en/support'),('Intel download center','https://www.intel.com/content/www/us/en/download-center/home.html')]
    return links

DRIVER_GUIDANCE = 'A missing or faulty driver is only a possible cause. Identify the exact device model and operating system first. On Windows, check Device Manager for the affected device and Windows Update for compatible updates. Prefer the computer manufacturer for laptops. Use only the matching manufacturer below; avoid third-party driver updater tools.'
