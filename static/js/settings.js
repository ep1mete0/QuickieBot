// Función alternativa más simple
function simpleMatch(text, query) {
    if (!query || query.trim() === '') return false;

    const normalizedText = text.replace(/[\s\t\n\r]+/g, '').toLowerCase();
    const normalizedQuery = query.replace(/[\s\t\n\r]+/g, '').toLowerCase();

    return normalizedText.includes(normalizedQuery);
}


document.addEventListener("DOMContentLoaded", async () => {
    // Modal
    const modal = document.createElement("div")

    const clients = []

    const response = await fetch(`${API_URL}/api/chatbot/get`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        }
    })

    if (response.status !== 200) {
        return
    }

    const json = await response.json();

    for (let index = 0; index < json.clients.length; index++) {
        const element = json.clients[index];

        if (element.phone) {
            clients.push(element)
        }
    }

    modal.innerHTML = `
        <div class="modal modal-xl fade" id="staticBackdrop" data-bs-backdrop="static" data-bs-keyboard="false" tabindex="-1" aria-labelledby="staticBackdropLabel" aria-hidden="true">
            <div class="modal-dialog modal-dialog-scrollable">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title" id="staticBackdropLabel">Configurar chatbot</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group mb-2">
                            <textarea class="form-control" id="input_system_prompt" placeholder="System Prompt" rows="10"></textarea>
                        </div>

                    <hr />

                    <h5>Chatbot activado <span id="clients-length-settings"></span></h5>
                    <div class="form-group mb-2">
                        <input id="settings-user-search" placeholder="Buscar por Nombre, Whatsapp" type="text"
                            class="form-control" />
                    </div>

                    <hr />
                    <table class="table">
                        <thead>
                            <tr>
                                <th scope="col">
                                    <input id="main-checkbox-app-settings" type="checkbox" checked />
                                </th>
                                <th scope="col">Nombre</th>
                                <th scope="col">Número de Whatsapp</th>
                            </tr>
                        </thead>
                        <tbody id="client-list-settings"></tbody>
                    </table>                        
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cerrar</button>
                        <button type="button" class="btn btn-primary" id="button_save">Guardar</button>
                    </div>
                </div>
            </div>
        </div>  
    `

    document.body.append(modal)


    // Button settings
    const buttonSettings = document.createElement("button");
    const clientListSettings = document.getElementById("client-list-settings")

    clients.forEach((e) => {
        const tr = document.createElement("tr")
        tr.innerHTML = `
            <tr>
                <th scope="row">
                    <input class="customer-check-settings" data-id="${e.phone}" type="checkbox" ${e.enabled ? "checked" : ""} />
                </th>
                <td>${e.name}</td>
                <td>${e.phone}</td>
            </tr>        
        `
        clientListSettings.appendChild(tr)
    })

    // Add class to button settings
    buttonSettings.classList.add("btn", "btn-primary", "position-fixed", "bottom-50", "end-0", "m-3");
    buttonSettings.innerHTML = `
        <i class="fa fa-cog"></i>
    `;


    const settingsUserSearch = document.getElementById("settings-user-search")

    settingsUserSearch.addEventListener("input", (e) => {
        const query = e.target.value.toLowerCase()

        if (query.length === 0) {
            for (let index = 0; index < clientListSettings.rows.length; index++) {
                const element = clientListSettings.rows[index];
                element.style.display = "table-row"
            }
            return
        }

        for (let index = 0; index < clientListSettings.rows.length; index++) {
            const element = clientListSettings.rows[index];
            if (simpleMatch(element.innerText, query)) {
                element.style.display = "table-row";
            } else {
                element.style.display = "none";
            }
        }
    })

    // Get the input system prompt element
    const inputSystemPrompt = document.getElementById('input_system_prompt')
    const staticBackdrop = new bootstrap.Modal(document.getElementById('staticBackdrop'))

    // Add event listener to button settings
    buttonSettings.addEventListener("click", async () => {
        inputSystemPrompt.value = json.system_prompt
        staticBackdrop.show()
    });

    document.body.append(buttonSettings);


    const buttonSave = document.getElementById("button_save")

    buttonSave.addEventListener("click", async () => {

        const customers = document.getElementsByClassName("customer-check-settings")
        phones = []

        for (let index = 0; index < customers.length; index++) {
            const element = customers[index];
            if (element.checked) {
                phones.push(element.attributes[1].nodeValue)
            }
        }

        buttonSave.setAttribute("disabled", true)

        const response = await fetch(`${API_URL}/api/chatbot/update`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                system_prompt: inputSystemPrompt.value,
                phones: phones
            })
        })

        if (response.status !== 200) {
            return
        }

        const json = await response.json()

        console.log({ json });

        buttonSave.removeAttribute("disabled")

        staticBackdrop.hide()
    })
})

