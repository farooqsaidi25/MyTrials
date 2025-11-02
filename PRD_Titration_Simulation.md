# Product Requirements Document: Interactive Acid–Base Titration Simulation

**Summary:** An interactive, web-based simulation that allows users to perform a complete acid-base titration experiment virtually, from preparation to calculation, using standard lab equipment and chemicals.

---

## 1. Objectives and Goals

The primary goal of this project is to create an accessible, realistic, and engaging educational tool for learning chemistry.

### Educational Goals
- **Conceptual Understanding:** To help students grasp the core principles of stoichiometry, molarity, and acid-base reactions.
- **Procedural Proficiency:** To familiarize users with the step-by-step procedure of a titration experiment in a controlled environment.
- **Safety and Accessibility:** To provide a safe alternative to wet labs, eliminating chemical exposure risks and the need for expensive equipment, making it accessible to all learners.
- **Data Literacy:** To train students in recording, analyzing, and interpreting experimental data.

### Functional Goals
- **Interactive Simulation:** Deliver a high-fidelity simulation where users can manipulate equipment and observe realistic outcomes.
- **Real-time Feedback:** Provide instant visual feedback (e.g., color change) and automated calculations.
- **Offline First:** Ensure the application runs entirely in the browser without needing an internet connection, making it suitable for low-resource environments.
- **Cross-Platform Compatibility:** Function seamlessly on modern web browsers across desktops, laptops, and tablets.

---

## 2. User Roles and Stories

- **As a high school student,** I want to perform a virtual titration so I can practice the technique safely, repeat the experiment as many times as I need, and feel more confident before performing it in a real lab.
- **As a chemistry teacher,** I want to use this simulation as an engaging pre-lab activity to introduce the titration process and as a tool for remote or hybrid learning scenarios.
- **As a homeschool educator,** I want a safe, cost-effective, and interactive tool to demonstrate complex chemistry experiments without needing a physical laboratory.

---

## 3. Step-by-Step User Flow

The user journey is designed to mirror a real-world lab experiment.

1.  **Landing Page:** User is greeted with the title, a brief introduction to titration, and a prominent "Start Experiment" button.
2.  **Lab Bench & Setup:** The user enters the virtual lab. An instruction panel guides them to select the necessary equipment from a shelf: burette, stand, pipette, conical flask, beaker, and funnel.
3.  **Preparation:**
    -   User selects the chemicals: `0.1 M NaOH` (titrant), `? M HCl` (analyte), and `Phenolphthalein` (indicator).
    -   The simulation guides the user through animated sequences for:
        -   Rinsing the burette with NaOH solution.
        -   Filling the burette with NaOH using a funnel.
        -   Pipetting a precise volume (e.g., 25 mL) of HCl into the conical flask.
        -   Adding a few drops of phenolphthalein to the conical flask.
4.  **Titration:**
    -   The user records the initial volume reading from the burette.
    -   The user interacts with a control (e.g., a slider or button) for the burette tap to release NaOH into the flask. The control allows for "fully open," "drip," and "closed" states.
    -   The solution in the flask is continuously "swirled" via animation.
    -   As the volume of NaOH added approaches the equivalence point, the pink color appears and disappears more slowly.
    -   At the endpoint, the solution turns a persistent pale pink. The simulation can auto-stop if the user overshoots the endpoint significantly.
5.  **Data Recording and Calculation:**
    -   The user records the final burette volume.
    -   The system automatically calculates and displays: **Volume of NaOH used**.
    -   The user is prompted to perform the calculation for the molarity of HCl using the formula `M1V1 = M2V2`.
    -   An integrated calculator and a "Show Calculation" button are available for support.
    -   A real-time graph of **pH vs. Volume of NaOH added** is plotted.
6.  **Results & Export:**
    -   A summary table shows data for multiple trials (Trial #, Initial Vol., Final Vol., Vol. Used, Calculated Molarity).
    -   The user can export this table as a **CSV** or print a report to **PDF**.
    -   A "Reset" button allows the user to start a new experiment, clearing the lab bench.

---

## 4. Functional Requirements

### FR-1: Equipment Selection
- Users must be able to select and place the following equipment onto the virtual lab bench: Burette, Pipette (25mL), Conical Flask (250mL), Beaker (100mL), Funnel, and Burette Stand.
- An info button for each piece of equipment should describe its function.

### FR-2: Chemical Selection and Preparation
- Users must be able to select predefined chemicals: `0.1 M NaOH`, `HCl` of unknown concentration, and `Phenolphthalein`.
- Animations must visually represent the pouring and filling of the burette and pipette.
- Liquid levels in the glassware must decrease/increase realistically during transfers.

### FR-3: Titration Control Logic
- The burette tap control must allow users to start, pause, and stop the flow of the titrant.
- A "drip-by-drip" mode must be available for fine control near the endpoint.
- The simulation must include a reset function to start the experiment over.

### FR-4: Data Recording and Display
- The burette must be readable to two decimal places (e.g., 12.05 mL). A zoom-in feature should assist with reading.
- A digital notepad or data table must be available for users to record initial and final burette readings.
- The system must automatically calculate the volume of titrant used (`Final - Initial`).

### FR-5: Automatic Calculations and Graphing
- The application must automatically calculate the molarity of the HCl once the user inputs the necessary data.
- The application must generate and display a real-time titration curve (pH vs. Volume of NaOH added).

### FR-6: Export and Print Function
- Users must be able to export their trial data as a CSV file.
- Users must be able to generate a simple, printable PDF report summarizing their results.

### FR-7: Safety and Instructions
- On-screen instructions must guide the user through each step of the experiment.
- Pop-up safety warnings should appear if the user performs an incorrect action (e.g., "Always add acid to water, not the other way around," even if not applicable here, it sets a precedent).

---

## 5. Acceptance Criteria

### AC-1: Equipment Setup
- `[ ]` All required equipment can be dragged and dropped onto the workbench.
- `[ ]` The burette correctly snaps into the stand.
- `[ ]` Each piece of equipment has a descriptive tooltip on hover.

### AC-2: Titration Simulation
- `[ ]` The burette can be filled with NaOH and the level is correctly displayed.
- `[ ]` The pipette correctly transfers 25mL of HCl to the flask.
- `[ ]` Adding phenolphthalein turns the HCl solution colorless.
- `[ ]` Opening the burette tap decreases the liquid level in the burette and increases it in the flask.
- `[ ]` The flask solution turns pale pink at the calculated endpoint and a darker magenta if significantly overshot.
- `[ ]` The color change is persistent after swirling for at least 30 seconds (simulated).

### AC-3: Data and Results
- `[ ]` The burette readings are accurate to ±0.02 mL.
- `[ ]` The calculated HCl molarity is correct based on the input data.
- `[ ]` The generated titration curve shows a sharp increase in pH at the equivalence point.
- `[ ]` The CSV export contains all the data from the results table.
- `[ ]` The PDF report is well-formatted and includes the data table and the graph.

---

## 6. UI/UX Design Notes

- **Layout:** Clean and uncluttered. Use a two-panel layout: the left panel (80% width) for the virtual lab bench, and the right panel (20%) for instructions, data entry, and controls.
- **Color Scheme:** Use a calm, professional palette (e.g., light grays, blues) to mimic a lab environment. Use contrasting colors for interactive elements (buttons, controls) for accessibility.
- **Animations:** Animations should be smooth and illustrative, not distracting. For example, pouring liquids should follow a simple, fluid path.
- **Equipment Arrangement (ASCII Wireframe):**
  ```
  +-------------------------------------------------+---------------------+
  |                                                 | [ Instructions ]    |
  |      [Burette Stand]                            | Step 1: Do this...  |
  |           | |                                   |                     |
  |          /   \                                  |---------------------|
  |         |     | <--- Burette                    | [ Data Table ]      |
  |         |     |                                 | Trial | Init | Fin  |
  |          \   /                                  |   1   | 0.00 | ...  |
  |           | |                                   |                     |
  |                                                 |---------------------|
  |       [Conical Flask]                           | [ Controls ]        |
  |         \_____/                                 | Tap: [Open] [Drip]  |
  |                                                 |       [Reset Exp]   |
  +-------------------------------------------------+---------------------+
  | [Equipment Shelf: Beaker, Pipette, Funnel]      | [Export] [Print]    |
  +-------------------------------------------------+---------------------+
  ```

---

## 7. Technical Architecture

- **Front-End Stack:** HTML5, CSS3, JavaScript (ES6+). No server-side dependencies.
- **Graphics:** Use SVG for crisp, scalable 2D representations of lab equipment. **Three.js** or **Canvas API** can be used for more realistic 2D/3D liquid animations if performance allows.
- **Data Handling:** Use browser **Local Storage** to save the user's progress or data between sessions. Experiment results will be stored in a simple JSON format.
- **Export Libraries:**
    -   **CSV:** A simple custom function to convert a JSON object to a CSV string.
    -   **PDF:** **jsPDF** or a similar lightweight library for generating the PDF report.
- **Graphing Library:** **Chart.js** or **D3.js** for plotting the titration curve.

---

## 8. Data Schema

Experiment data will be stored locally as a JSON object.

```json
{
  "experimentId": "uuid-1234-abcd",
  "timestamp": "2023-10-27T10:00:00Z",
  "settings": {
    "naohMolarity": 0.1,
    "hclVolume": 25.0
  },
  "trials": [
    {
      "trialId": 1,
      "initialBuretteReading": 0.50,
      "finalBuretteReading": 25.55,
      "volumeUsed": 25.05,
      "calculatedHclMolarity": 0.1002
    },
    {
      "trialId": 2,
      "initialBuretteReading": 0.20,
      "finalBuretteReading": 25.22,
      "volumeUsed": 25.02,
      "calculatedHclMolarity": 0.1001
    }
  ]
}
```

---

## 9. Simulation Algorithm Outline

1.  **Pouring Animation Logic:**
    -   When a source container is "poured" into a target container, calculate the change in volume over time (`dV/dt`).
    -   Use `requestAnimationFrame` to smoothly decrease the source liquid level and increase the target liquid level.
2.  **Color Transition Logic:**
    -   The color of the flask solution is determined by the simulated pH.
    -   pH is calculated based on the moles of H+ remaining.
    -   `pH < 8.2`: Colorless (phenolphthalein).
    -   `8.2 <= pH <= 10.0`: Transition from colorless to pale pink. The color's alpha channel can be tied to the pH value in this range.
    -   `pH > 10.0`: Pink/Magenta.
3.  **Endpoint Detection:**
    -   The simulation pre-calculates the exact volume of NaOH needed for neutralization (the "true endpoint").
    -   The color change logic is triggered based on proximity to this true endpoint.
    -   **Auto-Stop Behavior:** If the volume added exceeds the endpoint by a certain threshold (e.g., 2 mL), the simulation can pause and show a message: "You have overshot the endpoint. Try to be more precise in the next trial."

---

## 10. Testing Plan

- **Unit Tests:** Test individual functions, especially the calculation logic (`calculateMolarity`, `calculatePH`).
- **Integration Tests:** Verify that components work together (e.g., controlling the tap correctly updates the burette volume and flask liquid).
- **Acceptance Tests (Manual):**
    -   Perform a full titration from start to finish and verify the final calculated molarity is correct.
    -   Test all buttons and interactive elements (reset, export, print).
    -   Test the simulation in different browser environments (Chrome, Firefox, Safari, Edge).
    -   Verify that the UI is responsive on different screen sizes (desktop, tablet).

---

## 11. Non-functional Requirements

- **Performance:** Animations must run smoothly (target 60 FPS) on average hardware. The application should load quickly.
- **Accessibility (A11y):** All interactive elements must be keyboard-accessible. High-contrast colors should be used. Screen reader support for instructions and results.
- **Cross-Browser Support:** The website must be fully functional on the latest two versions of major browsers.
- **Offline Use:** The application must be fully functional without an internet connection after the initial page load.
- **Data Privacy:** No user data should be transmitted to any server. All data remains on the client-side.

---

## 12. Risks and Mitigations

- **Risk:** Performance issues with complex animations (Three.js) on older hardware.
  - **Mitigation:** Default to simpler SVG/Canvas animations. Provide a "low-quality" mode that disables non-essential animations.
- **Risk:** The physics of the simulation is not realistic enough, hindering the educational value.
  - **Mitigation:** Focus on procedural accuracy over perfect physical realism. The goal is to teach the *process* of titration, not to be a perfect fluid dynamics simulator.
- **Risk:** User interface is confusing for first-time users.
  - **Mitigation:** Conduct user testing with students and teachers early in the development process. Implement a clear, step-by-step tutorial mode.

---

## 13. Milestones and Deliverables

1.  **Prototype (1 Month):**
    -   Core simulation logic for titration and color change.
    -   Basic, non-interactive equipment rendered on screen.
    -   Deliverable: A functional proof-of-concept.
2.  **Beta (3 Months):**
    -   All major features implemented (equipment interaction, data recording, calculations).
    -   Basic UI/UX.
    -   Deliverable: A version ready for internal testing and review by educators.
3.  **Classroom-Ready MVP (4 Months):**
    -   Polished UI/UX with instructions and safety warnings.
    -   Export and print functionality.
    -   Deliverable: The first public release, suitable for classroom use.
4.  **Version 2.0 (Future):**
    -   Advanced features: different chemical pairs, multiple indicators, customizable concentrations.
    -   Teacher dashboard for creating and assigning virtual labs.

---

## 14. Implementation Checklist

-   [ ] Set up the basic HTML structure and CSS for the two-panel layout.
-   [ ] Create SVG assets for all lab equipment.
-   [ ] Implement drag-and-drop functionality for equipment selection.
-   [ ] Develop the burette tap control logic.
-   [ ] Write the simulation algorithm for liquid transfer and color change.
-   [ ] Implement the molarity calculation function.
-   [ ] Integrate a charting library and plot the titration curve.
-   [ ] Build the data table for displaying trial results.
-   [ ] Implement the CSV and PDF export features.
-   [ ] Write the instructional text and safety warnings.
-   [ ] Conduct comprehensive testing as per the testing plan.
-   [ ] Perform accessibility audit and optimizations.
-   [ ] Deploy the static website to a hosting service (e.g., GitHub Pages).

---

## Summary

This PRD outlines a comprehensive plan for an Interactive Acid–Base Titration Simulation that is both **educationally impactful** and **technically feasible**. By focusing on a core, realistic user flow that mirrors a physical lab experiment, it provides significant educational value. The technical architecture, relying solely on client-side technologies (HTML, CSS, JS), ensures maximum accessibility, offline usability, and low development overhead. This document provides a clear roadmap for designers, developers, and testers to build a high-quality educational tool that can be used in classrooms worldwide.
