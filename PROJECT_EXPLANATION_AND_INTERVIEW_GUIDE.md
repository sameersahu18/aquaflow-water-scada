# AquaFlow - Smart Water SCADA & Automated Pumping System
## Complete Plain-English Project Guide & Interview Preparation

---

# PART 1: What is this project and how does it actually work? (Plain English)

### 1. The Real-World Problem (Why does this exist?)
In every town and city, water comes from a natural source (river, lake, or groundwater) into a large underground tank called a **Sump** or **Reservoir**.
From there, heavy electric motor pumps push that water through huge pipelines into tall **Overhead Water Tanks** (water towers) that you see in neighborhoods. Gravity then supplies water to people's taps.

Normally, humans manually turn pumps on and off. But this causes 4 massive real-world problems:
1. **Pumps burn out (Dry Run):** If the underground tank runs empty and someone leaves the pump running, the pump sucks air, overheats, and burns its internal motor within minutes.
2. **Tanks overflow:** If the operator forgets to turn off the pump, thousands of liters of clean drinking water spill over the top of the tower and are wasted.
3. **Huge electricity bills:** Electricity is cheap at night (off-peak) and expensive during evening peak hours. Pumping at the wrong time wastes lakhs of rupees in power.
4. **Hidden pipe bursts and leaks:** Underground pipes burst or develop cracks. Thousands of liters of water leak into the soil without anyone noticing until roads collapse or taps run dry.

---

### 2. What did YOU build? (Your Project Solution)
You built an **interactive SCADA and pumping simulation** that demonstrates supervisory monitoring and pump control. It is a software demo, not a safety-certified controller or a connection to live equipment:

```
[Underground Sump] 
       │  (Water level sensor watches water height)
       ▼
[Dual Water Pumps: Lead & Lag]
       │  (Simulated pump controls and operator-selected duty pump)
       ▼
[Ultrasonic Flowmeter & Pressure Sensor]
       │  (Monitors water speed and pipe pressure in real time)
       ▼
[Overhead Water Tank (OHT)]
       │  (Fills automatically; stops before overflowing)
       ▼
[City / Neighborhood Taps]
       │  (Water consumed by households)
```

---

### 3. How does it work step-by-step?

#### A. Automated Level Control (No overflows, no pump burns)
* **Start Trigger:** When the overhead tank level drops below **40%**, the PLC automatically turns ON the pump.
* **Stop Trigger (Anti-Overflow):** When the overhead tank reaches **95%**, the PLC automatically cuts power to the pump.
* **Dry-Run Protection (Safety Stop):** If the underground sump drops below **15%**, the system immediately trips the pump and sets off a loud alarm so the motor never runs dry.

#### B. Lead-Lag Duty Alternation (Why 2 pumps?)
* You have two pumps: **Pump 1** and **Pump 2**.
* If you run only Pump 1 every day, it will break down quickly while Pump 2 sits idle.
* The dashboard lets the operator manually swap the designated lead pump. It does not automatically balance run-hours or prove equal wear.

#### C. Smart Leak & Burst Detection (Mass Balance)
* Think of it like a bank account: **Money In must equal Money Out**.
* Your flowmeter at the pump measures: $120 \text{ m}^3/\text{hr}$ pumped out.
* The consumer meter in the neighborhood measures: $110 \text{ m}^3/\text{hr}$ received.
* Normal friction loss is small ($< 5\%$).
* **If a pipe bursts:** The flowmeter sends $120 \text{ m}^3/\text{hr}$, but only $85 \text{ m}^3/\text{hr}$ reaches the neighborhood.
* Your system immediately detects: *“35 m³/hr is missing! That’s a 29% loss!”*
* It immediately flags a **CRITICAL BURST ALARM** on the SCADA screen so technicians can fix the pipe immediately.

#### D. Time-of-Day (ToD) Electricity Saver
* Electricity companies charge different rates depending on the time of day:
  * **Night (Off-Peak):** ₹4.2 per unit (Cheap)
  * **Evening (Peak):** ₹9.8 per unit (Very Expensive)
* The dashboard demonstrates tariff periods and peak-hour load shedding. There is no baseline comparison or tariff optimization study, so no quantified cost-saving claim is supported.

---

# PART 2: Is this project enough for a technical interview?

### Can this project support a technical interview?
Most candidates list generic academic projects like "To-Do List App", "Face Recognition Attendance", or basic Arduino blink circuits. 
Interviewers in industrial automation, infrastructure, EPC, and IoT companies (such as SPML, L&T, Siemens, Schneider Electric, ABB, Voltas, Honeywell) look for candidates who understand **real-world industrial systems**:
1. **Safety Interlocks & Failure Protection** (You implemented Dry-Run and Overfill).
2. **Redundancy & Mechanical Reliability** (You implemented Lead-Lag Duty Alternation).
3. **Loss Minimization** (You implemented Mass-Balance Non-Revenue Water Leak Detection).
4. **Protocols & Architecture** (You know what Modbus-TCP registers are and how SCADA interfaces with PLCs).

If you can speak about these 4 points naturally, you will outperform 90% of candidates applying for automation and infrastructure roles.

---

# PART 3: Resume Section (Ready to copy & paste)

```markdown
AquaFlow: Smart Water SCADA & Automated Pumping Digital Twin
Technologies: SCADA/HMI simulation, Python, JavaScript, SVG, Chart.js, in-memory Modbus-style register map, CSV telemetry
* Designed an industrial supervisory control (SCADA) Digital Twin simulation for municipal bulk water distribution and pumping station automation.
* Built an interactive dual-pump SCADA simulation with manual duty selection and Low-Low (15%) / High-High (95%) protective interlocks.
* Engineered real-time Mass-Balance leak detection (ΔQ = Intake Flow - Demand Flow) to flag pipeline ruptures and track Non-Revenue Water (NRW).
* Added a tariff-mode demonstration with peak load shedding; no measured savings are claimed.
* Developed a local Modbus-style register map and CSV telemetry logger. No Modbus-TCP transport or live PLC/RTU connection is implemented.
```

---

# PART 4: The 30-Second Elevator Pitch (Memorize This!)

When the interviewer says: **"Tell me about this Smart Water project on your resume."**

> *"Sir/Ma'am, in municipal water networks, the biggest challenges are pump motor burnouts due to dry running, water wastage from tank overflows, high electricity costs, and undetected underground pipe leaks.*  
>  
> *To explore this, I built a SCADA and pump-control simulation called AquaFlow. It demonstrates level-based pump control, protective trips, a configurable leak alarm, and tariff-based peak load shedding. I can explain the assumptions and limitations: it is not connected to a PLC or live Modbus device, duty swaps are operator-triggered, and I have not measured energy savings.*
>  
> *I added a configurable leak scenario that raises an alarm when modeled losses exceed 15%, plus a tariff demonstration that sheds load during peak periods. I have not measured a cost saving, and telemetry is local rather than connected to a Modbus device.*

---

# PART 5: Top 6 Technical Interview Questions & Exact Answers

#### Q1: What is "Cavitation" and why do you trip the pump at 15%?
**Answer:**  
*"When water level in the suction tank drops too low, the available suction pressure (NPSH Available) drops below the required pressure (NPSH Required). This causes tiny vapor bubbles to form inside the water. When these bubbles hit the high pressure near the pump impeller, they collapse violently with shockwaves that pit and destroy the metal impeller blades and mechanical seals. Tripping the pump at 15% ensures there is always enough suction head to prevent cavitation."*

#### Q2: What is the purpose of Lead-Lag alternation?
**Answer:**  
*"A lead-lag arrangement assigns one pump as duty and another as standby or assist. My demo lets an operator swap the lead designation; automatic run-hour balancing is a possible next step, but is not implemented here."*

#### Q3: How does your leak detection algorithm work?
**Answer:**  
*"The demo injects a configurable leak flow and calculates its share of pump flow. If modeled loss exceeds 15%, it raises an alarm. A real deployment would compare synchronized inlet and district meter readings and account for normal usage and measurement uncertainty."*

#### Q4: What is Modbus and why did you use it?
**Answer:**  
*"Modbus is an industrial protocol used between controllers and supervisory systems. My Python code has a local in-memory map of holding-register-style addresses; the browser runs a separate simulation. There is no Modbus TCP client/server or live RTU polling in this project."*

#### Q5: What is Non-Revenue Water (NRW)?
**Answer:**  
*"Non-Revenue Water is water that has been produced and pumped but gets lost before it reaches the customer through leaks, pipe bursts, or meter inaccuracies. Minimizing NRW below 15% is the primary benchmark for modern water utilities."*

#### Q6: How does Time-of-Day (ToD) tariff optimization save money?
**Answer:**  
*"The demo uses illustrative tariff values and can shed load during a peak period when the tank is above its minimum level. It does not compare optimized and baseline schedules, so I cannot claim a savings percentage. A real scheduler needs local tariffs, demand forecasts, storage limits, and pump constraints."*
