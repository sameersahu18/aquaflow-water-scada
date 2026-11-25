"""
AQUAFLOW - SMART WATER SCADA & AUTOMATED PUMPING ENGINE
Description:
    Industrial PLC State Machine, Modbus Register Map, and Mass-Balance
    Leak Detection Simulation for Municipal Water Supply and Treatment Networks.
Conforms to:
    - Industrial Supervisory Control and Data Acquisition (SCADA) Standards
    - PLC-style interlock patterns for demonstration (not certified PLC software)
    - Local Modbus-style register map (no TCP transport)
"""

import time
import random
import datetime
import os
import csv

class ModbusMemoryMap:
    """Simulates a local Modbus-style holding-register map (no network transport)."""
    def __init__(self):
        self.registers = {
            40001: 750,   # Sump Level (0.1% resolution -> 75.0%)
            40002: 480,   # OHT Level (0.1% resolution -> 48.0%)
            40003: 1200,  # FT-101 Flow Rate (0.1 m3/h -> 120.0 m3/h)
            40004: 420,   # PT-101 Pressure (0.01 bar -> 4.20 bar)
            40005: 1,     # Pump-01 Status (0: OFF, 1: RUN, 2: FAULT)
            40006: 0,     # Pump-02 Status (0: OFF, 1: RUN, 2: FAULT)
            40007: 185,   # Active Motor Power (0.1 kW -> 18.5 kW)
            40008: 72,    # Water Quality: pH (0.1 -> 7.2)
            40009: 6,     # Water Quality: Turbidity (0.1 NTU -> 0.6 NTU)
            40010: 35,    # Residual Chlorine (0.01 ppm -> 0.35 ppm)
            40011: 42,    # Non-Revenue Water % (0.1% -> 4.2%)
            40012: 1,     # SCADA Mode (1: AUTO, 2: MANUAL, 3: ToD SAVER)
            40013: 0,     # ESD Status (0: HEALTHY, 1: EMERGENCY SHUTDOWN)
        }

    def write(self, address, value):
        self.registers[address] = int(value)

    def read(self, address):
        return self.registers.get(address, 0)


class SmartWaterSCADAEngine:
    def __init__(self):
        self.modbus = ModbusMemoryMap()
        self.mode = "AUTO"  # AUTO, MANUAL, ToD
        self.esd_active = False
        
        # Hydraulic capacities (Liters)
        self.sump_capacity = 500_000
        self.oht_capacity = 500_000
        
        # Physical parameters
        self.sump_level = 75.0      # %
        self.oht_level = 48.0       # %
        self.lead_pump = 1          # Pump 1 or 2
        self.pump1_status = 1       # 1=RUN, 0=STOP, 2=FAULT
        self.pump2_status = 0
        self.cycle_count = 14
        
        # Flow rates (m3/h)
        self.sump_inflow = 130.0
        self.dma_demand = 110.0
        self.simulated_leak = 0.0
        
        # Power & Energy
        self.total_kwh = 142.8
        
        # Telemetry Log
        self.log_file = os.path.join(os.path.dirname(__file__), "scada_telemetry_history.csv")
        self._init_csv()

    def _init_csv(self):
        if not os.path.exists(self.log_file):
            with open(self.log_file, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Timestamp", "Sump_Pct", "OHT_Pct", "Inflow_m3h", 
                    "Pumping_m3h", "Pressure_bar", "Pump1", "Pump2", 
                    "NRW_Loss_Pct", "Power_kW", "Alarms"
                ])

    def evaluate_interlocks(self):
        """
        Demonstrates PLC-style interlock logic:
        1. Low-Low Level Cutoff (Cavitation protection).
        2. High-High Level Cutoff (Anti-overflow).
        3. Automatic low-level demand start.
        4. Mass-Balance Leak Anomaly Flagging.
        """
        alarms = []

        if self.esd_active:
            self.pump1_status = 0
            self.pump2_status = 0
            alarms.append("CRITICAL: ESD TRIPPED")
            return alarms

        # Protective trips apply in every operating mode, including MANUAL.
        if self.sump_level <= 15.0:
            if self.pump1_status == 1 or self.pump2_status == 1:
                self.pump1_status = 0
                self.pump2_status = 0
                alarms.append("INTERLOCK TRIP: Sump Low-Low (15%) Dry-Run Cutoff")
        elif self.oht_level >= 95.0:
            if self.pump1_status == 1 or self.pump2_status == 1:
                self.pump1_status = 0
                self.pump2_status = 0
                alarms.append("INTERLOCK CUTOFF: OHT High-High (95%) Reached")

        if self.mode == "AUTO" and self.sump_level > 15.0 and self.oht_level < 95.0:
            # 3. Demand Trigger (OHT <= 40%) - Start Lead Pump
            if self.oht_level <= 40.0:
                if self.pump1_status == 0 and self.pump2_status == 0:
                    if self.lead_pump == 1:
                        self.pump1_status = 1
                    else:
                        self.pump2_status = 1
                    alarms.append(f"AUTO-START: OHT Low (40%). Pump-0{self.lead_pump} started.")

        # 4. Mass-Balance Leak Detection
        # Delta Q = Pumping Inflow - Consumed Outflow
        total_pump_flow = (120.0 if self.pump1_status == 1 else 0) + (120.0 if self.pump2_status == 1 else 0)
        nrw_pct = (self.simulated_leak / total_pump_flow * 100) if total_pump_flow > 0 else 4.0

        if nrw_pct > 15.0:
            alarms.append(f"BURST ALARM: Non-Revenue Water = {nrw_pct:.1f}% (> 15% limit)")

        return alarms

    def step(self):
        """Simulates 1 discrete SCADA scan cycle (1 second)."""
        alarms = self.evaluate_interlocks()

        # Compute dynamic flow rates
        pump_flow = 0.0
        kw = 0.0
        if self.pump1_status == 1:
            pump_flow += 120.0
            kw += 18.5
        if self.pump2_status == 1:
            pump_flow += 120.0
            kw += 18.5

        # Pressure calculation (bar)
        if pump_flow > 0:
            pressure = 4.2 - (self.simulated_leak * 0.02) + (random.uniform(-0.04, 0.04))
        else:
            pressure = 0.5 + random.uniform(0.0, 0.05)

        # Dynamic tank mass balance
        sump_delta = ((self.sump_inflow - pump_flow) / (self.sump_capacity / 1000)) * (100 / 3600)
        self.sump_level = max(5.0, min(98.0, self.sump_level + sump_delta))

        delivered_oht = max(0.0, pump_flow - self.simulated_leak)
        oht_delta = ((delivered_oht - self.dma_demand) / (self.oht_capacity / 1000)) * (100 / 3600)
        self.oht_level = max(5.0, min(99.0, self.oht_level + oht_delta))

        # Energy update
        self.total_kwh += (kw / 3600.0)

        # Non-Revenue Water %
        nrw_pct = (self.simulated_leak / pump_flow * 100) if pump_flow > 0 else 4.2

        # Sync with Modbus Registers
        self.modbus.write(40001, int(self.sump_level * 10))
        self.modbus.write(40002, int(self.oht_level * 10))
        self.modbus.write(40003, int(pump_flow * 10))
        self.modbus.write(40004, int(pressure * 100))
        self.modbus.write(40005, self.pump1_status)
        self.modbus.write(40006, self.pump2_status)
        self.modbus.write(40007, int(kw * 10))
        self.modbus.write(40012, {"AUTO": 1, "MANUAL": 2, "ENERGY": 3}.get(self.mode, 1))
        self.modbus.write(40013, int(self.esd_active))
        self.modbus.write(40011, int(nrw_pct * 10))

        # Record to telemetry log
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.log_file, mode="a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                ts, round(self.sump_level, 1), round(self.oht_level, 1),
                self.sump_inflow, pump_flow, round(pressure, 2),
                "RUN" if self.pump1_status == 1 else "STOP",
                "RUN" if self.pump2_status == 1 else "STOP",
                round(nrw_pct, 1), kw, "; ".join(alarms) if alarms else "NORMAL"
            ])

        return {
            "timestamp": ts,
            "sump_pct": self.sump_level,
            "oht_pct": self.oht_level,
            "pump_flow": pump_flow,
            "pressure": pressure,
            "pump1": self.pump1_status,
            "pump2": self.pump2_status,
            "nrw_pct": nrw_pct,
            "kw": kw,
            "alarms": alarms
        }


def run_live_console():
    engine = SmartWaterSCADAEngine()
    print("=" * 70)
    print(" AQUAFLOW - SMART WATER SCADA & AUTOMATED PUMPING ENGINE ")
    print(" Architecture: Pumping Simulation | In-memory Register Telemetry ")
    print("=" * 70)
    print("Press Ctrl+C to exit.\n")

    step_count = 0
    try:
        while True:
            step_count += 1
            # Inject an automated leak test at step 6
            if step_count == 6:
                engine.simulated_leak = 35.0
                print("\n[EVENT INJECTION] Simulating Pipe Burst / Leak (35 m3/h)...\n")
            elif step_count == 12:
                engine.simulated_leak = 0.0
                print("\n[EVENT INJECTION] Pipe Leak Repaired / Repressurized...\n")

            metrics = engine.step()

            p1_str = "\033[92mRUN\033[0m" if metrics["pump1"] == 1 else "\033[90mOFF\033[0m"
            p2_str = "\033[92mRUN\033[0m" if metrics["pump2"] == 1 else "\033[90mOFF\033[0m"
            alarm_str = f" | \033[91mALARMS: {', '.join(metrics['alarms'])}\033[0m" if metrics["alarms"] else " | \033[92mStatus: HEALTHY\033[0m"

            print(
                f"[{metrics['timestamp']}] "
                f"Sump: {metrics['sump_pct']:5.1f}% | "
                f"OHT: {metrics['oht_pct']:5.1f}% | "
                f"Flow: {metrics['pump_flow']:5.1f} m3/h | "
                f"Press: {metrics['pressure']:4.2f} bar | "
                f"P1:[{p1_str}] P2:[{p2_str}] | "
                f"NRW: {metrics['nrw_pct']:4.1f}%"
                f"{alarm_str}"
            )
            time.sleep(1.0)
            if step_count >= 15:
                print("\nDemo cycle completed 15 scans successfully.")
                print(f"Data saved to: {engine.log_file}")
                break
    except KeyboardInterrupt:
        print("\nSCADA Engine stopped safely.")


if __name__ == "__main__":
    run_live_console()
