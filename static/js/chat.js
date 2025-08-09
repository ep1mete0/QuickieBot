let ws = null
let selected = null
const body = document.body;
const root = document.getElementById("root");
const panel = document.createElement("div");
const content = document.createElement("div");
const headerContent = document.createElement("div");
const contentMessages = document.createElement("div");
const toastMessage = document.createElement("div");
let backButtonMobile = null

const is_http = window.location.protocol === 'http:';
const API_URL = is_http ? "http://127.0.0.1:8000" : "https://quickiebot-production.up.railway.app";
const SOCKET_URL = is_http ? "ws://127.0.0.1:8000" : "wss://quickiebot-production.up.railway.app";


const formatMessageHTML = (message) => {
    if (Boolean(message.is_bot) && message.sender_wa_id !== null) {
        return `
            <div class="message-item message-item-bot">
                <p><i class="fa fa-robot"></i> &nbsp; ${message.message}</p>
                <div class="message-item-time">
                    ${formatearFechaMensaje(message.created_at)}
                </div>
            </div>
        `;
    }

    if (!Boolean(message.is_bot) && message.sender_wa_id !== null)
        return `
        <div class="message-item message-item-bot">
            <p><i class="fa fa-user"></i> &nbsp; ${message.message}</p>
            <div class="message-item-time">
                ${formatearFechaMensaje(message.created_at)}
            </div>
        </div>
    `;

    return `
        <div class="message-item message-item-user">
            <p><i class="fa fa-user"></i> &nbsp; ${message.message}</p>
            <div class="message-item-time">
                ${formatearFechaMensaje(message.created_at)}
            </div>
        </div>
    `;
}

const sendMessage = async (phone, message) => {
    try {
        const response = await fetch(`${API_URL}/api/users/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                wa_id: phone,
                sender_wa_id: null,
                message: message,
                is_bot: false
            })
        });

        const json = await response.json();

        if (json.status == "ok") {
            const messageItem = document.createElement("div");
            messageItem.classList.add("message-item");
            messageItem.innerHTML = formatMessageHTML(json.message);
            contentMessages.append(messageItem);

            content.scrollTop = content.scrollHeight;
            content.scrollTo(0, content.scrollHeight);
            content.scrollIntoView({ behavior: "smooth" });
        }
    } catch (error) {
        console.error(error);
    }

}

const changeActiveConversation = (phone) => {
    const conversationItems = document.querySelectorAll(".conversation-item");
    conversationItems.forEach(item => {
        if (item.getAttribute("data-phone") == phone) {
            item.classList.add("active_conversation");
        } else {
            item.classList.remove("active_conversation");
        }
    });

}

const loadPanelConversations = async () => {
    try {
        const response = await fetch(`${API_URL}/api/users/conversations`, {
            headers: {
                "Authorization": `Bearer ${localStorage.getItem("token")}`
            }
        });

        if (!response.ok) {
            throw new Error("Failed to fetch conversations");
        }

        const data = await response.json();
        panel.innerHTML = "";

        for (const conversation of data.conversations) {
            const conversationItem = document.createElement("div");
            conversationItem.classList.add("conversation-item");
            conversationItem.setAttribute("data-phone", conversation.phone)

            if (conversation.phone && conversation.phone == selected) {
                conversationItem.classList.add("active_conversation");
            }

            conversationItem.innerHTML = `
                <div>
                    <p class="conversation-item-name">${conversation.name || "Sin nombre"}</p>
                    <p class="conversation-item-last-message">${conversation.last_message || "Sin mensajes"}</p>
                    <p class="conversation-item-phone">${conversation.phone || "Sin número"}</p>
                </div>
            `;
            conversationItem.addEventListener("click", async (e) => {
                selected = conversation.phone

                changeActiveConversation(conversation.phone)

                await loadContentConversation(conversation.phone);
            });
            panel.append(conversationItem);
        }
    } catch (error) {
        console.error(error);
        return [];
    }
}

const uxMobilPanel = async (phone) => {
    try {
        panel.style.display = "none";

        content.innerHTML = `
        <div class="spinner-border" role="status">
            <span class="visually-hidden">Loading...</span>
        </div>
        `;

        const response = await fetch(`${API_URL}/api/users/id/${phone}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                wa_id: phone
            })
        })

        const json = await response.json();

        contentMessages.innerHTML = ``;
        content.innerHTML = ``;

        for (const message of json.messages) {
            const messageItem = document.createElement("div");

            messageItem.classList.add("message-item");

            messageItem.innerHTML = formatMessageHTML(message);
            contentMessages.append(messageItem);
        }

        const form = document.createElement("div")
        form.classList.add("form-message");

        const input = document.createElement("input");
        input.classList.add("input-message");
        input.type = "text";
        input.placeholder = "Escribe tu mensaje";
        input.autofocus = true;

        input.addEventListener("keypress", async (e) => {
            if (e.key === "Enter") {
                const value = input.value;
                input.value = "";
                await sendMessage(phone, value);
            }
        });

        const button = document.createElement("button");
        button.classList.add("btn", "btn-primary", "px-4", "py-2");
        button.textContent = "Enviar"

        button.addEventListener("click", async () => {
            const value = input.value;
            input.value = "";
            await sendMessage(phone, value)
        })

        form.append(input);
        form.append(button);

        headerContent.innerHTML = `
            <div class="header-content-info">
                <button type="button" id="back_button">
                    <i class="fa fa-chevron-left" aria-hidden="true"></i>
                </button>
                <b>${json.user.name}</b>
                <div class="form-check form-switch">
                    <input class="form-check-input" type="checkbox" id="flexSwitchCheckDefault" onchange="changeBotStatus(this.checked)" ${json.user.chatbot_enabled ? "checked" : ""}>
                    <label class="form-check-label" for="flexSwitchCheckDefault">
                        <b>AI</b>
                    </label>
                </div>
            </div>
        `
        headerContent.classList.add("header-content");
        content.append(headerContent);
        content.append(contentMessages);
        content.append(form);

        content.scrollTop = content.scrollHeight;
        content.scrollTo(0, content.scrollHeight);
        content.scrollIntoView({ behavior: "smooth" });
    } catch (error) {
        console.error("UX Mobil Panel Error:", error);
    }
}

const uxDesktopPanel = async (phone) => {
    try {
        content.innerHTML = `
            <div class="spinner-border" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        `;

        const response = await fetch(`${API_URL}/api/users/id/${phone}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                wa_id: phone
            })
        })

        const json = await response.json();

        contentMessages.innerHTML = ``;
        content.innerHTML = ``;

        for (const message of json.messages) {
            const messageItem = document.createElement("div");

            messageItem.classList.add("message-item");

            messageItem.innerHTML = formatMessageHTML(message);
            contentMessages.append(messageItem);
        }

        const form = document.createElement("div")
        form.classList.add("form-message");

        const input = document.createElement("input");
        input.classList.add("input-message");
        input.type = "text";
        input.placeholder = "Escribe tu mensaje";
        input.autofocus = true;

        input.addEventListener("keypress", async (e) => {
            if (e.key === "Enter") {
                const value = input.value;
                input.value = "";
                await sendMessage(phone, value);
            }
        });

        const button = document.createElement("button");
        button.classList.add("btn", "btn-primary", "px-4", "py-2");
        button.textContent = "Enviar"

        button.addEventListener("click", async () => {
            const value = input.value;
            input.value = "";
            await sendMessage(phone, value)
        })

        form.append(input);
        form.append(button);

        headerContent.innerHTML = `
            <div class="header-content-info">
                <b>${json.user.name}</b>
                <div class="form-check form-switch">
                    <input class="form-check-input" type="checkbox" id="flexSwitchCheckDefault" onchange="changeBotStatus(this.checked)" ${json.user.chatbot_enabled ? "checked" : ""}>
                    <label class="form-check-label" for="flexSwitchCheckDefault">
                        <b>AI</b>
                    </label>
                </div>
            </div>
        `
        headerContent.classList.add("header-content");
        content.append(headerContent);
        content.append(contentMessages);
        content.append(form);

        content.scrollTop = content.scrollHeight;
        content.scrollTo(0, content.scrollHeight);
        content.scrollIntoView({ behavior: "smooth" });

    } catch (error) {
        console.error(error);
    }
}

const isMobil = window.innerWidth < 768;
console.log({ isMobil })
const loadContentConversation = async (phone) => {
    if (isMobil) {
        await uxMobilPanel(phone)
        
        backButtonMobile = document.getElementById("back_button")
        
        backButtonMobile.addEventListener("click", () => {
            panel.style.display = "block";
            
            content.innerHTML = `
                <div class="content-empty">
                    <i class="fa fa-inbox" aria-hidden="true" style="font-size: 10rem;opacity: 0.5;"></i>
                    <p>Envia mensajes e interactua con tus clientes</p>
                </div>
            `;            
        })

    } else {
        uxDesktopPanel(phone)
    }
}

const connectWebSocket = () => {
    if (ws) ws.close();

    // Usa ws:// para desarrollo local, wss:// para producción con HTTPS
    ws = new WebSocket(`${SOCKET_URL}/ws`);
    ws.onmessage = function (event) {
        const data = JSON.parse(event.data);

        // console.log("DATA", data)

        // Load conversation panel
        loadPanelConversations()

        // Load conversation global
        if (data.wa_id === selected) {
            const messageItem = document.createElement("div");
            // active conversation

            messageItem.classList.add("message-item");
            messageItem.innerHTML = formatMessageHTML(data);
            contentMessages.append(messageItem);

            content.scrollTop = content.scrollHeight;
            content.scrollTo(0, content.scrollHeight);
            content.scrollIntoView({ behavior: "smooth" });
        }
    };

    ws.onclose = () => {
        // Intentar reconectar si se desconecta
        setTimeout(() => connectWebSocket(), 3000);
    };
}

// document.addEventListener("DOMContentLoaded", () => {
//     const token = window.localStorage.getItem("token")

//     if (!token) {
//         let test = window.prompt("Escribe la contraseña para entrar al chat")

//         if (test !== "prometheuslabs") {
//             window.location.href = "/";
//         } else {
//             window.localStorage.setItem("token", test)
//         }
//     }
// })

document.addEventListener("DOMContentLoaded", () => {
    panel.classList.add("panel");
    content.classList.add("content");

    panel.innerHTML = `
        <div class="spinner-border" role="status">
            <span class="visually-hidden">Loading...</span>
        </div>
    `;

    content.innerHTML = `
        <div class="content-empty">
            <i class="fa fa-inbox" aria-hidden="true" style="font-size: 10rem;opacity: 0.5;"></i>
            <p>Envia mensajes e interactua con tus clientes</p>
        </div>
    `;

    toastMessage.classList.add("toast-message");

    root.append(panel);
    root.append(content);
    body.append(toastMessage);
});

// Initial load
document.addEventListener("DOMContentLoaded", () => {
    setTimeout(async () => {
        await loadPanelConversations()

        connectWebSocket()
    }, 1000);
})