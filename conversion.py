import re
import json
from typing import Dict, List, Any, Optional


class PCSpecsParser:
    """Extracteur généralisé de spécifications techniques pour PC portables"""

    def __init__(self):
        # Patterns pour l'écran
        self.screen_patterns = [
            r"Écran[:\s]+([^-\n]+?)(?:\s*[-]|$)",
            r"Display[:\s]+([^-\n]+?)(?:\s*[-]|$)",
            r"(\d+\.?\d*)[\"''′]\s*(?:[^-\n]+?)(?=\s*[-]|$)",
        ]

        # Patterns pour le processeur (AMÉLIORÉ)
        self.cpu_patterns = [
            r"Processeur[:\s]+([^-,\(\n]+?)(?:\s*[,\(]|(?=\s+[-]))",
            r"CPU[:\s]+([^-,\(\n]+?)(?:\s*[,\(]|(?=\s+[-]))",
            r"(?:Intel|AMD|Apple)\s+(?:Core\s+)?(?:i[3579]|Ryzen\s+[3579]|M[123]|N\d+|Celeron|Pentium|Athlon)[^\-,\(\n]*",
        ]

        # Patterns pour la fréquence CPU
        self.cpu_freq_patterns = [
            r"(?:up\s+to|jusqu'?à|max\.?|turbo)\s*([\d\.]+)\s*GHz",
            r"([\d\.]+)\s*GHz\s*(?:Turbo|Max|Boost)",
            r"@\s*([\d\.]+)\s*GHz",
        ]

        # Patterns pour le cache CPU
        self.cpu_cache_patterns = [
            r"(\d+)\s*Mo\s*(?:de\s+)?(?:mémoire\s+)?cache",
            r"(\d+)\s*MB\s*(?:L[123]\s+)?cache",
        ]

        # Patterns pour la RAM
        self.ram_patterns = [
            r"(?:Mémoire|RAM|Memory)[:\s]*(\d+)\s*Go(?:\s+(DDR\d+?|LPDDR\d+?))?",
            r"(\d+)\s*GB\s*(?:(DDR\d+?|LPDDR\d+?))?\s*(?:RAM|Memory)",
            r"(\d+)\s*(?:Go|GB)\s*(?:de\s+)?(?:(DDR\d+?|LPDDR\d+?))?\s*(?:RAM|Memory)?",
        ]

        # Patterns pour le stockage (FORTEMENT AMÉLIORÉ)
        self.storage_patterns = [
            # Format: "Disque SSD M.2 NVMe 256 Go"
            r"Disque\s+(?:dur\s+)?(?:SSD\s+)?(?:M\.2\s+)?(?:NVMe\s+)?(\d+)\s*(?:Go|GB|To|TB)(?:\s+(SSD|HDD|NVMe|M\.2|SATA))?",
            # Format: "SSD 512 Go"
            r"(?:SSD|HDD)\s+(?:M\.2\s+)?(?:NVMe\s+)?(\d+)\s*(?:Go|GB|To|TB)",
            # Format: "256 Go SSD M.2 NVMe"
            r"(\d+)\s*(?:Go|GB|To|TB)\s+(?:SSD|HDD)(?:\s+M\.2)?(?:\s+NVMe)?",
            # Format: "Stockage: 512 Go SSD"
            r"(?:Stockage|Storage)[:\s]*(\d+)\s*(?:Go|GB|To|TB)(?:\s+(SSD|HDD|NVMe|M\.2))?",
            # Format générique avec contexte
            r"(?:Disque\s+dur|Disque|Stockage|Storage)[:\s]*[^-]*?(\d+)\s*(?:Go|GB|To|TB)",
        ]

        # Patterns pour le GPU (AMÉLIORÉ)
        self.gpu_patterns = [
            r"Carte\s+graphique[:\s]*([^-\n]+?)(?:\s*[-]|$)",
            r"(?:GPU|Graphics)[:\s]*([^-\n]+?)(?:\s*[-]|$)",
            r"(?:NVIDIA|AMD|Intel)\s+(?:GeForce|Radeon|Arc|Iris|UHD|HD)[^-\n]*?(?:intégrée|dédiée|Graphics)?",
        ]

        # Patterns pour Wi-Fi
        self.wifi_patterns = [
            r"Wi-?Fi\s*(\d+)?(?:\s*[a-z]+)?",
            r"(?:802\.11\s*)?([a-z]+)\s*Wi-?Fi",
        ]

        # Patterns pour Bluetooth
        self.bluetooth_patterns = [
            r"Bluetooth\s*([\d\.]+)?",
            r"BT\s*([\d\.]+)?",
        ]

    def parse(self, description: str) -> Dict[str, Any]:
        """Parse la description et extrait les spécifications"""
        specs = {}

        # Écran
        screen = self._extract_screen(description)
        if screen:
            specs["screen"] = screen

        # Processeur
        cpu = self._extract_cpu(description)
        if cpu:
            specs.update(cpu)

        # RAM
        ram = self._extract_ram(description)
        if ram:
            specs.update(ram)

        # Stockage
        storage = self._extract_storage(description)
        if storage:
            specs.update(storage)

        # GPU
        gpu = self._extract_gpu(description)
        if gpu:
            specs["gpu_model"] = gpu

        # Système d'exploitation
        os = self._extract_os(description)
        if os:
            specs["operating_system"] = os

        # Options et ports
        options = self._extract_options(description)
        if options:
            specs["options"] = options

        ports = self._extract_ports(description)
        if ports:
            specs["ports"] = ports

        # Clavier
        keyboard = self._extract_keyboard(description)
        if keyboard:
            specs["keyboard"] = keyboard

        # Caméra
        camera = self._extract_camera(description)
        if camera:
            specs["camera"] = camera

        # Audio
        audio = self._extract_audio(description)
        if audio:
            specs["audio"] = audio

        # Couleur
        color = self._extract_color(description)
        if color:
            specs["color"] = color

        # Garantie
        warranty = self._extract_warranty(description)
        if warranty:
            specs["warranty"] = warranty

        # Accessoires
        accessories = self._extract_accessories(description)
        if accessories:
            specs["accessories"] = accessories

        # Description originale
        #specs["description"] = description.strip()

        return specs

    def _extract_screen(self, text: str) -> Optional[str]:
        """Extrait les informations d'écran"""
        for pattern in self.screen_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                screen_info = match.group(1).strip() if match.lastindex and match.lastindex >= 1 else match.group(0).strip()
                # Nettoyer les espaces multiples
                screen_info = re.sub(r'\s+', ' ', screen_info)
                return screen_info
        return None

    def _extract_cpu(self, text: str) -> Dict[str, str]:
        """Extrait les informations du processeur"""
        cpu_info = {}

        # Modèle CPU
        for pattern in self.cpu_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                cpu_model = match.group(1).strip() if match.lastindex and match.lastindex >= 1 else match.group(0).strip()
                # Nettoyer
                cpu_model = re.sub(r'\s+', ' ', cpu_model).strip(',')
                cpu_info["cpu_model"] = cpu_model
                break

        # Fréquence max
        for pattern in self.cpu_freq_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                cpu_info["cpu_max_turbo_GHz"] = match.group(1)
                break

        # Cache
        for pattern in self.cpu_cache_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                cpu_info["cpu_cache_MB"] = match.group(1)
                break

        return cpu_info

    def _extract_ram(self, text: str) -> Dict[str, str]:
        """Extrait les informations de RAM"""
        for pattern in self.ram_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                ram_info = {"ram_GB": match.group(1)}
                if match.lastindex and match.lastindex >= 2 and match.group(2):
                    ram_info["ram_type"] = match.group(2).upper()
                return ram_info
        return {}

    def _extract_storage(self, text: str) -> Dict[str, str]:
        """Extrait les informations de stockage"""
        storage_info = {}

        # Essayer tous les patterns
        for pattern in self.storage_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                capacity = match.group(1)
                storage_info["storage_GB"] = capacity

                # Détecter le type de stockage
                storage_type = None

                # Si capturé dans le groupe 2
                if match.lastindex and match.lastindex >= 2 and match.group(2):
                    storage_type = match.group(2).upper()

                # Sinon chercher dans le contexte autour du match
                if not storage_type:
                    context_start = max(0, match.start() - 50)
                    context_end = min(len(text), match.end() + 50)
                    context = text[context_start:context_end]

                    if re.search(r"M\.2\s+NVMe", context, re.IGNORECASE):
                        storage_type = "M.2 NVMe"
                    elif re.search(r"NVMe", context, re.IGNORECASE):
                        storage_type = "NVMe"
                    elif re.search(r"M\.2", context, re.IGNORECASE):
                        storage_type = "M.2"
                    elif re.search(r"SSD", context, re.IGNORECASE):
                        storage_type = "SSD"
                    elif re.search(r"HDD", context, re.IGNORECASE):
                        storage_type = "HDD"

                # Par défaut SSD si rien trouvé
                if storage_type:
                    storage_info["storage_type"] = storage_type
                else:
                    storage_info["storage_type"] = "SSD"

                return storage_info

        return storage_info

    def _extract_gpu(self, text: str) -> Optional[str]:
        """Extrait le modèle de carte graphique"""
        for pattern in self.gpu_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                gpu = match.group(1).strip() if match.lastindex and match.lastindex >= 1 else match.group(0).strip()
                # Nettoyer
                gpu = re.sub(r'\s+', ' ', gpu)
                return gpu
        return None

    def _extract_os(self, text: str) -> Optional[str]:
        """Extrait le système d'exploitation"""
        os_pattern = r"(?:Système\s+d'?exploitation|OS|Operating\s+System)[:\s]*([^-\n]+)"
        match = re.search(os_pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()

        # Patterns spécifiques
        os_keywords = [
            r"Windows\s+\d+(?:\s+\w+)?",
            r"FreeDOS",
            r"Ubuntu",
            r"Linux",
            r"macOS",
            r"Chrome\s+OS",
        ]
        for pattern in os_keywords:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)

        return None

    def _extract_options(self, text: str) -> Dict[str, Any]:
        """Extrait les options (Wi-Fi, Bluetooth, etc.)"""
        options = {}

        # Wi-Fi
        for pattern in self.wifi_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                options["wifi"] = True
                if match.group(1):
                    options["wifi_version"] = match.group(1)
                break

        # Bluetooth
        for pattern in self.bluetooth_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                options["bluetooth"] = True
                if match.group(1):
                    options["bluetooth_version"] = match.group(1)
                break

        return options

    def _extract_ports(self, text: str) -> List[Dict[str, Any]]:
        """Extrait les ports disponibles (FORTEMENT AMÉLIORÉ)"""
        ports = []

        # USB Type-A avec versions - plusieurs formats
        # Format: "1x USB 2.0" ou "1x USB 3.2" ou "3x USB Type-A"
        # USB 2.0
        for match in re.finditer(r"(\d+)x?\s*(?:port[s]?\s+)?USB\s*2\.0", text, re.IGNORECASE):
            ports.append({
                "type": "USB",
                "subtype": "Type-A",
                "version": "2.0",
                "quantity": int(match.group(1))
            })

        # USB 3.x (sans Type-C)
        for match in re.finditer(r"(\d+)x?\s*(?:port[s]?\s+)?USB\s*(3\.\d+)(?!\s*Type-C)(?!\s*-C)", text, re.IGNORECASE):
            ports.append({
                "type": "USB",
                "subtype": "Type-A",
                "version": match.group(2),
                "quantity": int(match.group(1))
            })

        # USB Type-A générique (sans version spécifiée)
        for match in re.finditer(r"(\d+)x?\s*(?:port[s]?\s+)?USB(?:\s+\d\.\d)?\s+(?:Gen\d\s+)?Type-A", text, re.IGNORECASE):
            # Vérifier si on n'a pas déjà ajouté ce port avec version
            ports.append({
                "type": "USB",
                "subtype": "Type-A",
                "quantity": int(match.group(1))
            })

        # USB Type-C - plusieurs formats avec versions
        # Format: "1x USB-C 3.2" ou "1x USB Type-C" ou "1x (USB3.2 Gen1 / DisplayPort™) Type-C"
        for match in re.finditer(r"(\d+)x?\s*(?:port[s]?\s+)?(?:\([^\)]*\)\s*)?USB[\s-]*C(?:\s*(3\.\d+|2\.0))?", text, re.IGNORECASE):
            port_info = {
                "type": "USB",
                "subtype": "Type-C",
                "quantity": int(match.group(1))
            }
            if match.group(2):
                port_info["version"] = match.group(2)
            ports.append(port_info)

        # USB Type-C alternatif
        for match in re.finditer(r"(\d+)x?\s*(?:port[s]?\s+)?(?:\([^\)]*\)\s*)?USB[^-\nA-C]*Type-C(?:\s*(3\.\d+|2\.0))?", text, re.IGNORECASE):
            # Éviter les doublons
            already_added = any(p.get("subtype") == "Type-C" for p in ports[-3:])
            if not already_added:
                port_info = {
                    "type": "USB",
                    "subtype": "Type-C",
                    "quantity": int(match.group(1))
                }
                if match.group(2):
                    port_info["version"] = match.group(2)
                ports.append(port_info)

        # HDMI - avec ou sans version
        # Format: "1x HDMI 1.4b" ou "1x port HDMI"
        for match in re.finditer(r"(\d+)x?\s*(?:port[s]?\s+)?HDMI(?:\s+([\d\.]+[a-z]?))?", text, re.IGNORECASE):
            hdmi_port = {
                "type": "HDMI",
                "quantity": int(match.group(1))
            }
            if match.group(2):
                hdmi_port["version"] = match.group(2)
            ports.append(hdmi_port)

        # RJ45 / Ethernet
        # Format: "1x Ethernet (RJ-45)" ou "RJ45"
        ethernet_match = re.search(r"(\d+)x?\s*(?:Ethernet|RJ-?45)", text, re.IGNORECASE)
        if ethernet_match:
            ports.append({
                "type": "RJ45",
                "quantity": int(ethernet_match.group(1)) if ethernet_match.group(1) else 1
            })
        elif re.search(r"RJ-?45", text, re.IGNORECASE):
            ports.append({"type": "RJ45", "quantity": 1})

        # Lecteur de carte SD/microSD
        sd_patterns = [
            r"Lecteur\s+de\s+carte\s+(SD|microSD|Micro\s*SD)",
            r"(SD|microSD|Micro\s*SD)\s+(?:card\s+)?(?:reader|lecteur)",
            r"Carte\s+(SD|microSD|Micro\s*SD)",
        ]
        for pattern in sd_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                card_type = match.group(1).replace(" ", "")
                ports.append({
                    "type": "Card Reader",
                    "card_type": card_type,
                    "quantity": 1
                })
                break

        # Audio - formats variés avec taille
        # "prise combinée casque/microphone (3.5 mm)" ou "entrée micro" ou "sortie casque"
        audio_patterns = [
            r"(\d+)x?\s*prise\s+combinée\s+casque/micro(?:phone)?(?:\s*\([\d\.]+\s*mm\))?",
            r"prise\s+combinée\s+casque/micro(?:phone)?(?:\s*\([\d\.]+\s*mm\))?",
            r"casque/micro(?:phone)?",
            r"entrée\s+micro",
            r"sortie\s+casque",
            r"audio\s+jack",
            r"headphone\s+jack",
            r"combo\s+audio",
        ]
        for pattern in audio_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                audio_port = {"type": "Audio Combo Jack"}
                # Extraire la quantité si spécifiée
                if match.lastindex and match.lastindex >= 1 and match.group(1):
                    audio_port["quantity"] = int(match.group(1))
                else:
                    audio_port["quantity"] = 1
                ports.append(audio_port)
                break

        # Thunderbolt
        if re.search(r"Thunderbolt\s*\d?", text, re.IGNORECASE):
            ports.append({"type": "Thunderbolt"})

        # DisplayPort
        if re.search(r"DisplayPort|DP(?!\w)", text, re.IGNORECASE):
            ports.append({"type": "DisplayPort"})

        return ports

    def _extract_keyboard(self, text: str) -> Optional[str]:
        """Extrait les informations du clavier"""
        match = re.search(r"Clavier[:\s]*([^-\n]+?)(?:\s*[-]|$)", text, re.IGNORECASE)
        if match:
            keyboard = match.group(1).strip()
            keyboard = re.sub(r'\s+', ' ', keyboard)
            return keyboard
        return None

    def _extract_camera(self, text: str) -> Optional[str]:
        """Extrait les informations de la caméra"""
        camera_patterns = [
            r"Caméra[:\s]*([^-\n]+?)(?:\s*[-]|$)",
            r"Webcam[:\s]*([^-\n]+?)(?:\s*[-]|$)",
            r"(?:HP|Dell|Lenovo|Acer|Asus)\s+(?:True\s+Vision|HD|FHD)(?:[^-\n]+?)(?:\s*[-]|$)",
        ]
        for pattern in camera_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                camera = match.group(1).strip() if match.lastindex and match.lastindex >= 1 else match.group(0).strip()
                camera = re.sub(r'\s+', ' ', camera)
                return camera
        return None

    def _extract_audio(self, text: str) -> Optional[Dict[str, Any]]:
        """Extrait les informations audio (haut-parleurs) avec détails"""
        audio_patterns = [
            # Format: "2x Haut-parleurs stéréo 1.5 W Dolby Audio"
            r"(\d+)x?\s*[Hh]aut-parleurs?[^-\n]*?(?:\s*[-]|$)",
            # Format: "Doubles haut-parleurs"
            r"((?:Doubles?|Dual|Stereo)?\s*[Hh]aut-parleurs?[^-\n]*?)(?:\s*[-]|$)",
            # Format: "Speakers"
            r"(\d+)x?\s*[Ss]peakers?[^-\n]*?(?:\s*[-]|$)",
            r"((?:Doubles?|Dual|Stereo)?\s*[Ss]peakers?[^-\n]*?)(?:\s*[-]|$)",
        ]

        for pattern in audio_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                audio_text = match.group(1).strip()
                audio_text = re.sub(r'\s+', ' ', audio_text)
                audio_text = audio_text.rstrip('-').strip()

                # Extraire les détails
                audio_info = {"description": audio_text}

                # Quantité
                qty_match = re.search(r'^(\d+)x?\s*', audio_text)
                if qty_match:
                    audio_info["quantity"] = int(qty_match.group(1))

                # Type (stéréo, mono, etc.)
                if re.search(r'stéréo|stereo', audio_text, re.IGNORECASE):
                    audio_info["type"] = "Stereo"
                elif re.search(r'doubles?|dual', audio_text, re.IGNORECASE):
                    audio_info["type"] = "Dual"
                elif re.search(r'mono', audio_text, re.IGNORECASE):
                    audio_info["type"] = "Mono"

                # Puissance (Watts)
                watt_match = re.search(r'([\d\.]+)\s*W(?:\s|,|$)', audio_text, re.IGNORECASE)
                if watt_match:
                    audio_info["power_watts"] = watt_match.group(1)

                # Technologies audio
                if re.search(r'Dolby\s+Audio', audio_text, re.IGNORECASE):
                    audio_info["technology"] = "Dolby Audio"
                elif re.search(r'Dolby\s+Atmos', audio_text, re.IGNORECASE):
                    audio_info["technology"] = "Dolby Atmos"
                elif re.search(r'DTS', audio_text, re.IGNORECASE):
                    audio_info["technology"] = "DTS"
                elif re.search(r'THX', audio_text, re.IGNORECASE):
                    audio_info["technology"] = "THX"

                return audio_info

        return None

    def _extract_color(self, text: str) -> Optional[str]:
        """Extrait la couleur"""
        match = re.search(r"Couleur[:\s]*([^-\n]+?)(?:\s*[-]|$)", text, re.IGNORECASE)
        if match:
            color = match.group(1).strip()
            return color
        return None

    def _extract_warranty(self, text: str) -> Optional[str]:
        """Extrait la garantie"""
        match = re.search(r"Garantie[:\s]*([^-\n]+?)(?:\s*[-]|$)", text, re.IGNORECASE)
        if match:
            warranty = match.group(1).strip()
            return warranty
        return None

    def _extract_accessories(self, text: str) -> Optional[List[str]]:
        """Extrait les accessoires inclus"""
        accessories = []

        # Patterns pour accessoires courants
        accessory_patterns = [
            (r"(?:Avec|Inclus|Include[sd]?)\s+([Ss]acoche|[Bb]ag|[Cc]ase)(?:\s+([A-Za-z]+))?", "sacoche"),
            (r"(?:Avec|Inclus|Include[sd]?)\s+([Ss]ouris|[Mm]ouse)(?:\s+([A-Za-z]+))?", "souris"),
            (r"(?:Avec|Inclus|Include[sd]?)\s+([Cc]hargeur|[Cc]harger|[Aa]daptateur)(?:\s+([A-Za-z]+))?", "chargeur"),
            (r"(?:Avec|Inclus|Include[sd]?)\s+([Cc]asque|[Hh]eadset|[Hh]eadphones)(?:\s+([A-Za-z]+))?", "casque"),
        ]

        for pattern, acc_type in accessory_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                accessory = match.group(1)
                if match.lastindex and match.lastindex >= 2 and match.group(2):
                    # Ajouter la marque si présente
                    accessory += f" {match.group(2)}"
                accessories.append(accessory)

        return accessories if accessories else None

    def to_json(self, specs: Dict[str, Any], indent: int = 4) -> str:
        """Convertit les specs en JSON"""
        return json.dumps(specs, indent=indent, ensure_ascii=False)


# Fonction helper pour compatibilité
def parse_specs(description: str) -> str:
    """Fonction compatible avec l'ancienne interface"""
    parser = PCSpecsParser()
    specs = parser.parse(description)
    return parser.to_json(specs)


# Test
if __name__ == "__main__":
    description = '''Écran 15.6" FULL HD IPS, 144 Hz - Processeur: Intel Core i5-13420H (up to 4.60 GHz Turbo max, 12 Mo de mémoire cache, Octa-Core) - Système d'exploitation: FreeDos - Mémoire RAM: 8 Go DDR4 - Disque dur: 512 Go SSD - Carte graphique: NVIDIA GeForce RTX 2050 (4 Go de mémoire dédiée GDDR6) avec Wi-Fi, Bluetooth, 3x USB 3.2 Gen1 Type-A, 1x (USB3.2 Gen1 / DisplayPort™) Type-C, 1x HDMI, 1x RJ45, 1x entrée micro, 1x sortie casque - Clavier rétroéclairé simple (bleu) - Couleur: Gris - Garantie: 1 an'''
    print(parse_specs(description))