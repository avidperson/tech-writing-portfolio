"""Verified structured dataset for the rebuilt DS18B20 Engineering Handbook.

Every electrical rating, pin assignment, hex command code, timing bound,
register bit, and ordering code is verified directly against the archived
22-page source datasheet: source-before/DS18B20-datasheet-before.pdf
(Maxim Integrated Products, Rev. 042208).
"""

from __future__ import annotations

DOC_META = {
    "title": "DS18B20 Programmable Resolution 1-Wire Digital Thermometer",
    "subtitle": "Rebuilt Engineering Reference & Hardware Integration Handbook",
    "edition": "Rebuilt Edition 2.0 (Overhauled from Legacy Rev. 042208)",
    "source_ref": "Maxim Integrated Products — DS18B20 Datasheet (Rev. 042208, 22 pages)",
    "author": "Restructured by Armen Vardanyan (Technical Writing Portfolio)",
    "quick_specs": [
        ("Temperature Range", "-55°C to +125°C (-67°F to +257°F)"),
        ("Accuracy (-10°C to +85°C)", "±0.5°C (max)"),
        ("Selectable Resolution", "9, 10, 11, or 12 bits (12-bit power-up default)"),
        ("12-Bit Conversion Time", "750 ms (max)"),
        ("Supply Voltage (VDD / VPU)", "3.0 V to 5.5 V (External or Parasite Power)"),
        ("Interface & Addressing", "1-Wire bus · Unique 64-bit ROM (Family Code 28h)"),
        ("Packages", "3-Pin TO-92 · 8-Pin SO (150 mils) · 8-Pin µSOP"),
        ("Nonvolatile Memory", "EEPROM-backed TH, TL, and Config registers (50k writes min)"),
    ],
}

CHAPTERS = [
    {
        "id": "ch1",
        "number": "1",
        "title": "Product Overview, Ordering Codes & Pinout Reference",
        "intro": (
            "The DS18B20 digital thermometer delivers user-programmable 9-bit to 12-bit Celsius "
            "temperature measurements over a single-wire (1-Wire) serial bus requiring only one "
            "data line and ground. Each sensor contains a factory-lasered 64-bit ROM serial code, "
            "enabling many DS18B20 devices to share one microcontroller pin across HVAC controls, "
            "building environmental monitoring, industrial machinery, and thermal telemetry systems."
        ),
        "sections": [
            {
                "id": "sec-1-1",
                "title": "1.1 Core Capabilities & Architectural Summary",
                "paragraphs": [
                    "The DS18B20 integrates a direct-to-digital temperature sensor, an 8-byte SRAM "
                    "scratchpad with a 9th CRC byte, nonvolatile EEPROM storage for upper/lower alarm "
                    "triggers (TH and TL) and conversion resolution, and internal parasite-power "
                    "circuitry. Because the sensor uses open-drain 1-Wire signaling with a weak "
                    "external pullup resistor (~4.7 kΩ to 5 kΩ), multiple sensors operate on a "
                    "multidrop bus without external bus arbiters.",
                ],
                "bullets": [
                    "Direct-to-digital Celsius output calibrated from -55°C to +125°C (±0.5°C from -10°C to +85°C; ±2°C across full range).",
                    "User-selectable 9-bit (0.5°C), 10-bit (0.25°C), 11-bit (0.125°C), or 12-bit (0.0625°C) resolution.",
                    "Software compatible with the DS1822; unique 64-bit ROM code starts with 1-Wire family code 28h.",
                    "Flexible power architecture: standard external VDD supply (3.0 V–5.5 V) or two-wire parasite power stolen from DQ.",
                    "Nonvolatile TH and TL alarm trigger registers with multidrop Alarm Search [ECh] identification.",
                ],
            },
            {
                "id": "sec-1-2",
                "title": "1.2 Pin Configuration & Package Mapping",
                "paragraphs": [
                    "The DS18B20 is offered in 3-pin TO-92, 8-pin SO (150 mils), and 8-pin µSOP "
                    "packages (Figure 1.1). All unused pins on 8-pin surface-mount variants are "
                    "electrically unconnected (N.C.). Verify pin orientation carefully—the TO-92 "
                    "outline below is shown from the bottom view with the flat face at the top.",
                ],
                "figure": {
                    "id": "pinout-diagram",
                    "caption": "Figure 1.1: DS18B20 Package Pin Configurations (TO-92 Bottom View; 8-Pin SO & µSOP Top Views)",
                },
                "table": {
                    "caption": "Table 1.1: DS18B20 Pin Assignments Across Packages",
                    "headers": ["Pin Name", "TO-92 Pin", "8-Pin SO", "8-Pin µSOP", "Electrical Function"],
                    "col_widths": [1.0, 0.85, 0.95, 0.95, 2.75],
                    "rows": [
                        ["GND", "1", "5", "4", "Ground reference for both power and 1-Wire signaling."],
                        ["DQ", "2", "4", "1", "Open-drain 1-Wire data I/O pin. Also delivers parasite power when VDD is grounded."],
                        ["VDD", "3", "3", "8", "Optional external supply (3.0 V to 5.5 V). Must be tied to GND in parasite power mode."],
                        ["N.C.", "—", "1, 2, 6, 7, 8", "2, 3, 5, 6, 7", "No internal connection; leave unconnected."],
                    ],
                },
                "callouts": [
                    {
                        "type": "WARNING",
                        "title": "Ground VDD in Parasite Power Mode",
                        "body": (
                            "Never leave the VDD pin floating when operating in parasite power mode. "
                            "Tie VDD directly to GND so internal power-supply sensing routes current "
                            "cleanly from the DQ pullup path and internal storage capacitor (CPP)."
                        ),
                    }
                ],
            },
            {
                "id": "sec-1-3",
                "title": "1.3 Ordering Information & Package Variants",
                "paragraphs": [
                    "A '+' suffix denotes a lead-free (RoHS) package and appears on the package top "
                    "mark. 'T&R' indicates tape-and-reel packaging. TO-92 tape-and-reel parts are "
                    "available with formed or straight leads ('SL' denotes straight leads; bulk "
                    "TO-92 orders ship with straight leads only).",
                ],
                "table": {
                    "caption": "Table 1.2: DS18B20 Part Numbers and Packaging Options (-55°C to +125°C)",
                    "headers": ["Part Number", "Package & Reel Quantity", "Lead-Free", "Top Mark"],
                    "col_widths": [1.85, 2.55, 0.95, 1.15],
                    "rows": [
                        ["DS18B20 / DS18B20+", "3-Pin TO-92 (Bulk, straight leads)", "Standard / +", "18B20"],
                        ["DS18B20/T&R / DS18B20+T&R", "3-Pin TO-92 (2,000-piece T&R, formed)", "Standard / +", "18B20"],
                        ["DS18B20-SL/T&R / DS18B20-SL+T&R", "3-Pin TO-92 (2,000-piece T&R, straight)", "Standard / +", "18B20"],
                        ["DS18B20U / DS18B20U+", "8-Pin µSOP (Bulk)", "Standard / +", "18B20"],
                        ["DS18B20U/T&R / DS18B20U+T&R", "8-Pin µSOP (3,000-piece T&R)", "Standard / +", "18B20"],
                        ["DS18B20Z / DS18B20Z+", "8-Pin SO, 150 mils (Bulk)", "Standard / +", "DS18B20"],
                        ["DS18B20Z/T&R / DS18B20Z+T&R", "8-Pin SO, 150 mils (2,500-piece T&R)", "Standard / +", "DS18B20"],
                    ],
                },
            },
        ],
    },
    {
        "id": "ch2",
        "number": "2",
        "title": "Power Architecture & Hardware Integration",
        "intro": (
            "The DS18B20 supports two distinct powering topologies: conventional external supply "
            "power on VDD and two-wire parasite power derived directly from the DQ data line. "
            "Selecting the right topology affects conversion polling, maximum operating temperature, "
            "and external MOSFET pullup circuitry."
        ),
        "sections": [
            {
                "id": "sec-2-1",
                "title": "2.1 External Supply vs. Parasite Power Comparison",
                "table": {
                    "caption": "Table 2.1: Power Topology Trade-Offs and Hardware Requirements",
                    "headers": ["Design Criterion", "External Supply Mode (VDD)", "Parasite Power Mode (DQ)"],
                    "col_widths": [1.7, 2.4, 2.4],
                    "rows": [
                        ["Wiring", "3 wires: VDD (3.0 V–5.5 V), DQ, and GND.", "2 wires: DQ and GND (VDD tied to GND)."],
                        ["Pullup Circuit", "Standard 4.7 kΩ–5 kΩ resistor from DQ to VPU.", "4.7 kΩ–5 kΩ pullup PLUS active strong-pullup MOSFET to rail."],
                        ["Active Current Handling", "Supplied directly by VDD (up to 1.5 mA).", "Requires strong pullup within 10 µs (max) of Convert T [44h] or Copy Scratchpad [48h]."],
                        ["Bus Activity During Conversion", "Bus remains free; master can poll conversion status via read slots.", "Bus must remain held high for full tCONV (up to 750 ms) or tWR (10 ms); no other traffic allowed."],
                        ["High-Temp Reliability", "Fully supported up to +125°C.", "Not recommended above +100°C due to elevated leakage current."],
                    ],
                },
                "callouts": [
                    {
                        "type": "CAUTION",
                        "title": "Parasite Power Above +100°C",
                        "body": (
                            "Do not use parasite power in environments exceeding +100°C. Elevated "
                            "leakage currents at high temperatures can prevent the DS18B20 from "
                            "sustaining 1-Wire communication. Use an external VDD supply whenever "
                            "temperatures above +100°C are expected."
                        ),
                    },
                    {
                        "type": "IMPORTANT",
                        "title": "Strong Pullup Timing Window (tSPON ≤ 10 µs)",
                        "body": (
                            "During temperature conversions or EEPROM writes (up to 1.5 mA draw), "
                            "the bus master must switch a parasite-powered DQ line to a strong "
                            "MOSFET pullup within 10 µs (max) after issuing Convert T [44h] or Copy "
                            "Scratchpad [48h], and hold the line high for the entire tCONV or tWR "
                            "(10 ms) interval. Account for MOSFET voltage drop: VPU_ACTUAL = VPU_IDEAL + VTRANSISTOR."
                        ),
                    },
                ],
            },
            {
                "id": "sec-2-2",
                "title": "2.2 Detecting Power Mode Dynamically via Firmware",
                "paragraphs": [
                    "When a bus master manages heterogeneous probes and does not know whether "
                    "sensors use external or parasite power, issue Skip ROM [CCh] followed by "
                    "Read Power Supply [B4h] and a single read time slot. Any parasite-powered "
                    "DS18B20 pulls the bus low (0); externally powered sensors leave the bus high "
                    "(1). A low reading instructs firmware to engage the strong pullup during "
                    "subsequent conversions and EEPROM copies.",
                ],
            },
        ],
    },
    {
        "id": "ch3",
        "number": "3",
        "title": "Temperature Measurement, Resolution & Alarm Signaling",
        "intro": (
            "The DS18B20 powers up in a low-power idle state with a default 12-bit resolution "
            "and a power-on temperature register value of +85°C (0550h). Firmware initiates "
            "measurements on demand via Convert T [44h], balancing resolution against conversion "
            "latency."
        ),
        "sections": [
            {
                "id": "sec-3-1",
                "title": "3.1 Temperature Register Format & Two's-Complement Encoding",
                "paragraphs": [
                    "Temperature readings are stored in bytes 0 (LSB) and 1 (MSB) of the scratchpad "
                    "as a 16-bit sign-extended two's-complement Celsius value. Bits 15 through 11 "
                    "hold sign bit S (0 for positive, 1 for negative). At resolutions below 12 bits, "
                    "unused least-significant fractional bits are undefined and should be masked in "
                    "firmware: bit 0 (11-bit), bits 1–0 (10-bit), and bits 2–0 (9-bit).",
                ],
                "table": {
                    "caption": "Table 3.1: 16-Bit Temperature Register Bit Map",
                    "headers": ["Byte", "Bit 7 / 15", "Bit 6 / 14", "Bit 5 / 13", "Bit 4 / 12", "Bit 3 / 11", "Bit 2 / 10", "Bit 1 / 9", "Bit 0 / 8"],
                    "col_widths": [0.9, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7],
                    "rows": [
                        ["Byte 1 (MSB)", "S", "S", "S", "S", "S", "2^6 (64)", "2^5 (32)", "2^4 (16)"],
                        ["Byte 0 (LSB)", "2^3 (8)", "2^2 (4)", "2^1 (2)", "2^0 (1)", "2^-1 (0.5)", "2^-2 (0.25)", "2^-3 (0.125)", "2^-4 (0.0625)"],
                    ],
                },
                "callouts": [
                    {
                        "type": "TIP",
                        "title": "Why Initial Readings Often Show +85.0°C (0550h)",
                        "body": (
                            "The DS18B20 initializes its temperature register to +85°C (0550h) at "
                            "power-on reset. Seeing exactly +85.0°C in firmware usually means the "
                            "scratchpad was read before a Convert T [44h] conversion completed—or "
                            "a parasite-powered sensor browned out and reset during conversion."
                        ),
                    }
                ],
            },
            {
                "id": "sec-3-2",
                "title": "3.2 Sample 12-Bit Digital Output Values",
                "table": {
                    "caption": "Table 3.2: Verified 12-Bit Temperature-to-Digital Conversion Examples",
                    "headers": ["Temperature (°C)", "Binary Output (MSB → LSB)", "Hexadecimal", "Notes"],
                    "col_widths": [1.3, 2.35, 1.05, 1.8],
                    "rows": [
                        ["+125.0", "0000 0111 1101 0000", "07D0h", "Upper operating limit"],
                        ["+85.0", "0000 0101 0101 0000", "0550h", "Power-on reset default"],
                        ["+25.0625", "0000 0001 1001 0001", "0191h", "Positive fractional example"],
                        ["+10.125", "0000 0000 1010 0010", "00A2h", "Positive fractional example"],
                        ["+0.5", "0000 0000 0000 1000", "0008h", "Half-degree increment"],
                        ["0.0", "0000 0000 0000 0000", "0000h", "Zero point"],
                        ["-0.5", "1111 1111 1111 1000", "FFF8h", "Two's complement negative"],
                        ["-10.125", "1111 1111 0101 1110", "FF5Eh", "Two's complement negative"],
                        ["-25.0625", "1111 1110 0110 1111", "FE6Fh", "Two's complement negative"],
                        ["-55.0", "1111 1100 1001 0000", "FC90h", "Lower operating limit"],
                    ],
                },
            },
            {
                "id": "sec-3-3",
                "title": "3.3 Programmable Resolution & Alarm Signaling (TH / TL)",
                "paragraphs": [
                    "After each temperature conversion, the DS18B20 compares integer bits 11 through "
                    "4 of the temperature register against the signed 8-bit nonvolatile TH (high) "
                    "and TL (low) registers (bit 7 = sign S; bits 6–0 = 2^6 through 2^0). If the "
                    "measured temperature is greater than or equal to TH, or less than or equal to "
                    "TL, the internal alarm flag is set. The master polls all alarmed sensors "
                    "simultaneously using Alarm Search [ECh]. After changing TH or TL, trigger a "
                    "new conversion to update the alarm flag.",
                ],
                "table": {
                    "caption": "Table 3.3: Resolution Bits (R1, R0) vs. Step Size and Conversion Time",
                    "headers": ["R1", "R0", "Resolution", "Step Size (°C)", "Max Conversion Time (tCONV)", "Undefined LSBs"],
                    "col_widths": [0.55, 0.55, 1.0, 1.15, 1.9, 1.35],
                    "rows": [
                        ["0", "0", "9-bit", "0.5°C", "93.75 ms (tCONV / 8)", "Bits 2, 1, 0"],
                        ["0", "1", "10-bit", "0.25°C", "187.5 ms (tCONV / 4)", "Bits 1, 0"],
                        ["1", "0", "11-bit", "0.125°C", "375 ms (tCONV / 2)", "Bit 0"],
                        ["1", "1", "12-bit (Default)", "0.0625°C", "750 ms (tCONV)", "None"],
                    ],
                },
            },
        ],
    },
    {
        "id": "ch4",
        "number": "4",
        "title": "Memory Map, 64-Bit ROM & CRC-8 Data Validation",
        "intro": (
            "The DS18B20 organizes volatile working registers in a 9-byte SRAM scratchpad backed "
            "by 3 bytes of nonvolatile EEPROM. Both the 64-bit ROM serial code and the 9-byte "
            "scratchpad include an 8-bit CRC to verify error-free 1-Wire transfers."
        ),
        "sections": [
            {
                "id": "sec-4-1",
                "title": "4.1 Scratchpad Memory Map & EEPROM Persistence",
                "paragraphs": [
                    "At power-up, EEPROM contents automatically reload into scratchpad bytes 2, 3, "
                    "and 4 (and can be reloaded on demand via Recall E2 [B8h]). If alarm signaling "
                    "is unused, bytes 2 (TH) and 3 (TL) function as 2 bytes of general-purpose "
                    "nonvolatile user storage. Byte 4 is the Configuration Register (0 | R1 | R0 | "
                    "1 | 1 | 1 | 1 | 1), where bit 7 and bits 4–0 are reserved and cannot be "
                    "overwritten.",
                ],
                "table": {
                    "caption": "Table 4.1: DS18B20 9-Byte Scratchpad and EEPROM Layout",
                    "headers": ["Byte", "Register Name", "Access", "EEPROM Backed", "Power-Up State / Role"],
                    "col_widths": [0.65, 1.65, 0.9, 1.1, 2.2],
                    "rows": [
                        ["0", "Temperature LSB", "Read-Only", "No", "50h (+85°C default LSB)"],
                        ["1", "Temperature MSB", "Read-Only", "No", "05h (+85°C default MSB)"],
                        ["2", "TH / User Byte 1", "Read / Write", "Yes", "Reloaded from EEPROM at power-up"],
                        ["3", "TL / User Byte 2", "Read / Write", "Yes", "Reloaded from EEPROM at power-up"],
                        ["4", "Configuration Register", "Read / Write", "Yes", "Reloaded from EEPROM (default R1=1, R0=1 → 12-bit)"],
                        ["5", "Reserved", "Internal", "No", "FFh (do not overwrite)"],
                        ["6", "Reserved", "Internal", "No", "Reserved for internal use"],
                        ["7", "Reserved", "Internal", "No", "10h (do not overwrite)"],
                        ["8", "Scratchpad CRC", "Read-Only", "No", "8-bit CRC computed over bytes 0–7"],
                    ],
                },
            },
            {
                "id": "sec-4-2",
                "title": "4.2 64-Bit Lasered ROM Structure & CRC-8 Polynomial",
                "paragraphs": [
                    "Each DS18B20 ships with a unique 64-bit ROM code ordered LSB-first: bits 0–7 "
                    "store the fixed 1-Wire family code (28h), bits 8–55 hold a unique 48-bit "
                    "serial number, and bits 56–63 contain an 8-bit CRC computed over the first "
                    "56 bits.",
                    "Both ROM and scratchpad CRCs use the Maxim 1-Wire polynomial CRC = X^8 + X^5 "
                    "+ X^4 + 1 (initialized to 0 and shifted LSB-first). Shifting all data bytes "
                    "followed by the received CRC byte yields 0x00 when data is intact. Because "
                    "the DS18B20 contains no internal CRC-rejection logic, the bus master is "
                    "solely responsible for verifying CRCs and retrying corrupted reads.",
                ],
            },
        ],
    },
    {
        "id": "ch5",
        "number": "5",
        "title": "1-Wire Bus Protocol: ROM & Function Command Reference",
        "intro": (
            "Every DS18B20 bus interaction must strictly follow a three-step transaction sequence: "
            "(1) Initialization (reset + presence pulse), (2) ROM Command, and (3) DS18B20 "
            "Function Command. All commands and data transmit least-significant bit (LSB) first."
        ),
        "sections": [
            {
                "id": "sec-5-1",
                "title": "5.1 1-Wire ROM Commands (Step 2 of Transaction Sequence)",
                "paragraphs": [
                    "ROM commands address one or all devices on the bus using 64-bit ROM codes. "
                    "Note that after Search ROM [F0h] or Alarm Search [ECh] completes its data "
                    "exchange, the master must return directly to Step 1 (Initialization) rather "
                    "than proceeding to a Function Command.",
                ],
                "table": {
                    "caption": "Table 5.1: 1-Wire ROM Command Reference",
                    "headers": ["Command", "Code", "Bus Topology", "Operational Behavior & Constraints"],
                    "col_widths": [1.35, 0.7, 1.15, 3.3],
                    "rows": [
                        ["Search ROM", "F0h", "Multidrop", "Enumerates all 64-bit ROM codes on the bus by elimination. Must return to Step 1 after each cycle."],
                        ["Read ROM", "33h", "Single-drop ONLY", "Reads the lone sensor's 64-bit ROM code directly. Causes bus collision if >1 device is attached."],
                        ["Match ROM", "55h", "Single / Multidrop", "Followed by a 64-bit ROM code to select one specific sensor; all other sensors wait for reset."],
                        ["Skip ROM", "CCh", "Broadcast / Single", "Addresses all sensors simultaneously (e.g., Skip ROM + Convert T). Only pair with Read Scratchpad on single-drop buses."],
                        ["Alarm Search", "ECh", "Multidrop", "Identical to Search ROM, but only sensors with an active TH/TL alarm flag respond. Must return to Step 1."],
                    ],
                },
                "callouts": [
                    {
                        "type": "WARNING",
                        "title": "Avoid Data Collisions on Multidrop Buses",
                        "body": (
                            "Never issue Read ROM [33h] or pair Skip ROM [CCh] with Read Scratchpad "
                            "[BEh] when more than one sensor shares the 1-Wire bus. Multiple devices "
                            "will transmit simultaneously and corrupt bus data. Always use Match ROM "
                            "[55h] before reading from a specific sensor on a multidrop bus."
                        ),
                    }
                ],
            },
            {
                "id": "sec-5-2",
                "title": "5.2 DS18B20 Function Commands (Step 3 of Transaction Sequence)",
                "table": {
                    "caption": "Table 5.2: DS18B20 Function Command Set",
                    "headers": ["Command", "Code", "Bus Activity After Command", "Key Constraints"],
                    "col_widths": [1.45, 0.65, 2.35, 2.05],
                    "rows": [
                        ["Convert T", "44h", "External power: sensor transmits 0 while busy, 1 when done. Parasite power: hold strong pullup high.", "Strong pullup within 10 µs for full tCONV (parasite mode). No other bus traffic allowed."],
                        ["Read Scratchpad", "BEh", "Sensor transmits up to 9 bytes (bytes 0–8, LSB first).", "Master may issue a reset pulse at any time to abort reading early."],
                        ["Write Scratchpad", "4Eh", "Master transmits 3 bytes: TH (byte 2), TL (byte 3), Config (byte 4).", "All 3 bytes MUST be written before issuing reset, or data may be corrupted."],
                        ["Copy Scratchpad", "48h", "Copies bytes 2, 3, and 4 from scratchpad into nonvolatile EEPROM.", "Parasite mode requires strong pullup within 10 µs for ≥ 10 ms (tWR)."],
                        ["Recall E2", "B8h", "Reloads TH, TL, and Config from EEPROM; sensor outputs 0 while busy, 1 when done.", "Executes automatically at every power-on reset."],
                        ["Read Power Supply", "B4h", "Sensor pulls bus low (0) if parasite powered; leaves bus high (1) if externally powered.", "Use after Skip ROM [CCh] to detect if any sensor on the bus needs strong pullup."],
                    ],
                },
            },
        ],
    },
    {
        "id": "ch6",
        "number": "6",
        "title": "1-Wire Signaling & Bit-Level Timing Rules",
        "intro": (
            "The DS18B20 enforces strict microsecond-scale 1-Wire signaling for reset/presence "
            "handshakes and single-bit read/write time slots. Because the bus idles high via an "
            "external ~4.7 kΩ–5 kΩ pullup resistor, holding the line low longer than 480 µs "
            "resets every device on the bus."
        ),
        "sections": [
            {
                "id": "sec-6-1",
                "title": "6.1 Initialization, Write Slots & Read Slot Margin",
                "bullets": [
                    "Reset & Presence Pulse: Master pulls DQ low for ≥ 480 µs (tRSTL) and releases. After 15–60 µs (tPDHIGH), DS18B20 pulls DQ low for 60–240 µs (tPDLOW). Master RX window must span at least 480 µs (tRSTH).",
                    "Write 1 Time Slot: Master pulls DQ low and releases within 1–15 µs (tLOW1); slot duration must be ≥ 60 µs with ≥ 1 µs recovery (tREC).",
                    "Write 0 Time Slot: Master pulls DQ low and holds low for 60–120 µs (tLOW0) before releasing for ≥ 1 µs recovery (tREC). Sensor samples between 15 µs and 60 µs from slot start.",
                    "Read Time Slot Margin: Master pulls DQ low for ≥ 1 µs (tINIT) and releases; DS18B20 data is valid for only 15 µs (tRDV) from the falling edge. Keep tINIT + tRC + tSAMPLE < 15 µs, sampling close to the end of the 15 µs window to maximize RC rise-time margin.",
                ],
                "callouts": [
                    {
                        "type": "CAUTION",
                        "title": "Parasite Power Reset Pulse Upper Limit (tRSTL > 960 µs)",
                        "body": (
                            "Under parasite power, holding the reset pulse low longer than 960 µs "
                            "can discharge the internal capacitor (CPP) and trigger an unintended "
                            "power-on reset. Keep reset pulses cleanly within 480 µs to 600 µs."
                        ),
                    }
                ],
            },
        ],
    },
    {
        "id": "ch7",
        "number": "7",
        "title": "Step-by-Step Firmware Transaction Examples",
        "intro": (
            "The two verified sequences below reconstruct the legacy Operation Examples (Page 18) "
            "into clean, step-numbered firmware blueprints—correcting the legacy footnote reference "
            "to zero-indexed scratchpad byte 8 (9th byte) for CRC verification."
        ),
        "sections": [
            {
                "id": "sec-7-1",
                "title": "7.1 Example 1: Multidrop Parasite-Powered Temperature Read",
                "paragraphs": [
                    "Scenario: Multiple parasite-powered DS18B20 sensors share one 1-Wire bus. The "
                    "master triggers a conversion on one targeted sensor using Match ROM [55h], "
                    "applies the strong pullup, reads all 9 scratchpad bytes, and validates CRC.",
                ],
                "table": {
                    "caption": "Table 7.1: Multidrop Parasite-Powered Conversion & Verified Read Sequence",
                    "headers": ["Step", "Direction", "Bus Data (LSB First)", "Master Action / Firmware Verification"],
                    "col_widths": [0.55, 0.8, 1.85, 3.3],
                    "rows": [
                        ["1", "Master Tx", "Reset Pulse (≥ 480 µs)", "Initialize the 1-Wire bus."],
                        ["2", "Sensor Rx", "Presence Pulse (60–240 µs)", "Confirm at least one DS18B20 responds."],
                        ["3", "Master Tx", "55h (Match ROM)", "Select single target sensor on multidrop bus."],
                        ["4", "Master Tx", "64-Bit ROM Code", "Send target sensor's unique 8-byte ROM ID."],
                        ["5", "Master Tx", "44h (Convert T)", "Start temperature A/D conversion."],
                        ["6", "Master Hold", "Strong Pullup on DQ", "Enable MOSFET pullup within 10 µs; hold for full tCONV (up to 750 ms)."],
                        ["7", "Master Tx", "Reset + Presence", "Re-initialize bus after conversion finishes."],
                        ["8", "Master Tx", "55h + 64-Bit ROM Code", "Re-address the same sensor."],
                        ["9", "Master Tx", "BEh (Read Scratchpad)", "Request scratchpad contents."],
                        ["10", "Sensor Rx", "9 Bytes (Bytes 0–8)", "Compute CRC-8 over bytes 0–7 and compare to byte 8; retry read if mismatch."],
                    ],
                },
            },
            {
                "id": "sec-7-2",
                "title": "7.2 Example 2: Single-Drop Threshold Write & EEPROM Copy",
                "paragraphs": [
                    "Scenario: One parasite-powered DS18B20 on the bus. The master writes TH, TL, "
                    "and the Configuration Register, reads back and verifies CRC, then commits "
                    "settings to nonvolatile EEPROM.",
                ],
                "table": {
                    "caption": "Table 7.2: Single-Drop Scratchpad Write, CRC Check & EEPROM Commit Sequence",
                    "headers": ["Step", "Direction", "Bus Data (LSB First)", "Master Action / Firmware Verification"],
                    "col_widths": [0.55, 0.8, 1.85, 3.3],
                    "rows": [
                        ["1", "Tx / Rx", "Reset + Presence", "Initialize single-drop bus."],
                        ["2", "Master Tx", "CCh (Skip ROM)", "Address sole sensor without sending 64-bit ROM."],
                        ["3", "Master Tx", "4Eh (Write Scratchpad)", "Prepare to write bytes 2, 3, and 4."],
                        ["4", "Master Tx", "3 Bytes (TH, TL, Config)", "Transmit all 3 bytes before issuing any reset."],
                        ["5", "Tx / Rx", "Reset + Presence + CCh + BEh", "Re-initialize and read back scratchpad."],
                        ["6", "Sensor Rx", "9 Bytes (Bytes 0–8)", "Verify written bytes and CRC-8 (byte 8) before committing to EEPROM."],
                        ["7", "Tx / Rx", "Reset + Presence + CCh + 48h", "Issue Copy Scratchpad [48h] to commit bytes 2–4 to EEPROM."],
                        ["8", "Master Hold", "Strong Pullup on DQ", "Enable MOSFET pullup within 10 µs; hold high for ≥ 10 ms (tWR)."],
                    ],
                },
            },
        ],
    },
    {
        "id": "ch8",
        "number": "8",
        "title": "Electrical, NV Memory & AC Timing Specifications",
        "intro": (
            "All electrical and timing specifications below are verified verbatim against Pages 19–22 "
            "of the archived DS18B20 datasheet (Rev. 042208). Unless noted otherwise, parameters "
            "apply across -55°C to +125°C and VDD = 3.0 V to 5.5 V."
        ),
        "sections": [
            {
                "id": "sec-8-1",
                "title": "8.1 Absolute Maximum Ratings",
                "callouts": [
                    {
                        "type": "WARNING",
                        "title": "Stress Ratings Only",
                        "body": (
                            "Stresses beyond Absolute Maximum Ratings may permanently damage the "
                            "device. Functional operation above recommended DC/AC limits is not "
                            "implied, and extended exposure can degrade long-term reliability."
                        ),
                    }
                ],
                "table": {
                    "caption": "Table 8.1: Absolute Maximum Ratings",
                    "headers": ["Parameter", "Rating / Specification"],
                    "col_widths": [3.1, 3.4],
                    "rows": [
                        ["Voltage Range on Any Pin Relative to Ground", "-0.5 V to +6.0 V"],
                        ["Operating Temperature Range", "-55°C to +125°C"],
                        ["Storage Temperature Range", "-55°C to +125°C"],
                        ["Solder Temperature", "Refer to IPC/JEDEC J-STD-020 Specification"],
                    ],
                },
            },
            {
                "id": "sec-8-2",
                "title": "8.2 DC Electrical Characteristics",
                "table": {
                    "caption": "Table 8.2: DC Electrical Characteristics (-55°C to +125°C; VDD = 3.0 V to 5.5 V)",
                    "headers": ["Parameter", "Symbol", "Conditions", "Min", "Typ", "Max", "Units"],
                    "col_widths": [1.65, 0.7, 1.75, 0.6, 0.55, 0.75, 0.5],
                    "rows": [
                        ["Supply Voltage", "VDD", "Local Power", "+3.0", "—", "+5.5", "V"],
                        ["Pullup Supply Voltage", "VPU", "Parasite Power", "+3.0", "—", "+5.5", "V"],
                        ["Pullup Supply Voltage", "VPU", "Local Power", "+3.0", "—", "VDD", "V"],
                        ["Thermometer Error", "tERR", "-10°C to +85°C", "—", "—", "±0.5", "°C"],
                        ["Thermometer Error", "tERR", "-55°C to +125°C", "—", "—", "±2", "°C"],
                        ["Input Logic-Low", "VIL", "4 mA sink (0.5 V low-V parasite)", "-0.3", "—", "+0.8", "V"],
                        ["Input Logic-High", "VIH", "Local Power (1 mA source)", "+2.2", "—", "min(5.5, VDD+0.3)", "V"],
                        ["Input Logic-High", "VIH", "Parasite Power", "+3.0", "—", "min(5.5, VDD+0.3)", "V"],
                        ["Sink Current", "IL", "VI/O = 0.4 V", "4.0", "—", "—", "mA"],
                        ["Standby Current", "IDDS", "Up to +70°C (3 µA typ @ +125°C)", "—", "750", "1000", "nA"],
                        ["Active Current", "IDD", "VDD = 5 V (conversion / EEPROM)", "—", "1", "1.5", "mA"],
                        ["DQ Input Current", "IDQ", "DQ high (high-Z state)", "—", "5", "—", "µA"],
                        ["Long-Term Drift", "—", "1,000 hr @ +125°C, VDD = 5.5 V", "—", "±0.2", "—", "°C"],
                    ],
                },
            },
            {
                "id": "sec-8-3",
                "title": "8.3 AC Electrical & Nonvolatile Memory Timing Characteristics",
                "table": {
                    "caption": "Table 8.3: AC Timing & EEPROM Characteristics (VDD = 3.0 V to 5.5 V)",
                    "headers": ["Parameter", "Symbol", "Conditions", "Min", "Typ", "Max", "Units"],
                    "col_widths": [1.8, 0.75, 1.55, 0.6, 0.55, 0.7, 0.55],
                    "rows": [
                        ["NV Write Cycle Time", "tWR", "-55°C to +100°C", "—", "2", "10", "ms"],
                        ["EEPROM Write Endurance", "NEEWR", "-55°C to +55°C", "50k", "—", "—", "writes"],
                        ["EEPROM Data Retention", "tEEDR", "-55°C to +55°C", "10", "—", "—", "years"],
                        ["Conversion Time (9-bit)", "tCONV", "R1=0, R0=0", "—", "—", "93.75", "ms"],
                        ["Conversion Time (10-bit)", "tCONV", "R1=0, R0=1", "—", "—", "187.5", "ms"],
                        ["Conversion Time (11-bit)", "tCONV", "R1=1, R0=0", "—", "—", "375", "ms"],
                        ["Conversion Time (12-bit)", "tCONV", "R1=1, R0=1 (Default)", "—", "—", "750", "ms"],
                        ["Time to Strong Pullup On", "tSPON", "After Convert T / Copy", "—", "—", "10", "µs"],
                        ["Time Slot Duration", "tSLOT", "Read / Write slot", "60", "—", "120", "µs"],
                        ["Recovery Time", "tREC", "Between slots", "1", "—", "—", "µs"],
                        ["Write 0 Low Time", "tLOW0", "Master pulls DQ low", "60", "—", "120", "µs"],
                        ["Write 1 Low Time", "tLOW1", "Master pulls DQ low", "1", "—", "15", "µs"],
                        ["Read Data Valid", "tRDV", "From slot falling edge", "—", "—", "15", "µs"],
                        ["Reset Time High", "tRSTH", "Master RX window", "480", "—", "—", "µs"],
                        ["Reset Time Low", "tRSTL", "Parasite: >960 µs risks POR", "480", "—", "—", "µs"],
                        ["Presence-Detect High", "tPDHIGH", "Sensor wait after edge", "15", "—", "60", "µs"],
                        ["Presence-Detect Low", "tPDLOW", "Sensor presence pulse", "60", "—", "240", "µs"],
                        ["Pin Capacitance", "CIN/OUT", "DQ pin", "—", "—", "25", "pF"],
                    ],
                },
            },
            {
                "id": "sec-8-4",
                "title": "8.4 Source Revision History & Related Application Notes",
                "paragraphs": [
                    "Related Maxim / Analog Devices application notes cited in the legacy source: "
                    "AN27 (1-Wire CRCs), AN74 (iButtons via Serial Interfaces), AN122 (Li-Ion "
                    "Battery Packs), AN126 (1-Wire Software Timing), AN162 (Microcontroller "
                    "Interfacing), AN208 (Bandgap Error Curve Fitting), AN2420 (PICmicro 1-Wire), "
                    "and AN3754 (Isolated Power and Data).",
                ],
                "table": {
                    "caption": "Table 8.4: Source Datasheet & Handbook Overhaul Revision History",
                    "headers": ["Revision", "Date", "Summary of Changes"],
                    "col_widths": [1.1, 1.1, 4.3],
                    "rows": [
                        ["Rev. 030107", "2007-03-01", "Legacy source: removed +220°C reflow oven value; retained IPC/JEDEC J-STD-020 reference."],
                        ["Rev. 101207", "2007-10-12", "Legacy source: clarified 'or equal to' TH alarm trigger condition; corrected Memory and Config Register descriptions."],
                        ["Rev. 042208", "2008-04-22", "Legacy source: added TO-92 straight-lead ('SL') tape-and-reel ordering options."],
                        ["Overhaul 2.0", "2026", "Complete editorial & structural rebuild into 8 chapters, unified tables, vector pinout diagram, safety callouts, Word styles/TOC, and bookmarked PDF; fixed legacy typos ('ACTIVITYAFTER', 'resister', 'desciption', 'byte 9')."],
                    ],
                },
            },
        ],
    },
]
