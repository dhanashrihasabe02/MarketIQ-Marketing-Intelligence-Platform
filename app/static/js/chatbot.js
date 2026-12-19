/**
 * MarketIQ - Business Intelligence AI Assistant Chatbot
 */

document.addEventListener('DOMContentLoaded', function () {
  const chatMessages = document.getElementById('chatMessages');
  const chatForm = document.getElementById('chatForm');
  const chatInput = document.getElementById('chatInput');
  const sendBtn = document.getElementById('sendChatBtn');
  const clearChatBtn = document.getElementById('clearChatBtn');
  const promptPills = document.querySelectorAll('.prompt-pill');

  if (!chatMessages) return;

  // Auto-scroll to bottom
  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }
  scrollToBottom();

  // Helper to format simple markdown (bold, lists, code, linebreaks)
  function formatMarkdown(text) {
    if (!text) return '';
    let formatted = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

    // Bold **text**
    formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Italic *text*
    formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
    // Bullet points
    formatted = formatted.replace(/^\s*-\s+(.*$)/gim, '<li>$1</li>');
    formatted = formatted.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
    // Line breaks
    formatted = formatted.replace(/\n\n/g, '<br><br>').replace(/\n/g, '<br>');

    return formatted;
  }

  // Append user bubble
  function appendUserMessage(text) {
    const bubble = document.createElement('div');
    bubble.className = 'chat-bubble user';
    bubble.innerHTML = `<p>${formatMarkdown(text)}</p>`;
    chatMessages.appendChild(bubble);
    scrollToBottom();
  }

  // Append assistant bubble
  function appendAssistantMessage(text) {
    const bubble = document.createElement('div');
    bubble.className = 'chat-bubble assistant';
    bubble.innerHTML = `<div class="assistant-content">${formatMarkdown(text)}</div>`;
    chatMessages.appendChild(bubble);
    scrollToBottom();
  }

  // Show typing indicator
  function showTypingIndicator() {
    const typing = document.createElement('div');
    typing.id = 'typingIndicator';
    typing.className = 'typing-indicator';
    typing.innerHTML = `
      <span class="typing-dot"></span>
      <span class="typing-dot"></span>
      <span class="typing-dot"></span>
    `;
    chatMessages.appendChild(typing);
    scrollToBottom();
  }

  // Remove typing indicator
  function removeTypingIndicator() {
    const typing = document.getElementById('typingIndicator');
    if (typing) typing.remove();
  }

  // Submit chat message
  async function handleSendMessage(messageText) {
    const text = messageText || chatInput.value.trim();
    if (!text) return;

    appendUserMessage(text);
    if (!messageText) chatInput.value = '';
    chatInput.disabled = true;
    sendBtn.disabled = true;

    showTypingIndicator();

    try {
      const resp = await fetch('/chatbot/message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      });
      const data = await resp.json();

      removeTypingIndicator();

      if (data.success) {
        appendAssistantMessage(data.assistant_reply);
      } else {
        appendAssistantMessage('⚠️ ' + (data.message || 'Unable to process query.'));
      }
    } catch (err) {
      console.error('Chat error:', err);
      removeTypingIndicator();
      appendAssistantMessage('⚠️ Network error. Please check your connection and try again.');
    } finally {
      chatInput.disabled = false;
      sendBtn.disabled = false;
      chatInput.focus();
      scrollToBottom();
    }
  }

  if (chatForm) {
    chatForm.addEventListener('submit', function (e) {
      e.preventDefault();
      handleSendMessage();
    });
  }

  // Suggested prompt pills
  promptPills.forEach(pill => {
    pill.addEventListener('click', function () {
      const prompt = this.getAttribute('data-prompt') || this.textContent.trim();
      handleSendMessage(prompt);
    });
  });

  // Clear chat history
  if (clearChatBtn) {
    clearChatBtn.addEventListener('click', async function () {
      if (!confirm('Are you sure you want to clear your conversation history?')) return;

      try {
        const resp = await fetch('/chatbot/clear', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
        const data = await resp.json();
        if (data.success) {
          chatMessages.innerHTML = '';
          appendAssistantMessage("Conversation cleared. How can I help you analyze your business data today?");
        }
      } catch (err) {
        console.error('Clear chat error:', err);
      }
    });
  }
});
