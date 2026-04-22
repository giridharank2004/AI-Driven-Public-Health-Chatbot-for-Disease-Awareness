window.API = "http://127.0.0.1:8000";

let currentPatientId = null;

function selectPatient(p) {
    currentPatientId = p.id;
    localStorage.setItem("patientId", p.id);

    document.getElementById("patient-name").innerText = p.name;

    // ✅ SAFE CALL
    if (window.loadChat) {
        window.loadChat();
    }
}

async function loadPatients() {
    const res = await fetch(`${window.API}/patients`);
    const data = await res.json();

    const list = document.getElementById("patient-list");
    list.innerHTML = "";

    data.forEach(p => {
        const div = document.createElement("div");
        div.className = "patient";
        div.innerText = p.name;

        div.onclick = () => selectPatient(p);

        list.appendChild(div);
    });
}

async function createPatient() {
    const name = prompt("Enter name:");
    if (!name) return;

    await fetch(`${window.API}/patients`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            name,
            age: "0",
            height: "0",
            weight: "0"
        })
    });

    loadPatients();
}

window.onload = async () => {
    await loadPatients();

    const savedId = localStorage.getItem("patientId");

    if (savedId) {
        const res = await fetch(`${window.API}/patients`);
        const data = await res.json();

        const patient = data.find(p => p.id == savedId);
        if (patient) selectPatient(patient);
    }
};