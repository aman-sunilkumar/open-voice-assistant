const ws = new WebSocket(`ws://${location.host}/ws`);
ws.binaryType = "arraybuffer";
const startBtn = document.getElementById("start");
const stopBtn = document.getElementById("stop");
const statusEl = document.getElementById("status");
const transcriptEl = document.getElementById("transcript");
const assistantEl = document.getElementById("assistant");
const metricsEl = document.getElementById("metrics");
let mediaRecorder;
let stream;
let audioCtx = new (window.AudioContext || window.webkitAudioContext)();
function setStatus(text) {
statusEl.textContent = text;
}
startBtn.onclick = async () => {
await audioCtx.resume();
transcriptEl.textContent = "";
assistantEl.textContent = "";
metricsEl.textContent = "";
stream = await navigator.mediaDevices.getUserMedia({ audio: true });
mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
ws.send(JSON.stringify({ type: "start_turn" }));
mediaRecorder.ondataavailable = async (event) => {
if (event.data.size > 0 && ws.readyState === WebSocket.OPEN) {
const buffer = await event.data.arrayBuffer();
ws.send(buffer);
}
};
mediaRecorder.start(250);
startBtn.disabled = true;
stopBtn.disabled = false;
setStatus("Recording...");
};
stopBtn.onclick = () => {
mediaRecorder.stop();
mediaRecorder.onstop = () => {
stream.getTracks().forEach(track => track.stop());
ws.send(JSON.stringify({ type: "stop_turn" }));
setStatus("Processing...");
};
startBtn.disabled = false;
stopBtn.disabled = true;
};
ws.onmessage = async (event) => {
if (typeof event.data === "string") {
const msg = JSON.parse(event.data);
if (msg.type === "status") setStatus(msg.text);
if (msg.type === "final") transcriptEl.textContent = msg.text;
if (msg.type === "assistant_text") assistantEl.textContent = msg.text;
if (msg.type === "metrics") metricsEl.textContent = JSON.stringify(msg.data, null, 2);
if (msg.type === "error") setStatus(`Error: ${msg.text}`);
return;
}
const arrayBuffer = await event.data.arrayBuffer();
const decoded = await audioCtx.decodeAudioData(arrayBuffer.slice(0));
const source = audioCtx.createBufferSource();
source.buffer = decoded;
source.connect(audioCtx.destination);
source.start();
};
ws.onopen = () => setStatus("Ready.");
ws.onerror = () => setStatus("WebSocket error.");
ws.onclose = () => setStatus("Disconnected. Refresh the page.");
