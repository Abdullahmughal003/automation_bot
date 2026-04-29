const chatWindow = document.getElementById('chat-window');
const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');

// Generate or retrieve session ID
let sessionId = localStorage.getItem('riverstone_session_id');
if (!sessionId) {
    sessionId = 'session_' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('riverstone_session_id', sessionId);
}

function appendMessage(role, text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    // Basic Markdown-ish conversion (newlines and links)
    let formattedText = text.replace(/\n/g, '<br>');
    
    // Link detection for Calendly or other links
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    formattedText = formattedText.replace(urlRegex, (url) => {
        return `<a href="${url}" target="_blank" style="color: #38bdf8; text-decoration: underline;">${url}</a>`;
    });
    
    messageDiv.innerHTML = `
        <div class="bubble">
            ${formattedText}
        </div>
    `;
    
    chatWindow.appendChild(messageDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = userInput.value.trim();
    if (!message) return;

    userInput.value = '';
    appendMessage('user', message);

    try {
        const response = await fetch('http://localhost:8000/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'API Error');
        }

        const data = await response.json();
        appendMessage('assistant', data.response);
        
        console.log('Lead Status:', data.routing_path);

    } catch (error) {
        console.error('Fetch error:', error);
        appendMessage('assistant', "I encountered an error processing your request. Please ensure the backend server is running.");
    }
});
