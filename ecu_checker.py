import os

def verify_ecu_rom(file_path):
    """ตรวจสอบขนาดไฟล์รอม ECU และคำนวณ Checksum พื้นฐาน"""
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return None

    with open(file_path, "rb") as f:
        rom_data = f.read()
        file_size = len(rom_data)
        print(f"Successfully loaded ROM: {file_path}")
        print(f"Total size: {file_size} bytes")

        # คำนวณ Checksum แบบ 32-bit Summation
        checksum = sum(rom_data) & 0xFFFFFFFF
        print(f"Calculated Checksum (Hex): 0x{checksum:08X}")
        return checksum

if __name__ == "__main__":
    target_rom = "sample_ecu_rom.bin"
    verify_ecu_rom(target_rom)
