window.API = "http://127.0.0.1:8000";

window.sendMessage = async function () {
    const input = document.getElementById("messageInput");
    const text = input.value.trim();
    const patientId = localStorage.getItem("patientId");

    if (!text || !patientId) {
        alert("Select patient first");
        return;
    }

    window.addMessage("user", text);
    input.value = "";

    try {
        const res = await fetch(`${API}/chat`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                patient_id: parseInt(patientId),
                message: text
            })
        });

        const data = await res.json();

        window.addMessage("bot", data.reply || "No response");

        // ✅ SAFE CALL
        if (window.loadChat) {
            window.loadChat();
        }

    } catch (err) {
        console.error(err);
        window.addMessage("bot", "Server error");
    }
};

window.addMessage = function (role, text) {
    const chat = document.getElementById("chat-box");

    if (!chat) return; // safety

    const div = document.createElement("div");
    div.className = role;
    div.innerText = text;

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
};

window.loadChat = async function () {
    const patientId = localStorage.getItem("patientId");
    if (!patientId) return;

    try {
        const res = await fetch(`${API}/chat/${patientId}`);
        const data = await res.json();

        const chat = document.getElementById("chat-box");
        if (!chat) return;

        chat.innerHTML = "";

        data.forEach(m => window.addMessage(m.role, m.content));

    } catch (err) {
        console.error("Chat load failed", err);
    }
};

// ✅ FIX: Button binding (VERY IMPORTANT)
window.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("sendBtn");
    if (btn) {
        btn.addEventListener("click", window.sendMessage);
    }
});