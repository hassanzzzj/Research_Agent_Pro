function handleKeyPress(e) {
    if (e.key === 'Enter') sendMessage();
}

async function sendMessage() {
    const input = document.getElementById('user-input');
    const chatWindow = document.getElementById('chat-window');
    const message = input.value.trim();

    if (!message) return;

    // User Message Show karein
    chatWindow.innerHTML += `<div class="message user-msg">${message}</div>`;
    input.value = '';
    
    // Loading indicator
    const loadingId = "load-" + Date.now();
    chatWindow.innerHTML += `<div class="message agent-msg loading" id="${loadingId}">Agent is researching...</div>`;
    chatWindow.scrollTop = chatWindow.scrollHeight;

    // Backend Call
    const formData = new FormData();
    formData.append('message', message);

    try {
        const response = await fetch('/chat', { method: 'POST', body: formData });
        const data = await response.json();
        
        document.getElementById(loadingId).remove();
        
        if (data.answer) {
            chatWindow.innerHTML += `<div class="message agent-msg">${data.answer}</div>`;
        } else {
            chatWindow.innerHTML += `<div class="message agent-msg text-danger">Error: ${data.error}</div>`;
        }
    } catch (err) {
        document.getElementById(loadingId).innerText = "Connection failed.";
    }
    chatWindow.scrollTop = chatWindow.scrollHeight;
}