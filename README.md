# AquaFlow: Smart Water SCADA & Automated Pumping Digital Twin

An industrial SCADA (Supervisory Control and Data Acquisition) Digital Twin and automated pump station simulation engineered for municipal bulk water supply networks and distribution grids.

---

## 📌 Project Overview

In municipal water supply systems, manual pump operation frequently leads to pump motor burnouts (from dry running), reservoir overflows, excessive electricity consumption, and undetected pipeline bursts.

**AquaFlow** is an end-to-end supervisory simulation providing:
* **Interactive SCADA Digital Twin (HMI Dashboard):** Real-time animated P&ID diagram showing live tank levels, rotating pump impellers, and dynamic pipeline flows.
* **PLC-Style Safety Interlocks:** Low-Low level (15%) dry-run and High-High level (95%) overfill cutoffs in the simulation.
* **Dual-Pump Controls:** Pump state, fault injection, and a manual duty swap demonstration.
* **Leak Scenario:** Injected pump-flow loss raises an NRW alarm when modeled loss exceeds 15%.
* **Time-of-Day (ToD) Demonstration:** Tariff periods and an energy mode illustrate peak load shedding; no savings study is included.
* **Simulated Telemetry:** A Python in-memory register map and CSV history; this project does not connect to a Modbus-TCP device.

---

## 🛠️ Architecture

```text
[Raw Water Sump / Intake]
         │ (FT-101 Ultrasonic Flowmeter)
         ▼
[Pumping Station] ── (Dual Pump Lead/Lag Interlock: Pump-01 & Pump-02)
         │ (Pressure Transmitter PT-101)
         ▼
[Water Treatment Inline Stage] ── (Chlorine Dosing / Quality Telemetry)
         │
         ▼ (Bulk Transmission Main - Leak Detection Point)
[Overhead Tank (OHT) / Balancing Reservoir]
         │
         ▼ (District Metered Area DMA-04)
[Consumer Distribution Network]
```

---

## 📋 Modbus Register Mapping (Standard Holding Registers)

| Register Address | Parameter | Data Type | Engineering Units / Scale |
|---|---|---|---|
| `40001` | Sump Water Level | UINT16 | `0.1 %` (e.g., 750 = 75.0%) |
| `40002` | OHT Water Level | UINT16 | `0.1 %` (e.g., 480 = 48.0%) |
| `40003` | Discharge Flow Rate (FT-101) | UINT16 | `0.1 m³/hr` (e.g., 1200 = 120.0 m³/h) |
| `40004` | Line Pressure (PT-101) | UINT16 | `0.01 bar` (e.g., 420 = 4.20 bar) |
| `40005` | Pump-01 Status | UINT16 | `0: Stopped, 1: Running, 2: Tripped` |
| `40006` | Pump-02 Status | UINT16 | `0: Standby, 1: Running, 2: Tripped` |
| `40007` | Active Motor Power | UINT16 | `0.1 kW` (e.g., 185 = 18.5 kW) |
| `40011` | Non-Revenue Water (NRW) | UINT16 | `0.1 %` (e.g., 42 = 4.2%) |
| `40013` | ESD Safety State | UINT16 | `0: Normal, 1: Emergency Shutdown` |

---

## 💻 How to Run the Project

### 1. Web SCADA HMI Dashboard
Open `index.html` in any web browser (Chrome, Edge, Firefox) or serve it locally:
```bash
python -m http.server 8080
# Open http://localhost:8080
```

### 2. Python Telemetry Simulation
Run the simulation script to view console telemetry, a timed leak demonstration, and CSV generation:
```bash
python scada_engine.py
```

---

## 📚 Documentation & Interview Guide
For full plain-English system explanation, resume bullets, elevator pitch, and technical Q&As:
* Refer to [PROJECT_EXPLANATION_AND_INTERVIEW_GUIDE.md](file:///C:/Users/samee/.gemini/antigravity/scratch/spml-smart-water-scada/PROJECT_EXPLANATION_AND_INTERVIEW_GUIDE.md)
