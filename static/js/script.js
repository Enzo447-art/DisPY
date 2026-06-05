const socket = io();

let currentChannel = 'general';

function sendMessage() {
    const input = document.getElementById('message-input');
    const content = input.value.trim();
    if (!content) return;

    socket.emit('send_message', { content: content, channel: currentChannel });
    input.value = '';
}

socket.on('new_message', function(msg) {
    const chat = document.getElementById('chat-messages');
    const messageHTML = `
        <div class="message">
            <div class="avatar">${msg.avatar}</div>
            <div class="message-content">
                <span class="message-author">${msg.author}</span>
                <span class="message-time">${msg.time}</span>
                <div>${msg.content}</div>
            </div>
        </div>
    `;
    chat.innerHTML += messageHTML;
    chat.scrollTop = chat.scrollHeight;
});

function joinChannel(channel) {
    currentChannel = channel;
    document.getElementById('channel-name').textContent = `# ${channel}`;
    socket.emit('join_channel', {channel: channel});
}

// Auto scroll & initial messages
document.addEventListener('DOMContentLoaded', () => {
    const chat = document.getElementById('chat-messages');
    chat.scrollTop = chat.scrollHeight;
});

function createServer() {
    const name = prompt("Nom du nouveau serveur ?");
    if (name) alert(`Serveur "${name}" créé ! (simulation)`);
}

function switchServer(el) {
    document.querySelectorAll('.server-icon').forEach(i => i.classList.remove('active'));
    el.classList.add('active');
}
