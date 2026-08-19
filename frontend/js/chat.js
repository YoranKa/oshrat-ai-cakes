// Chat UI helpers: rendering messages, typing indicator, French word chip.
const chatUI = {
  container: () => document.getElementById('chat-messages'),

  addUserMessage(text) {
    const el = document.createElement('div');
    el.className = 'msg user';
    el.textContent = text;
    this.container().appendChild(el);
    this.scrollDown();
  },

  addAiMessage(text, frenchWord) {
    const el = document.createElement('div');
    el.className = 'msg ai';
    el.textContent = text;
    if (frenchWord && frenchWord.word) {
      const chip = document.createElement('span');
      chip.className = 'french-chip';
      chip.textContent = `🇫🇷 ${frenchWord.word} — ${frenchWord.translation}`;
      el.appendChild(chip);
    }
    this.container().appendChild(el);
    this.scrollDown();
  },

  addImage(url, versionNumber) {
    const el = document.createElement('div');
    el.className = 'msg image';
    const img = document.createElement('img');
    img.src = url;
    img.alt = `Cake version ${versionNumber}`;
    const tag = document.createElement('div');
    tag.className = 'version-tag';
    tag.textContent = `גרסה V${versionNumber}`;
    el.appendChild(img);
    el.appendChild(tag);
    this.container().appendChild(el);
    this.scrollDown();
  },

  showTyping() {
    const el = document.createElement('div');
    el.className = 'typing';
    el.id = 'typing-indicator';
    el.textContent = 'אושרת AI מקלידה…';
    this.container().appendChild(el);
    this.scrollDown();
  },

  hideTyping() {
    const el = document.getElementById('typing-indicator');
    if (el) el.remove();
  },

  scrollDown() {
    const container = this.container();
    container.scrollTop = container.scrollHeight;
  },
};
