document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const resetBtn = document.getElementById('reset-btn');
    const exportCsvBtn = document.getElementById('export-csv-btn');
    const exportPdfBtn = document.getElementById('export-pdf-btn');
    const labBench = document.getElementById('lab-bench');
    const dataTableBody = document.querySelector('.data-table tbody');

    // Simulation State
    let state = {
        isTitrating: false,
        buretteVolume: 0.0,
        flaskSolutionColor: 'transparent',
        endpointVolume: 25.0, // Theoretical endpoint for this simulation
        currentTrial: 1,
        results: []
    };

    // --- Core Functions ---

    function renderEquipment() {
        // Clear the bench first
        labBench.innerHTML = '';

        // In a real scenario, this would be more complex, maybe using SVG or Canvas
        const burette = document.createElement('div');
        burette.id = 'burette';
        burette.innerHTML = `Burette<br>Vol: <span id="burette-reading">${state.buretteVolume.toFixed(2)}</span> mL`;
        labBench.appendChild(burette);

        const flask = document.createElement('div');
        flask.id = 'flask';
        flask.style.backgroundColor = state.flaskSolutionColor;
        flask.innerText = 'Conical Flask';
        labBench.appendChild(flask);
    }

    function updateDisplay() {
        document.getElementById('burette-reading').innerText = state.buretteVolume.toFixed(2);
        document.getElementById('flask').style.backgroundColor = state.flaskSolutionColor;
    }

    function runTitration() {
        if (!state.isTitrating) return;

        // Simulate adding titrant
        state.buretteVolume += 0.05;

        // Check for color change near the endpoint
        if (state.buretteVolume >= state.endpointVolume) {
            state.flaskSolutionColor = 'pink';
        }

        updateDisplay();

        // Continue the simulation loop
        setTimeout(runTitration, 100);
    }

    function recordTrial() {
        const initialVolume = 0.00; // Simplified for this example
        const finalVolume = state.buretteVolume;
        const volumeUsed = finalVolume - initialVolume;
        // M1V1 = M2V2 => M2 = (M1V1)/V2
        // Assuming M1 (NaOH) = 0.1M, V1 = volumeUsed, V2 (HCl) = 25mL
        const hclMolarity = (0.1 * volumeUsed) / 25.0;

        const newRow = `
            <tr>
                <td>${state.currentTrial}</td>
                <td>${initialVolume.toFixed(2)}</td>
                <td>${finalVolume.toFixed(2)}</td>
                <td>${volumeUsed.toFixed(2)}</td>
                <td>${hclMolarity.toFixed(4)}</td>
            </tr>
        `;
        dataTableBody.innerHTML += newRow;
        state.results.push({
            trial: state.currentTrial,
            initial: initialVolume,
            final: finalVolume,
            used: volumeUsed,
            molarity: hclMolarity
        });
        state.currentTrial++;
    }


    // --- Event Listeners ---

    startBtn.addEventListener('click', () => {
        if (!state.isTitrating) {
            state.isTitrating = true;
            runTitration();
        }
    });

    stopBtn.addEventListener('click', () => {
        if (state.isTitrating) {
            state.isTitrating = false;
            recordTrial();
        }
    });

    resetBtn.addEventListener('click', () => {
        state.isTitrating = false;
        state.buretteVolume = 0.0;
        state.flaskSolutionColor = 'transparent';
        renderEquipment();
        updateDisplay();
    });

    exportCsvBtn.addEventListener('click', () => {
        // Placeholder for CSV export functionality
        alert('CSV export functionality not yet implemented.');
    });

    exportPdfBtn.addEventListener('click', () => {
        // Placeholder for PDF export functionality
        alert('PDF export functionality not yet implemented.');
    });

    // --- Initial Setup ---
    renderEquipment();
});