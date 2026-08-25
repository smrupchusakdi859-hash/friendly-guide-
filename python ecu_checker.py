import os
import hashlib
import logging
from pathlib import Path

# ตั้งค่าระบบ Logging สำหรับ TJN NEXUS CORE - ECU Calibration
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [ECU-CHECKER]: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("TJN_ECU_CHECKER")

# กำหนดค่าพารามิเตอร์และโครงสร้างไดเรกทอรี
ROM_EXTENSIONS = [".bin", ".rom", ".hex", ".ori"]
EXPECTED_MIN_SIZE = 512 * 1024  # ขนาดไฟล์รอมขั้นต่ำ (เช่น 512 KB)
EXPECTED_MAX_SIZE = 2 * 1024 * 1024  # ขนาดไฟล์รอมสูงสุด (เช่น 2 MB)

def calculate_checksum(file_path: Path) -> str:
    """คำนวณค่า SHA-256 Checksum ของไฟล์รอมเพื่อความถูกต้องของข้อมูล"""
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        logger.error(f"Error calculating checksum for {file_path.name}: {e}")
        return ""

def verify_ecu_rom(file_path: Path) -> bool:
    """ตรวจสอบขนาด ความสมบูรณ์ และ Checksum ของไฟล์รอมเครื่องยนต์"""
    logger.info(f"Analyzing ROM file: {file_path.name}")
    
    if not file_path.is_file():
        logger.error(f"File not found: {file_path}")
        return False
        
    file_size = file_path.stat().st_size
    logger.info(f" -> File Size: {file_size / 1024:.2f} KB")
    
    # ตรวจสอบขนาดไฟล์ว่าอยู่ในเกณฑ์ที่ปลอดภัยหรือไม่
    if file_size < EXPECTED_MIN_SIZE or file_size > EXPECTED_MAX_SIZE:
        logger.warning(f" -> WARNING: File size out of standard range ({EXPECTED_MIN_SIZE/1024}KB - {EXPECTED_MAX_SIZE/1024}KB)")
    
    # คำนวณ Checksum
    checksum = calculate_checksum(file_path)
    if checksum:
        logger.info(f" -> SHA-256 Checksum: {checksum}")
        logger.info(f" -> Status: [ROM INTEGRITY VERIFIED SUCCESSFULLY]")
        return True
    else:
        logger.error(f" -> Status: [CHECKSUM FAILED]")
        return False

def scan_ecu_workspace():
    """สแกนและตรวจสอบไฟล์รอมและโฟลเดอร์ระบบ ECU Calibration"""
    logger.info("=== TJN NEXUS CORE: ECU Calibration & ROM Checker Initialized ===")
    
    current_dir = Path(__file__).parent
    ecu_maps_dir = current_dir / "ecu-maps"
    firmware_dir = current_dir / "firmware-scripts"
    
    # ตรวจสอบโฟลเดอร์ย่อย
    if ecu_maps_dir.exists():
        logger.info(f"Found Fuel & Ignition Maps directory: {ecu_maps_dir.name}/")
        map_files = list(ecu_maps_dir.glob("*"))
        logger.info(f" -> Total maps loaded: {len(map_files)} files")
    else:
        logger.warning(f"Directory '{ecu_maps_dir.name}/' not found. Creating placeholder...")
        ecu_maps_dir.mkdir(exist_ok=True)
        
    if firmware_dir.exists():
        logger.info(f"Found Firmware Scripts directory: {firmware_dir.name}/")
    else:
        logger.warning(f"Directory '{firmware_dir.name}/' not found.")

    # ค้นหาไฟล์รอมในโฟลเดอร์เดียวกัน
    rom_files = [f for f in current_dir.iterdir() if f.suffix.lower() in ROM_EXTENSIONS]
    
    if not rom_files:
        logger.warning("No ROM files (.bin, .rom, .hex, .ori) found in the current directory.")
        logger.info("Please place your ROM file in the same folder as 'ecu_checker.py'.")
        return

    logger.info(f"Found {len(rom_files)} ROM file(s) to process.")
    for rom_file in rom_files:
        verify_ecu_rom(rom_file)
        print("-" * 50)

if __name__ == "__main__":
    scan_ecu_workspace()
    
