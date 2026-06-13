// Local file:// or separate dev server → localhost API; deployed app → same origin
const API_BASE = (() => {
    if (window.location.protocol === "file:") {
        return "http://127.0.0.1:5000";
    }
    if (
        window.location.hostname === "localhost" ||
        window.location.hostname === "127.0.0.1"
    ) {
        return "http://127.0.0.1:5000";
    }
    return window.location.origin;
})();

const USER_ID = "user_" + Math.random().toString(36).slice(2, 10);

let recognition = null;
let selectedAudioFile = null;

document.addEventListener("DOMContentLoaded", () => {
    loadConfig();
    setupStressSlider();
    setupEnterKey();
    setupAudioUpload();
});

async function loadConfig() {
    try {
        const res = await fetch(`${API_BASE}/api/config`);
        const data = await res.json();

        const agentSelect = document.getElementById("agentSelect");
        const domainSelect = document.getElementById("domainSelect");

        for (const [id, info] of Object.entries(data.agents)) {
            const opt = document.createElement("option");
            opt.value = id;
            opt.textContent = info.name;
            agentSelect.appendChild(opt);
        }

        for (const [id, desc] of Object.entries(data.domains)) {
            const opt = document.createElement("option");
            opt.value = id;
            opt.textContent = id.charAt(0).toUpperCase() + id.slice(1).replace("_", " ");
            opt.title = desc;
            domainSelect.appendChild(opt);
        }
    } catch {
        console.warn("Backend not running — start with: python app.py");
    }
}

function setupStressSlider() {
    const slider = document.getElementById("stressLevel");
    const label = document.getElementById("stressValue");
    slider.addEventListener("input", () => {
        label.textContent = (slider.value / 100).toFixed(2);
    });
}

function setupEnterKey() {
    document.getElementById("userInput").addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
}

async function parseJsonResponse(res) {
    const text = await res.text();
    try {
        return JSON.parse(text);
    } catch {
        if (res.status === 404) {
            throw new Error(
                "Audio API not found. Restart server:\n" +
                "cd backend\npip install -r requirements.txt\npython app.py"
            );
        }
        throw new Error(
            `Server returned an error (status ${res.status}). ` +
            "Restart the backend. For MP3 files, install ffmpeg or use WAV format."
        );
    }
}

function collectMultimodalPayload() {
    const payload = {};

    const voiceTone = document.getElementById("voiceTone").value;
    if (voiceTone) {
        payload.voice = { tone: voiceTone };
    }

    const expression = document.getElementById("facialExpression").value;
    if (expression) {
        payload.facial = { expression, confidence: 0.75 };
    }

    const hr = document.getElementById("heartRate").value;
    const stress = document.getElementById("stressLevel").value;
    if (hr || stress) {
        payload.physio = {
            heart_rate: hr ? parseInt(hr, 10) : 72,
            stress_level: parseInt(stress, 10) / 100,
        };
    }

    return payload;
}

async function sendMessage() {
    const text = document.getElementById("userInput").value.trim();
    if (!text) return;

    const sendBtn = document.getElementById("sendBtn");
    const responseBox = document.getElementById("responseBox");
    sendBtn.disabled = true;
    responseBox.classList.add("loading");
    responseBox.textContent = "Thinking with care…";

    const multimodal = collectMultimodalPayload();

    try {
        const res = await fetch(`${API_BASE}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text,
                user_id: USER_ID,
                agent: document.getElementById("agentSelect").value,
                domain: document.getElementById("domainSelect").value,
                ...multimodal,
            }),
        });

        const data = await parseJsonResponse(res);
        if (!res.ok) {
            throw new Error(data.error || "Request failed");
        }
        displayResponse(data);
    } catch (err) {
        responseBox.textContent = err.message ||
            "Could not reach the server. If running locally:\n\ncd backend\npip install -r requirements.txt\npython app.py\n\nThen open http://127.0.0.1:5000";
    } finally {
        sendBtn.disabled = false;
        responseBox.classList.remove("loading");
    }
}

function displayResponse(data) {
    const responseBox = document.getElementById("responseBox");
    responseBox.textContent = data.response || "No response received.";

    document.getElementById("explainBox").textContent = JSON.stringify(
        data.explainability,
        null,
        2
    );

    const badge = document.getElementById("emotionBadge");
    if (data.emotion_state) {
        badge.classList.remove("hidden");
        document.getElementById("emotionLabel").textContent =
            data.emotion_state.mood || "neutral";
        document.getElementById("confidenceLabel").textContent =
            `confidence: ${((data.emotion_state.confidence || 0) * 100).toFixed(0)}%`;
    }

    const crisisBox = document.getElementById("crisisBox");
    if (data.resources && data.resources.length > 0) {
        crisisBox.classList.remove("hidden");
        crisisBox.innerHTML =
            "<strong>Support resources:</strong><ul>" +
            data.resources.map((r) => `<li>${r}</li>`).join("") +
            "</ul>";
    } else {
        crisisBox.classList.add("hidden");
    }
}

function startVoice() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice input is not supported in this browser. Try Chrome or Edge.");
        return;
    }

    if (!recognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = "en-US";

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            document.getElementById("userInput").value = transcript;
            document.getElementById("voiceTone").value = "hesitant";
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error:", event.error);
        };
    }

    const voiceBtn = document.getElementById("voiceBtn");
    voiceBtn.textContent = "Listening…";
    recognition.start();

    recognition.onend = () => {
        voiceBtn.textContent = "Voice Input";
    };
}

function setupAudioUpload() {
    document.getElementById("audioFile").addEventListener("change", (e) => {
        const file = e.target.files[0];
        if (!file) return;

        selectedAudioFile = file;
        const previewBox = document.getElementById("audioPreviewBox");
        const preview = document.getElementById("audioPreview");
        const status = document.getElementById("audioStatus");

        previewBox.classList.remove("hidden");
        document.getElementById("audioFileName").textContent = `Selected: ${file.name}`;
        preview.src = URL.createObjectURL(file);
        status.textContent = "Audio ready. Click Transcribe or Send Audio Question.";
        status.classList.remove("error");
    });
}

function buildAudioFormData() {
    const formData = new FormData();
    formData.append("audio", selectedAudioFile);
    formData.append("user_id", USER_ID);
    formData.append("agent", document.getElementById("agentSelect").value);
    formData.append("domain", document.getElementById("domainSelect").value);

    const voiceTone = document.getElementById("voiceTone").value;
    if (voiceTone) formData.append("voice_tone", voiceTone);

    const expression = document.getElementById("facialExpression").value;
    if (expression) formData.append("facial_expression", expression);

    const hr = document.getElementById("heartRate").value;
    const stress = document.getElementById("stressLevel").value;
    if (hr) formData.append("heart_rate", hr);
    if (stress) formData.append("stress_level", (parseInt(stress, 10) / 100).toFixed(2));

    return formData;
}

async function transcribeAudio() {
    if (!selectedAudioFile) {
        alert("Please upload an audio file first.");
        return;
    }

    const status = document.getElementById("audioStatus");
    const transcribeBtn = document.getElementById("transcribeBtn");
    status.textContent = "Transcribing audio…";
    status.classList.remove("error");
    transcribeBtn.disabled = true;

    const formData = new FormData();
    formData.append("audio", selectedAudioFile);

    try {
        const res = await fetch(`${API_BASE}/api/upload-audio`, {
            method: "POST",
            body: formData,
        });
        const data = await parseJsonResponse(res);

        if (!res.ok) {
            throw new Error(data.error || "Transcription failed");
        }

        document.getElementById("userInput").value = data.text;
        document.getElementById("voiceTone").value = data.voice_tone || "hesitant";
        status.textContent = `Transcribed: "${data.text}"`;
    } catch (err) {
        status.textContent = err.message;
        status.classList.add("error");
    } finally {
        transcribeBtn.disabled = false;
    }
}

async function sendAudioQuestion() {
    if (!selectedAudioFile) {
        alert("Please upload an audio file first.");
        return;
    }

    const sendAudioBtn = document.getElementById("sendAudioBtn");
    const responseBox = document.getElementById("responseBox");
    const status = document.getElementById("audioStatus");

    sendAudioBtn.disabled = true;
    responseBox.classList.add("loading");
    responseBox.textContent = "Listening to your audio and preparing a response…";
    status.textContent = "Processing audio question…";
    status.classList.remove("error");

    try {
        const res = await fetch(`${API_BASE}/api/chat-audio`, {
            method: "POST",
            body: buildAudioFormData(),
        });
        const data = await parseJsonResponse(res);

        if (!res.ok) {
            throw new Error(data.error || "Audio chat failed");
        }

        if (data.transcription && data.transcription.text) {
            document.getElementById("userInput").value = data.transcription.text;
            document.getElementById("voiceTone").value =
                data.transcription.voice_tone || "hesitant";
            status.textContent = `Transcribed from audio: "${data.transcription.text}"`;
        }

        displayResponse(data);
    } catch (err) {
        responseBox.textContent = err.message;
        status.textContent = err.message;
        status.classList.add("error");
    } finally {
        sendAudioBtn.disabled = false;
        responseBox.classList.remove("loading");
    }
}

function clearChat() {
    document.getElementById("userInput").value = "";
    document.getElementById("responseBox").innerHTML =
        '<p class="placeholder">Your therapy-style response will appear here…</p>';
    document.getElementById("explainBox").textContent = "{}";
    document.getElementById("emotionBadge").classList.add("hidden");
    document.getElementById("crisisBox").classList.add("hidden");

    selectedAudioFile = null;
    document.getElementById("audioFile").value = "";
    document.getElementById("audioPreviewBox").classList.add("hidden");
    document.getElementById("audioPreview").removeAttribute("src");
    document.getElementById("audioStatus").textContent = "";
    document.getElementById("audioStatus").classList.remove("error");
}
