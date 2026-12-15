
/* =========================================
   ORBIT — CHAT APPLICATION
========================================= */

document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chatForm");
    const messageInput = document.getElementById("messageInput");
    const sendBtn = document.getElementById("sendBtn");
    const messagesContainer = document.getElementById("messages");
    const welcomeScreen = document.getElementById("welcomeScreen");
    const chatScrollArea = document.getElementById("chatScrollArea");
    const newChatBtn = document.getElementById("newChatBtn");
    const historyList = document.getElementById("historyList");
    const mobileMenuBtn = document.getElementById("mobileMenuBtn");

    let currentSessionId = null;
    let isSending = false;

    /* =====================================
       THEME MANAGEMENT
    ===================================== */

    function applyTheme(theme) {
        const validThemes = ["light", "dark", "system"];

        if (!validThemes.includes(theme)) {
            theme = "light";
        }

        document.body.setAttribute("data-theme", theme);

        document.querySelectorAll(".theme-option").forEach(button => {
            const isActive = button.dataset.theme === theme;
            button.classList.toggle("active", isActive);
            button.setAttribute("aria-pressed", String(isActive));
        });

        localStorage.setItem("orbit-theme", theme);
    }

    function loadTheme() {
        const savedTheme = localStorage.getItem("orbit-theme") || "light";
        applyTheme(savedTheme);
    }

    document.querySelectorAll(".theme-option").forEach(button => {
        button.addEventListener("click", () => {
            applyTheme(button.dataset.theme);
        });
    });

    /* =====================================
       TEXTAREA
    ===================================== */

    function resizeInput() {
        messageInput.style.height = "auto";
        messageInput.style.height =
            Math.min(messageInput.scrollHeight, 160) + "px";
    }

    messageInput.addEventListener("input", resizeInput);

    messageInput.addEventListener("keydown", event => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            chatForm.requestSubmit();
        }
    });

    /* =====================================
       MESSAGE RENDERING
    ===================================== */

    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[char]);
    }

    function renderMarkdown(content) {
        const text = String(content ?? "");

        if (typeof marked !== "undefined") {
            const html = marked.parse(text);
            return typeof DOMPurify !== "undefined"
                ? DOMPurify.sanitize(html)
                : html;
        }

        return escapeHTML(text).replace(/\n/g, "<br>");
    }

    function hideWelcomeScreen() {
        welcomeScreen.style.display = "none";
    }

    function showWelcomeScreen() {
        welcomeScreen.style.display = "flex";
    }

    function scrollToBottom() {
        chatScrollArea.scrollTop = chatScrollArea.scrollHeight;
    }

    function addUserMessage(content) {
        hideWelcomeScreen();

        const message = document.createElement("div");
        message.className = "user-message";
        message.textContent = content;

        messagesContainer.appendChild(message);
        scrollToBottom();
    }

    function addBotMessage(content) {
        hideWelcomeScreen();

        const message = document.createElement("div");
        message.className = "bot-message";

        const messageContent = document.createElement("div");
        messageContent.className = "message-content";
        messageContent.innerHTML = renderMarkdown(content);

        const actions = document.createElement("div");
        actions.className = "message-actions";

        const copyButton = document.createElement("button");
        copyButton.className = "copy-btn";
        copyButton.type = "button";
        copyButton.innerHTML =
            '<i class="fa-regular fa-copy"></i> Copy response';

        copyButton.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(String(content));
                copyButton.innerHTML =
                    '<i class="fa-solid fa-check"></i> Copied';

                setTimeout(() => {
                    copyButton.innerHTML =
                        '<i class="fa-regular fa-copy"></i> Copy response';
                }, 1500);
            } catch {
                copyButton.textContent = "Copy unavailable";
            }
        });

        actions.appendChild(copyButton);

        message.appendChild(messageContent);
        message.appendChild(actions);

        messagesContainer.appendChild(message);

        // Add copy buttons to code blocks.
        message.querySelectorAll("pre").forEach(pre => {
            const code = pre.querySelector("code");
            if (!code) return;

            const codeButton = document.createElement("button");
            codeButton.className = "copy-btn";
            codeButton.type = "button";
            codeButton.innerHTML =
                '<i class="fa-regular fa-copy"></i> Copy code';

            codeButton.addEventListener("click", async () => {
                try {
                    await navigator.clipboard.writeText(code.innerText);
                    codeButton.innerHTML =
                        '<i class="fa-solid fa-check"></i> Copied';

                    setTimeout(() => {
                        codeButton.innerHTML =
                            '<i class="fa-regular fa-copy"></i> Copy code';
                    }, 1500);
                } catch {
                    codeButton.textContent = "Copy unavailable";
                }
            });

            pre.insertAdjacentElement("afterend", codeButton);
        });

        scrollToBottom();
    }


function showTypingIndicator() {
    removeTypingIndicator();

    const indicator = document.createElement("div");
    indicator.className = "typing-indicator";
    indicator.id = "typingIndicator";

    indicator.innerHTML = `
        <div class="typing-dots">
            <span></span>
            <span></span>
            <span></span>
        </div>
        <span class="typing-text">ORBIT is thinking...</span>
    `;

    messagesContainer.appendChild(indicator);
    scrollToBottom();
}


    function removeTypingIndicator() {
        const indicator = document.getElementById("typingIndicator");
        if (indicator) indicator.remove();
    }

    /* =====================================
       SEND MESSAGE
    ===================================== */

    async function sendMessage(message) {
        const text = String(message || "").trim();

        if (!text || isSending) return;

        isSending = true;
        sendBtn.disabled = true;

        messageInput.value = "";
        resizeInput();

        addUserMessage(text);
        showTypingIndicator();

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    message: text,
                    session_id: currentSessionId
                })
            });

            const data = await response.json();

            removeTypingIndicator();

            if (!response.ok) {
                throw new Error(data.error || data.message || "Unable to get a response.");
            }

            if (data.session_id) {
                currentSessionId = data.session_id;
            }

            const reply = data.reply ?? data.response ?? data.message;

            if (reply !== undefined && reply !== null) {
                addBotMessage(reply);
            } else {
                addBotMessage("I couldn't generate a response. Please try again.");
            }

            await loadHistory();

        } catch (error) {
            removeTypingIndicator();
            addBotMessage(
                "Something went wrong while connecting to ORBIT.\n\n" +
                error.message +
                "\n\nPlease try again."
            );
            console.error("ORBIT chat error:", error);

        } finally {
            isSending = false;
            sendBtn.disabled = false;
            messageInput.focus();
        }
    }

    chatForm.addEventListener("submit", event => {
        event.preventDefault();
        sendMessage(messageInput.value);
    });

    /* =====================================
       SUGGESTION BUTTONS
    ===================================== */

    document.querySelectorAll(".suggestion-card").forEach(button => {
        button.addEventListener("click", () => {
            const prompt = button.dataset.prompt;
            if (prompt) sendMessage(prompt);
        });
    });

    /* =====================================
       SIDEBAR TOOL PROMPTS
    ===================================== */

    document.querySelectorAll("[data-prompt]").forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();
            sendMessage(link.dataset.prompt);
        });
    });

    /* =====================================
       NEW CHAT
    ===================================== */

    function startNewChat() {
        currentSessionId = null;
        messagesContainer.innerHTML = "";
        messageInput.value = "";
        resizeInput();
        showWelcomeScreen();
        messageInput.focus();

        document.querySelectorAll(".history-item").forEach(item => {
            item.classList.remove("active");
        });

        document.body.classList.remove("sidebar-open");
    }

    newChatBtn.addEventListener("click", startNewChat);

    document.getElementById("chatAssistantLink")
        .addEventListener("click", event => {
            event.preventDefault();
            startNewChat();
        });

    /* =====================================
       CHAT HISTORY
    ===================================== */

    async function loadHistory() {
        try {
            const response = await fetch("/history");

            if (!response.ok) {
                throw new Error("Could not load chat history.");
            }

            const data = await response.json();

            const sessions = Array.isArray(data)
                ? data
                : (data.history || data.sessions || []);

            historyList.innerHTML = "";

            if (!sessions.length) {
                historyList.innerHTML =
                    '<p class="history-empty">Your conversations will appear here.</p>';
                return;
            }

            sessions.forEach(session => {
                const sessionId = session.session_id ?? session.id;
                if (!sessionId) return;

const item = document.createElement("div");
item.className = "history-item";
item.dataset.sessionId = String(sessionId);

                if (String(sessionId) === String(currentSessionId)) {
                    item.classList.add("active");
                }

                const title = document.createElement("button");
                title.type = "button";
                title.className = "history-title";
                title.textContent = session.title || "New conversation";
                title.title = title.textContent;

                title.addEventListener("click", () => {
                    openHistory(sessionId);
                });

                const deleteButton = document.createElement("button");
                deleteButton.type = "button";
                deleteButton.className = "delete-chat-btn";
                deleteButton.title = "Delete conversation";
                deleteButton.innerHTML =
                    '<i class="fa-regular fa-trash-can"></i>';

                deleteButton.addEventListener("click", event => {
                    event.stopPropagation();
                    deleteHistory(sessionId);
                });

                item.appendChild(title);
                item.appendChild(deleteButton);
                historyList.appendChild(item);
            });

        } catch (error) {
            console.error("History loading error:", error);
        }
    }

    async function openHistory(sessionId) {
        try {
            const response = await fetch(
                `/history/${encodeURIComponent(sessionId)}`
            );

            if (!response.ok) {
                throw new Error("Could not open this conversation.");
            }

            const data = await response.json();

            currentSessionId = sessionId;
            messagesContainer.innerHTML = "";
            hideWelcomeScreen();

            const chatMessages = data.messages || data.history || [];

            chatMessages.forEach(message => {
                const role = String(message.role || message.sender || "").toLowerCase();
                const content = message.content ?? message.message ?? message.text ?? "";

                if (role === "user" || role === "human") {
                    addUserMessage(content);
                } else if (
                    role === "assistant" ||
                    role === "bot" ||
                    role === "ai"
                ) {
                    addBotMessage(content);
                }
            });

            document.querySelectorAll(".history-item").forEach(item => {
                item.classList.remove("active");
            });

            const selected = [...historyList.children].find(item => {
                const button = item.querySelector(".history-title");
                return button && button.dataset.sessionId === String(sessionId);
            });

            if (selected) selected.classList.add("active");

            document.body.classList.remove("sidebar-open");
            scrollToBottom();

        } catch (error) {
            console.error("Open history error:", error);
            alert(error.message);
        }
    }

    async function deleteHistory(sessionId) {
        if (!confirm("Delete this conversation?")) return;

        try {
            const response = await fetch(
                `/history/${encodeURIComponent(sessionId)}`,
                { method: "DELETE" }
            );

            if (!response.ok) {
                throw new Error("Could not delete this conversation.");
            }

            if (String(currentSessionId) === String(sessionId)) {
                startNewChat();
            }

            await loadHistory();

        } catch (error) {
            console.error("Delete history error:", error);
            alert(error.message);
        }
    }


    /* =====================================
       HISTORY NAVIGATION
    ===================================== */

    document.getElementById("chatHistoryLink")
        .addEventListener("click", event => {
            event.preventDefault();
            loadHistory();
            document.body.classList.remove("sidebar-open");
        });

    /* =====================================
       MOBILE SIDEBAR
    ===================================== */

    mobileMenuBtn.addEventListener("click", () => {
        document.body.classList.toggle("sidebar-open");
    });

    /* =====================================
       INITIALIZE
    ===================================== */

    loadTheme();
    resizeInput();
    loadHistory();
});
